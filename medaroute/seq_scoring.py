"""
Scoring for the benchmark's SEQUENCE tracks L, S, D, A (backlog item P2b; definitions in
docs/research/benchmark_metrics.md, section "Sequence tracks").

In a sequence track one chip runs a whole job list and wears as it goes, so the unit of
replication is the CHIP, not the job: jobs on one chip are not independent. All CIs here are
paired bootstrap over chips (stratified by setting when settings are pooled).

Input 1, the job file (long format, one row per setting, chip, router, job):

    track, setting, chip, router, job, ok, got, t, reads

  ok     1 if the job met its deadline (the router's harness decides; stored, not recomputed)
  got    1 if the droplet was delivered at all within the eventual budget ("" if not recorded)
  t      routing time of the job ("" if not recorded)
  reads  electrode health reads spent during this job (0 for routers that never read)

Input 2 (optional), the chip-end file, one row per setting, chip, router:

    track, setting, chip, router, dead

  dead   electrodes with health < 0.1 at the end of the sequence

Per-chip metrics (then averaged over chips):
  on_time       share of jobs with ok = 1
  eventual      share of jobs with got = 1
  first_fail    jobs before the first job with ok = 0 (the whole sequence if none)
  life          usable life: jobs until the rolling share of ok = 1 over `window` jobs first
                drops below `level` (the whole sequence if never); default window 50, level 0.5
  late_on_time  share of ok = 1 over the last third of the sequence (how a worn chip is used)
  reads_per_job health reads per job (sensing cost; one read = one electrode)
  dead          dead electrodes at the end (from the chip-end file)

    python -m medaroute.seq_scoring jobs.csv --ref ours [--end end.csv] [--out prefix]
"""
import argparse
import csv
import glob
import math
import os
from collections import defaultdict

import numpy as np

METRICS = ("on_time", "eventual", "first_fail", "life", "late_on_time", "reads_per_job", "dead")
JOB_FIELDS = ["track", "setting", "chip", "router", "job", "ok", "got", "t", "reads"]


# ------------------------------------------------------------------ loading
def _f(x):
    return float(x) if x not in ("", "nan", None) else np.nan


def load(path, end=None):
    """-> {setting: {router: {chip: dict(ok, got, t, reads arrays, dead)}}}; checks the pairing."""
    raw = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            raw[r["setting"]][r["router"]][int(r["chip"])].append(
                (int(r["job"]), int(r["ok"]), _f(r["got"]), _f(r["t"]), _f(r["reads"])))
    out = {}
    for s, routers in raw.items():
        out[s] = {}
        for n, chips in routers.items():
            out[s][n] = {}
            for c, rows in chips.items():
                rows.sort()
                a = np.array(rows, float)
                if not np.array_equal(a[:, 0], np.arange(len(a))):
                    raise ValueError(f"{s}/{n}/chip {c}: jobs must be numbered 0..n-1 without gaps")
                out[s][n][c] = {"ok": a[:, 1].astype(bool), "got": a[:, 2], "t": a[:, 3], "reads": a[:, 4],
                                "dead": np.nan}
    if end:
        with open(end, newline="") as f:
            for r in csv.DictReader(f):
                try:
                    out[r["setting"]][r["router"]][int(r["chip"])]["dead"] = _f(r["dead"])
                except KeyError:
                    raise ValueError(f"chip-end row without jobs: {r}") from None
    return out


def paired_chips(data, s, a, b):
    """Chips both routers ran in setting s, with the same job count (refuses a mismatch)."""
    chips = sorted(set(data[s][a]) & set(data[s][b]))
    for c in chips:
        if len(data[s][a][c]["ok"]) != len(data[s][b][c]["ok"]):
            raise ValueError(f"{s}, chip {c}: {a} and {b} ran different job counts")
    return chips


# ------------------------------------------------------------------ per-chip metrics
def first_fail(ok):
    ok = np.asarray(ok, bool)
    return int(np.argmax(~ok)) if (~ok).any() else len(ok)


