"""
Experiment 281 (timing): joint-prioritised-st (no CBS nodes; straight to prioritised planning in space and time over
droplet orders) against joint-hv-nodes-5: planning time of one task as in Exp 276 (first 10 tasks of every droplet
count and blockage level, one core, ms; median / 90th percentile / maximum) on M-hard-r-real and M-hard-r-real-k4.

    python experiments/exp281_prioritised_st_time.py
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
FB = ("joint-prioritised-st", "joint-hv-nodes-5")
JOBS = [("M-hard-r-real", FB), ("M-hard-r-real-k4", FB)]
N = 10


def main():
    md = ["# Experiment 281: planning time without CBS (ms, one core)", "",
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
    open(os.path.join(OUT, "SUMMARY_joint_real_pst.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
