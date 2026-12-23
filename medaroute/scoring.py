"""
Scoring for the MEDA routing benchmark (backlog item P2; definitions in docs/research/benchmark_metrics.md).

Input: a results file in the benchmark's long format, one row per (setting, task, router):

    track, setting, task, router, ok, t, T      (+ optional: violations, reads, decision_ms)

  ok   1 if every droplet arrived within the eventual budget (10 x T), else 0
  t    finishing time of the last droplet (time steps); ignored when ok = 0
  T    least possible time of the task on a fresh chip (the deadline reference)

Metrics (per setting and router; a "setting" is one track configuration, e.g. "k3_b0.4"):
  on_time      share of tasks with ok = 1 and t <= ceil(slack * T)  (v1.0 rule, decided in P2c);
               rule="<" gives t < ceil(slack * T), the rule of the multi-droplet harness (Exps 12-24).
               Exp 6 (track B) used "<=" (its env counts arrival on the last allowed step).
  eventual     share of tasks with ok = 1
  paired time  geometric mean of t_router / t_ref over tasks BOTH routers solved (ok = 1); < 1 is faster
  CIs          95 % paired bootstrap over tasks (stratified by setting for pooled numbers),
               on the difference router - reference, with the same resampled tasks for both

    python -m medaroute.scoring results.csv --ref "Joint planning" --slack 2.0 [--tiers tiers.csv]
"""
import argparse
import csv
import warnings
from collections import defaultdict

import numpy as np

TIER_ORDER = ("easy", "medium", "hard", "stress", "excluded")
HEADLINE_TIERS = ("medium", "hard")


# ------------------------------------------------------------------ loading
def load(path):
    """Read a long-format results file -> {setting: {router: dict(task=..., ok=..., t=..., T=...)}}."""
    data = defaultdict(lambda: defaultdict(lambda: {"task": [], "ok": [], "t": [], "T": []}))
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            d = data[r["setting"]][r["router"]]
            d["task"].append(int(r["task"]))
            d["ok"].append(int(r["ok"]))
            d["t"].append(float(r["t"]) if r["t"] not in ("", "nan") else np.nan)
            d["T"].append(float(r["T"]))
    out = {}
    for s, routers in data.items():
        out[s] = {}
        for name, d in routers.items():
            order = np.argsort(d["task"])
            out[s][name] = {k: np.asarray(v)[order] for k, v in d.items()}
        tasks = [tuple(v["task"]) for v in out[s].values()]
        if any(x != tasks[0] for x in tasks):
            raise ValueError(f"setting {s}: routers were not run on the same tasks (paired scoring needs that)")
    return out


def wide_to_long(src, dst, track="M"):
    """Convert Experiment 24's per_task.csv (one column pair per router) to the long format."""
    with open(src, newline="") as f:
        rows = list(csv.DictReader(f))
    routers = [c[:-3] for c in rows[0] if c.endswith("|ok")]
    with open(dst, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["track", "setting", "task", "router", "ok", "t", "T"])
        for r in rows:
            s = f"k{r['droplets']}_b{float(r['blockage']):.1f}"
            for m in routers:
                w.writerow([track, s, r["task"], m, r[m + "|ok"], r[m + "|t"], r["T"]])
    return routers


# ------------------------------------------------------------------ metrics
def on_time(d, slack, rule="<="):
    """Per-task 0/1: solved and finished by ceil(slack * T) (rule "<="; v1.0) or before it
    (rule "<"; the multi-droplet harness of Experiments 12-24)."""
    t = np.where(d["ok"] == 1, d["t"], np.inf)
    D = np.ceil(slack * d["T"])
    if rule == "<=":
        return ((d["ok"] == 1) & (t <= D)).astype(float)
    if rule == "<":
        return ((d["ok"] == 1) & (t < D)).astype(float)
    raise ValueError(f"rule must be '<=' or '<', not {rule!r}")


def eventual(d):
    return (d["ok"] == 1).astype(float)


def paired_ratio(d, ref):
    """t_router / t_ref per task, only on tasks both solved (NaN elsewhere)."""
    both = (d["ok"] == 1) & (ref["ok"] == 1)
    r = np.full(len(both), np.nan)
    r[both] = d["t"][both] / ref["t"][both]
    return r


