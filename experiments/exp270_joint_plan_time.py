"""
Experiment 270: is joint planning fast enough on the realistic board? Exp 238 timed single-droplet planning against a
MEDA cycle of about 1 s (Liang et al., CASES 2020). Here the joint plan (CBS over all droplets with our step cost, node
limit 120; joint-hv-reshaping.begin) and the sequential plan (seq-hv-reshaping.begin) on M-hard-r-real and
M-hard-r-real-mh: the first 10 tasks of every droplet count and blockage level, one core, ms; median, 90th percentile
and maximum. A plan is made once per task; replans after stalls are not timed.

    python experiments/exp270_joint_plan_time.py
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
R = [("joint-hv-reshaping", "joint planning (ours)"), ("seq-hv-reshaping", "sequential reshaping (ours)")]
N = 10


def main():
    md = ["# Experiment 270: planning time of one multi-droplet task on the realistic board (ms, one core)", "",
          "| track | droplets | tasks | " + " | ".join(f"{lab} median / p90 / max" for _, lab in R) + " |",
          "|---|---|---|" + "---|" * len(R)]
    for tn in ("M-hard-r-real", "M-hard-r-real-mh"):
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
    open(os.path.join(OUT, "SUMMARY_joint_real.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
