"""
Experiment 289: Exp 288's timing after indexing the constraint checks by rectangle (medaroute/multi.py, low_level: each
rectangle's close constraints are found once per search, then only their time intervals are checked; same plans, and
re-scoring three joint planners gives byte-identical results). One task as in Exp 276 (first 10 tasks of every
droplet count and blockage level, one core, ms; median / 90th percentile / maximum) on M-hard-r-real-k4 and the
five-droplet half of M-hard-r-real-k56, for joint-prioritised-st-rot and joint-prioritised-st.

    python experiments/exp289_indexed_checks_time.py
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
FB = ("joint-prioritised-st-rot", "joint-prioritised-st")
JOBS = [("M-hard-r-real-k4", FB), ("M-hard-r-real-k56", FB)]
N = 10


def main():
    md = ["# Experiment 289: planning time with indexed constraint checks (ms, one core)", "",
          "| track | droplets | tasks | router | median / p90 / max |", "|---|---|---|---|---|"]
    for tn, routers in JOBS:
        tr = TRACKS[tn]
        for k in [d for d in tr.droplets if d <= 5]:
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
    open(os.path.join(OUT, "SUMMARY_joint_real_indexed.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
