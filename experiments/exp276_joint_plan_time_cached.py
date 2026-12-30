"""
Experiment 276: the joint planner with each state's candidate steps kept for the whole search (medaroute/multi.py,
low_level's tcache; Exps 270-275 found 85 % of the time in recomputing them). The plans are unchanged: re-scoring
joint-hv-nodes-5 and joint-hv-reshaping on M-hard-r-real gives byte-identical results. Planning time of one task as in
Exps 270, 271 and 275 (first 10 tasks of every droplet count and blockage level, one core, ms; median / 90th
percentile / maximum), now with the cache.

    python experiments/exp276_joint_plan_time_cached.py
"""
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench import get_router                                  # noqa: E402
from medabench.api import ChipView                                # noqa: E402
from medabench.tracks import TRACKS, make_multi                   # noqa: E402

OUT = os.path.join(ROOT, "results", "planning_time_new")
JOBS = [("M-hard-r-real", ("joint-hv-reshaping", "joint-hv-nodes-5")),
        ("M-hard-r-real-mh", ("joint-hv-reshaping", "joint-hv-nodes-5")),
        ("M-hard-r-real-k4", ("joint-hv-nodes-5",)), ("M-hard-r-real-k56", ("joint-hv-nodes-5",))]
N = 10


def main():
    md = ["# Experiment 276: planning time of one multi-droplet task with the step cache (ms, one core)", "",
          "| track | droplets | tasks | router | median / p90 / max |", "|---|---|---|---|---|"]
    for tn, routers in JOBS:
        tr = TRACKS[tn]
        for k in tr.droplets:
            for r in routers:
                t = []
                for li in range(len(tr.levels)):
                    for i in range(N):
                        chip, S, G, (b_dl, _), _, _ = make_multi(tr, k, li, i)
                        P = get_router(r)
                        P.reset(tn, i)
                        t0 = time.perf_counter()
                        P.begin(ChipView(chip), list(S), list(G), b_dl)
                        t.append(1000 * (time.perf_counter() - t0))
                md.append(f"| {tn} | {k} | {len(t)} | {r} | {np.median(t):.0f} / {np.percentile(t, 90):.0f} / {max(t):.0f} |")
                print(md[-1], flush=True)
    open(os.path.join(OUT, "SUMMARY_joint_real_cached.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