def usable_life(ok, window=50, level=0.5):
    """Jobs until the rolling share of ok over `window` jobs first drops below `level`
    (as Experiment 17's summary; Experiment 11 used window 100)."""
    ok = np.asarray(ok, bool)
    if len(ok) < window:
        return len(ok)
    c = np.concatenate([[0], np.cumsum(ok.astype(np.int64))])
    wins = c[window:] - c[:-window]
    below = np.nonzero(wins < level * window - 1e-9)[0]
    return int(below[0] + window) if len(below) else len(ok)


def chip_metrics(d, window=50, level=0.5):
    ok = d["ok"]
    n = len(ok)
    k = n - math.ceil(n / 3)
    return {"on_time": float(ok.mean()),
            "eventual": float(np.mean(d["got"])) if np.isfinite(d["got"]).all() else np.nan,
            "first_fail": float(first_fail(ok)),
            "life": float(usable_life(ok, window, level)),
            "late_on_time": float(ok[k:].mean()),
            "reads_per_job": float(np.sum(d["reads"]) / n) if np.isfinite(d["reads"]).all() else np.nan,
            "dead": float(d["dead"])}


# ------------------------------------------------------------------ bootstrap over chips
def bootstrap_chips(groups, n_boot=10_000, seed=0):
    """groups: list of (a, b) per setting, arrays over the paired chips. Point and 95 % CI of
    mean(a - b), each setting weighted equally, chips resampled within each setting."""
    rng = np.random.default_rng(seed)
    point, boots = [], []
    for a, b in groups:
        d = np.asarray(a, float) - np.asarray(b, float)
        if len(d) == 0 or not np.isfinite(d).all():
            continue
        point.append(d.mean())
        boots.append(d[rng.integers(0, len(d), (n_boot, len(d)))].mean(1))
    if not point:
        return None
    m = np.mean(np.vstack(boots), 0)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return float(np.mean(point)), float(lo), float(hi)


def score(data, ref, settings=None, window=50, level=0.5, n_boot=10_000, seed=0):
    """Per-setting table (means over chips) and a pooled table vs the reference router."""
    settings = settings or sorted(data)
    names = sorted({n for s in settings for n in data[s]})
    ref_name = ref if ref in names else next((n for n in names if ref.lower() in n.lower()), None)
    if ref_name is None:
        raise ValueError(f"reference router {ref!r} not in results ({names})")
    M = {(s, n): {c: chip_metrics(d, window, level) for c, d in data[s][n].items()}
         for s in settings for n in data[s]}
    per = []
    for s in settings:
        for n in sorted(data[s]):
            m = M[(s, n)]
            per.append({"setting": s, "router": n, "chips": len(m),
                        **{k: float(np.mean([v[k] for v in m.values()])) for k in METRICS}})
    pooled = []
    for n in names:
        row = {"router": n}
        ss = [s for s in settings if n in data[s] and ref_name in data[s]]
        row["settings"] = len(ss)
        row["chips"] = sum(len(paired_chips(data, s, n, ref_name)) for s in ss)
        for k in METRICS:
            groups = []
            for s in ss:
                cs = paired_chips(data, s, n, ref_name)
                groups.append((np.array([M[(s, n)][c][k] for c in cs]), np.array([M[(s, ref_name)][c][k] for c in cs])))
            vals = [a.mean() for a, _ in groups if len(a) and np.isfinite(a).all()]
            row[k] = float(np.mean(vals)) if vals else np.nan
            row[k + "_vs_ref"] = (0.0, 0.0, 0.0) if n == ref_name else bootstrap_chips(groups, n_boot, seed)
        pooled.append(row)
    pooled.sort(key=lambda r: -r["on_time"])
    return ref_name, per, pooled


