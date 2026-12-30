"""
Experiment 275: Exp 271 for four, five and six droplets (M-hard-r-real-k4, M-hard-r-real-k56; Exps 273, 274): the
first 10 tasks of every droplet count and blockage level, one core, ms; median, 90th percentile and maximum of one
joint plan with the 5-node CBS limit.

    python experiments/exp275_joint_plan_time_k456.py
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
R = [("joint-hv-nodes-5", "joint planning, 5-node limit")]
N = 10


def main():
    md = ["# Experiment 275: planning time, 5-node CBS limit, of one multi-droplet task on the realistic board (ms, one core)", "",
          "| track | droplets | tasks | " + " | ".join(f"{lab} median / p90 / max" for _, lab in R) + " |",
          "|---|---|---|" + "---|" * len(R)]
    for tn in ("M-hard-r-real-k4", "M-hard-r-real-k56"):
        tr = TRACKS[tn]
        for k in tr.droplets:
            t = {r: [] for r, _ in R}
            for li in range(len(tr.levels)):
                for i in range(N):
                    chip, S, G, (b_dl, _), _, _ = make_multi(tr, k, li, i)
                    for r, _ in R:
                        P = get_router(r)
                        P.reset(tn, i)
                        view = ChipView(chip)
                        t0 = time.perf_counter()
                        P.begin(view, list(S), list(G), b_dl)
                        t[r].append(1000 * (time.perf_counter() - t0))
            md.append(f"| {tn} | {k} | {len(t[R[0][0]])} | " + " | ".join(
                f"{np.median(t[r]):.0f} / {np.percentile(t[r], 90):.0f} / {max(t[r]):.0f}" for r, _ in R) + " |")
            print(md[-1], flush=True)
    open(os.path.join(OUT, "SUMMARY_joint_real_n5_k456.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