def bootstrap_diff(groups, n_boot=10_000, seed=0, stat="mean"):
    """Stratified paired bootstrap.

    groups: list of (a, b) arrays per setting, aligned per task; a = router, b = reference
    (NaN entries are tasks that do not count, e.g. not solved by both for paired time).
    Returns (point estimate, low, high) of mean(a) - mean(b) for stat="mean", or of the NaN-skipping
    mean of a for stat="ratio" (a holds per-task log time ratios; b ignored), pooled with equal
    weight per setting.
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)       # settings with no paired task give NaN
        return _bootstrap(groups, n_boot, seed, stat)


def _bootstrap(groups, n_boot, seed, stat):
    rng = np.random.default_rng(seed)
    point, boots = [], []
    for a, b in groups:
        n = len(a)
        idx = rng.integers(0, n, (n_boot, n))
        A = a[idx]
        if stat == "mean":
            B = b[idx]
            point.append(np.mean(a) - np.mean(b))
            boots.append(A.mean(1) - B.mean(1))
        else:
            point.append(np.nanmean(a) if np.isfinite(a).any() else np.nan)
            boots.append(np.nanmean(A, 1))
    p = float(np.nanmean(point))
    m = np.nanmean(np.vstack(boots), 0)
    lo, hi = np.nanpercentile(m, [2.5, 97.5])
    return p, float(lo), float(hi)


def tiers_from_results(data, slack, rule="<="):
    """Tier of each setting by the rule of benchmark_spec.md section 4 (best router in this file)."""
    out = {}
    for s, routers in data.items():
        s_on = max(on_time(d, slack, rule).mean() for d in routers.values())
        s_ev = max(eventual(d).mean() for d in routers.values())
        out[s] = ("easy" if s_on >= 0.85 else "medium" if s_on >= 0.40 else "hard" if s_on >= 0.10
                  else "stress" if s_ev >= 0.50 else "excluded")
    return out


def load_tiers(path):
    with open(path, newline="") as f:
        return {r["setting"]: r["tier"] for r in csv.DictReader(f)}


def score(data, ref, slack, tiers=None, n_boot=10_000, seed=0, rule="<="):
    """Per-setting table and the leaderboard (headline = medium + hard on-time; stress = eventual)."""
    tiers = tiers or tiers_from_results(data, slack, rule)
    names = list(next(iter(data.values())))
    ref_name = next((n for n in names if n == ref), None) or next((n for n in names if ref.lower() in n.lower()), None)
    if ref_name is None:
        raise ValueError(f"reference router {ref!r} not in results ({names})")
    per_setting = []
    for s in sorted(data):
        R = data[s][ref_name]
        for n in names:
            d = data[s][n]
            pr = paired_ratio(d, R)
            per_setting.append(dict(setting=s, tier=tiers.get(s, "?"), router=n, n=len(d["ok"]),
                                    on_time=on_time(d, slack, rule).mean(), eventual=eventual(d).mean(),
                                    paired_time_ratio=float(np.exp(np.nanmean(np.log(pr)))) if np.isfinite(pr).any() else np.nan,
                                    n_paired=int(np.isfinite(pr).sum())))
    board = []
    for n in names:
        row = dict(router=n)
        for label, ts, metric in (("headline_on_time", HEADLINE_TIERS, "on"),
                                  ("easy_on_time", ("easy",), "on"),
                                  ("stress_eventual", ("stress",), "ev")):
            ss = [s for s in sorted(data) if tiers.get(s) in ts]
            if not ss:
                row[label] = row[label + "_vs_ref"] = None
                continue
            f = (lambda d: on_time(d, slack, rule)) if metric == "on" else eventual
            groups = [(f(data[s][n]), f(data[s][ref_name])) for s in ss]
            row[label] = float(np.mean([a.mean() for a, _ in groups]))
            row[label + "_vs_ref"] = bootstrap_diff(groups, n_boot, seed) if n != ref_name else (0.0, 0.0, 0.0)
        ss = [s for s in sorted(data) if tiers.get(s) in HEADLINE_TIERS + ("stress",)]
        groups = [(np.log(paired_ratio(data[s][n], data[s][ref_name])), None) for s in ss]
        row["time_ratio_vs_ref"] = (tuple(float(np.exp(x)) for x in bootstrap_diff(groups, n_boot, seed, stat="ratio"))
                                    if n != ref_name and ss else (1.0, 1.0, 1.0))
        board.append(row)
    board.sort(key=lambda r: -(r["headline_on_time"] or 0))
    return ref_name, tiers, per_setting, board


def fmt_ci(x, pct=True):
    if x is None:
        return "-"
    p, lo, hi = x
    k = 100 if pct else 1
    return f"{k * p:+.1f} [{k * lo:+.1f}, {k * hi:+.1f}]" if pct else f"{p:.3f} [{lo:.3f}, {hi:.3f}]"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results")
    ap.add_argument("--ref", required=True, help="reference router (exact name or a unique substring)")
    ap.add_argument("--slack", type=float, default=2.0)
    ap.add_argument("--rule", choices=["<=", "<"], default="<=", help="on-time rule (v1.0: <=)")
    ap.add_argument("--tiers", default=None, help="CSV with setting,tier (default: computed from this file)")
    ap.add_argument("--boot", type=int, default=10_000)
    ap.add_argument("--out", default=None, help="write the per-setting table and leaderboard as CSV with this prefix")
    a = ap.parse_args(argv)
    data = load(a.results)
    ref, tiers, per, board = score(data, a.ref, a.slack, load_tiers(a.tiers) if a.tiers else None, a.boot,
                                   rule=a.rule)
    counts = {x: sum(v == x for v in tiers.values()) for x in TIER_ORDER}
    print(f"deadline {a.slack}x, reference: {ref}; tiers: " + ", ".join(f"{k} {v}" for k, v in counts.items() if v))
    print(f"\n{'router':52s} {'medium+hard on-time':>20s} {'vs ref (pts, 95% CI)':>24s} "
          f"{'stress eventual':>16s} {'time / ref (95% CI)':>24s}")
    for r in board:
        h = "-" if r["headline_on_time"] is None else f"{100 * r['headline_on_time']:.1f}%"
        e = "-" if r["stress_eventual"] is None else f"{100 * r['stress_eventual']:.1f}%"
        print(f"{r['router'][:52]:52s} {h:>20s} {fmt_ci(r.get('headline_on_time_vs_ref')):>24s} "
              f"{e:>16s} {fmt_ci(r['time_ratio_vs_ref'], pct=False):>24s}")
    if a.out:
        with open(a.out + "_per_setting.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(per[0]))
            w.writeheader()
            w.writerows(per)
        with open(a.out + "_leaderboard.csv", "w", newline="") as f:
            keys = ["router", "headline_on_time", "headline_on_time_vs_ref", "easy_on_time", "easy_on_time_vs_ref",
                    "stress_eventual", "stress_eventual_vs_ref", "time_ratio_vs_ref"]
            w = csv.writer(f)
            w.writerow(keys)
            for r in board:
                w.writerow([r.get(k) if not isinstance(r.get(k), tuple) else ";".join(f"{x:.4f}" for x in r[k])
                            for k in keys])
    return board


if __name__ == "__main__":
    main()