# ------------------------------------------------------------------ converters from stored runs
def exp17_to_long(root, jobs_csv, end_csv, track="S", tags=None):
    """Experiment 17/18-style folders: <root>/<tag>/chipNN_<policy>.npz with met, got, time,
    cumulative reads, final_D. Writes the job and chip-end files; returns the number of chips."""
    n = 0
    with open(jobs_csv, "w", newline="") as fj, open(end_csv, "w", newline="") as fe:
        wj, we = csv.writer(fj), csv.writer(fe)
        wj.writerow(JOB_FIELDS)
        we.writerow(["track", "setting", "chip", "router", "dead"])
        for d in sorted(glob.glob(os.path.join(root, "*"))):
            tag = os.path.basename(d)
            if not os.path.isdir(d) or (tags and tag not in tags):
                continue
            for f in sorted(glob.glob(os.path.join(d, "chip*_*.npz"))):
                name = os.path.basename(f)[:-4]
                chip, pol = int(name[4:6]), name[7:]
                z = np.load(f)
                reads = np.diff(np.concatenate([[0], z["reads"]]))
                for j in range(len(z["met"])):
                    wj.writerow([track, tag, chip, pol, j, int(z["met"][j]), int(z["got"][j]),
                                 f"{z['time'][j]:g}", int(reads[j])])
                we.writerow([track, tag, chip, pol, int((z["final_D"] < 0.1).sum())])
                n += 1
    return n


def exp11_to_long(folders, jobs_csv, end_csv, track="L"):
    """Experiment 11 folders (results/lifetime_wear*): chipN.csv (one row per method, in the
    order of the m0, m1, ... arrays of chipN_curves.npz) + per-job success curves. Delivery,
    time and reads were not stored per job, so got, t are empty and reads are 0."""
    n = 0
    with open(jobs_csv, "w", newline="") as fj, open(end_csv, "w", newline="") as fe:
        wj, we = csv.writer(fj), csv.writer(fe)
        wj.writerow(JOB_FIELDS)
        we.writerow(["track", "setting", "chip", "router", "dead"])
        for d in folders:
            tag = os.path.basename(os.path.normpath(d))
            for f in sorted(glob.glob(os.path.join(d, "chip*_curves.npz"))):
                chip = int(os.path.basename(f)[4:-11])
                with open(os.path.join(d, f"chip{chip}.csv"), newline="") as fh:
                    rows = list(csv.DictReader(fh))
                z = np.load(f)
                for i, r in enumerate(rows):
                    s = z[f"m{i}"]
                    for j in range(len(s)):
                        wj.writerow([track, tag, chip, r["method"], j, int(s[j]), "", "", 0])
                    we.writerow([track, tag, chip, r["method"], r["dead_electrodes"]])
                    n += 1
    return n


# ------------------------------------------------------------------ command line
def fmt(x, k=1.0, digits=1):
    if x is None:
        return "-"
    p, lo, hi = x
    return f"{k * p:+.{digits}f} [{k * lo:+.{digits}f}, {k * hi:+.{digits}f}]"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jobs")
    ap.add_argument("--ref", required=True)
    ap.add_argument("--end", default=None)
    ap.add_argument("--settings", nargs="*")
    ap.add_argument("--window", type=int, default=50)
    ap.add_argument("--level", type=float, default=0.5)
    ap.add_argument("--boot", type=int, default=10_000)
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    data = load(a.jobs, a.end)
    ref, per, pooled = score(data, a.ref, a.settings, a.window, a.level, a.boot)
    print(f"reference: {ref}; settings: {len(a.settings or data)}")
    print(f"{'router':40s} {'chips':>5s} {'on-time':>8s} {'vs ref (pts)':>20s} {'life':>6s} {'vs ref (jobs)':>22s} "
          f"{'1st fail':>8s} {'reads/job':>9s} {'dead':>6s}")
    for r in pooled:
        print(f"{r['router'][:40]:40s} {r['chips']:5d} {100 * r['on_time']:7.1f}% {fmt(r['on_time_vs_ref'], 100):>20s} "
              f"{r['life']:6.0f} {fmt(r['life_vs_ref']):>22s} {r['first_fail']:8.1f} {r['reads_per_job']:9.1f} "
              f"{r['dead']:6.1f}")
    if a.out:
        with open(a.out + "_per_setting.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(per[0]))
            w.writeheader()
            w.writerows(per)
        with open(a.out + "_pooled.csv", "w", newline="") as f:
            keys = list(pooled[0])
            w = csv.writer(f)
            w.writerow(keys)
            for r in pooled:
                w.writerow([";".join(f"{x:.4f}" for x in r[k]) if isinstance(r[k], tuple) else r[k] for k in keys])
    return pooled


if __name__ == "__main__":
    main()
