"""
Experiment 25 - Experiment 18 (hidden defects) re-run with per-job data saved (backlog P2c).

Exp 18 stored only chip aggregates in runs.jsonl, so track D of the benchmark could not be
scored. This script re-runs every stored Exp 18 setting (its config.json, the chips and
policies found in its runs.jsonl) with the SAME code path and seeds as
experiments/exp18_hidden_defects.py (that file is not edited; its run_one is copied below
because the original parses argv at import time), and saves per job:

    met (on time), got (delivered), time, cumulative reads, final true health

as results/hidden_defects_jobs/<tag>/chipNN_<policy>.npz (the Exp 17 format, so
medaroute.seq_scoring.exp17_to_long reads it). Every re-run is checked against the stored
Exp 18 aggregates (met, got, first/last quarter, mean time, reads/job, flags, defects);
a mismatch is reported, not hidden.

  python experiments/exp25_hidden_defects_jobs.py [--workers 14] [--tags h0.05_c1 ...]
"""
import argparse
import json
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute.shapes import shape_library  # noqa: E402
from medaroute.sensing import lambda_bins, run_job, graph  # noqa: E402
from medaroute.hidden_faults import HiddenChip, DefectRouter  # noqa: E402

SRC = os.path.join(HERE, "..", "results", "hidden_defects")
DST = os.path.join(HERE, "..", "results", "hidden_defects_jobs")
KEYS = ("met", "got", "met_first", "met_last", "time", "reads_per_job", "flagged",
        "true_pos", "hidden_used", "hidden")


def make_ports(rng, size, hh, ww, n, sep):  # identical to Exp 18
    ports = []
    for _ in range(100_000):
        q = (int(rng.integers(0, size - hh + 1)), int(rng.integers(0, size - ww + 1)))
        if all(max(abs(q[0] - r[0]), abs(q[1] - r[1])) >= sep for r in ports):
            ports.append(q)
            if len(ports) == n:
                return ports
    raise RuntimeError("ports")


def run_one(job):
    """Exp 18's run_one, plus per-job reads and the final health map."""
    tag, cfg, c, policy = job
    a = argparse.Namespace(**cfg)
    shapes = shape_library(12)
    base = shapes.index((3, 4))
    rng = np.random.default_rng(10_000 + c)
    ports = make_ports(rng, a.size, *shapes[base], a.ports, max(8, a.size // 4))
    jobs = [tuple(rng.choice(len(ports), 2, replace=False)) for _ in range(a.tasks)]
    G = graph(a.size, shapes)
    ones = np.ones((a.size, a.size))
    chip = HiddenChip(a.size, np.random.default_rng(20_000 + c), hidden=a.hidden,
                      cluster=a.cluster, fault_rate=a.fault)
    router = DefectRouter(policy, a.size, shapes, lambda_bins(), a.fault, a.bits,
                          prior=a.prior, rng=np.random.default_rng(40_000 + c))
    ex = np.random.default_rng(30_000 + c)
    met = np.zeros(a.tasks, bool); got = np.zeros(a.tasks, bool); tt = np.zeros(a.tasks)
    reads = np.zeros(a.tasks, np.int64)
    ideal = {}
    t0 = time.time()
    for k, (i, j) in enumerate(jobs):
        s, g = (*ports[i], base), (*ports[j], base)
        if (i, j) not in ideal:
            ideal[(i, j)] = sum(d for _, d, _ in G.plan(ones, s, g, "time", True))
        T = ideal[(i, j)]
        met[k], got[k], tt[k] = run_job(router, chip, s, g, math.ceil(a.slack * T), 10 * T, ex)
        reads[k] = chip.reads
    fl, hid = router.flagged(), chip.hidden
    used = chip.n > 0
    q = len(jobs) // 4
    d = os.path.join(DST, tag)
    os.makedirs(d, exist_ok=True)
    np.savez_compressed(os.path.join(d, f"chip{c:02d}_{policy}.npz"), met=met, got=got, time=tt,
                        reads=reads, final_D=chip.D(), final_D_wear=chip.D_wear(), hidden=hid)
    return {"tag": tag, "chip": c, "policy": policy, "met": float(met.mean()), "got": float(got.mean()),
            "met_first": float(met[:q].mean()), "met_last": float(met[-q:].mean()),
            "time": float(tt.mean()), "reads_per_job": chip.reads / a.tasks,
            "flagged": int(fl.sum()), "true_pos": int((fl & hid).sum()),
            "hidden_used": int((hid & used).sum()), "hidden": int(hid.sum()),
            "secs": round(time.time() - t0, 1)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--workers", type=int, default=14)
    p.add_argument("--tags", nargs="*")
    args = p.parse_args()
    work, stored = [], {}
    for tag in sorted(os.listdir(SRC)):
        d = os.path.join(SRC, tag)
        if not os.path.isdir(d) or (args.tags and tag not in args.tags):
            continue
        cfg = json.load(open(os.path.join(d, "config.json")))
        for r in map(json.loads, open(os.path.join(d, "runs.jsonl"))):
            stored[(tag, r["chip"], r["policy"])] = r
            if not os.path.exists(os.path.join(DST, tag, f"chip{r['chip']:02d}_{r['policy']}.npz")):
                work.append((tag, cfg, r["chip"], r["policy"]))
    print(f"{len(stored)} stored chip runs, {len(work)} to run, {args.workers} workers", flush=True)
    os.makedirs(DST, exist_ok=True)
    t0, bad = time.time(), 0
    with Pool(args.workers) as pool, open(os.path.join(DST, "rerun.jsonl"), "a") as fh:
        for n, r in enumerate(pool.imap_unordered(run_one, work), 1):
            s = stored[(r["tag"], r["chip"], r["policy"])]
            diff = [k for k in KEYS if abs(float(r[k]) - float(s[k])) > 1e-9]
            r["matches_exp18"] = not diff
            bad += bool(diff)
            fh.write(json.dumps(r) + "\n"); fh.flush()
            print(f"[{n:3d}/{len(work)}] {r['tag']:16s} chip {r['chip']:2d} {r['policy']:9s} "
                  f"on-time {r['met']:6.1%} reads/job {r['reads_per_job']:6.1f} "
                  f"{'OK' if not diff else 'MISMATCH ' + ','.join(diff)} {time.time() - t0:5.0f}s",
                  flush=True)
    print(f"done: {len(work)} runs in {time.time() - t0:.0f} s, {bad} mismatches with Exp 18", flush=True)


if __name__ == "__main__":
    main()
