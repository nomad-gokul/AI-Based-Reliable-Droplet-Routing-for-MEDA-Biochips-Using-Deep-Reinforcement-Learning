"""
Experiment 269: Exp 266 over chip life. Min expected cycles plus lambda x time (abl-health-lin-*, lambda = 1, 3 and
10, the best region on the realistic boards) over 1,000 jobs on each of 10 chips of L-elfar-real and L-simple-real.
Share of jobs on time over the chip's life; ours minus each, 95 % bootstrap over chips.

    python -m medabench.score --router abl-health-lin-K --track T   (K = 1, 3, 10; T = L-elfar-real, L-simple-real)
    python experiments/exp269_cycles_plus_time_life.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "ablation")
K = {"abl-health-lin-1": "1", "abl-health-lin-3": "3", "abl-health-lin-10": "10"}


def main():
    md = ["# Experiment 269: min expected cycles plus lambda x time over chip life", "",
          "Share of jobs on time over 1,000 jobs per chip, mean over 10 chips; brackets: ours minus it, 95 % CI over chips.", "",
          "| track | ours | " + " | ".join(f"lambda {v}" for v in K.values()) + " |", "|---|---|" + "---|" * len(K)]
    for t in ("L-elfar-real", "L-simple-real"):
        L = {r: np.load(os.path.join(RES, t, f"{r}.npz"))["success"].mean(1) for r in ["hv-reshaping"] + list(K)}
        cells = []
        for r in K:
            d = ss.bootstrap_chips([(L["hv-reshaping"], L[r])])
            cells.append(f"{100 * L[r].mean():.1f} % ({100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}])")
        md.append(f"| {t} | {100 * L['hv-reshaping'].mean():.1f} % | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_cycles_plus_time_life.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
