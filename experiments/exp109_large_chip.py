"""
Experiment 109: a 60 x 60 chip with 8 droplets (track M-k4's construction with size 60 and k = 8; 30 and 50 %
blocked, 15 tasks each, one die), on time at 2 x the least time, and the time of a whole task run (s, one core per
worker). joint-on-time-fast is left out: about 200 s per task here.

    python experiments/exp109_large_chip.py
"""
import json
import math
import os
import sys
import time
from dataclasses import replace
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench import get_router                                  # noqa: E402
from medabench.multi import run_multi                             # noqa: E402
from medabench.tracks import TRACKS, make_multi                   # noqa: E402
from medaroute import scoring                                      # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402

OUT = os.path.join(ROOT, "results", "large_chip")
K = 8
TR = replace(TRACKS["M-k4"], name="M-k8-60", droplets=(K,), levels=(0.3, 0.5), n=15, size=60,
             description="60 x 60 chip, 8 droplets (Experiment 109).")
ROUTERS = [r for r in os.environ.get("ROUTERS", "seq-health-astar,seq-hv-reshaping,joint-hv-nodes-5").split(",")]
JOBS = os.environ.get("JOBS_FILE", "jobs.jsonl")


def job(arg):
    li, i, r = arg
    chip, S, G, (_, b_nd), seed, _ = make_multi(TR, K, li, i)
    D = math.ceil(2.0 * max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(K)))
    R = get_router(r)
    R.reset(TR.name, i)
    t0 = time.perf_counter()
    ok, t, _, _ = run_multi(R, chip, S, G, b_nd, np.random.default_rng(seed + 1))
    out = (float(ok and t <= D), time.perf_counter() - t0)
    with open(os.path.join(OUT, JOBS), "a") as f:          # saved as it goes
        f.write(json.dumps({"level": li, "task": i, "router": r, "on_time": out[0], "seconds": out[1]}) + "\n")
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    open(os.path.join(OUT, JOBS), "w").close()
    jobs = [(li, i, r) for r in ROUTERS for li in range(len(TR.levels)) for i in range(TR.n)]
    with Pool(4) as pool:
        res = pool.map(job, jobs, chunksize=1)
    ok = {(r, li): np.array([o for (l2, i, r2), (o, _) in zip(jobs, res) if r2 == r and l2 == li]) for r in ROUTERS
          for li in range(len(TR.levels))}
    sec = {r: np.array([s for (l2, i, r2), (_, s) in zip(jobs, res) if r2 == r]) for r in ROUTERS}
    md = ["# Experiment 109: 60 x 60 chip, 8 droplets (30 and 50 % blocked, 15 tasks each, one die)", "",
          "| router | on time | vs joint planning (limit 5) | s per task, median | 90th pct |", "|---|---|---|---|---|"]
    for r in ROUTERS:
        d = scoring.bootstrap_diff([(ok[(r, li)], ok[("joint-hv-nodes-5", li)]) for li in range(len(TR.levels))],
                                   n_boot=5000)
        md.append(f"| {r} | {100 * np.mean([ok[(r, li)].mean() for li in range(len(TR.levels))]):.1f} % | "
                  f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | {np.median(sec[r]):.1f} | "
                  f"{np.percentile(sec[r], 90):.1f} |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
