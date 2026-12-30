"""
Experiment 268: does a more cautious exponent make a chip last longer? Exp 267 on chip life: duration / p ** k with
k = 0.5, 0.75, 1.25, 1.5 and 2 (abl-time-k*; ours k = 1) over 1,000 jobs on each of 10 chips of L-elfar-real (Exp 221)
and L-simple-real (Exp 259). Share of jobs on time over the chip's life; ours minus each, 95 % bootstrap over chips.

    python -m medabench.score --router abl-time-kK --track T   (K = 05, 075, 125, 15, 2; T = L-elfar-real, L-simple-real)
    python experiments/exp268_cost_exponent_life.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "ablation")
K = {"abl-time-k05": "0.5", "abl-time-k075": "0.75", "abl-time-k125": "1.25", "abl-time-k15": "1.5", "abl-time-k2": "2"}


def main():
    md = ["# Experiment 268: the exponent k in duration / p ^ k over chip life (ours: k = 1)", "",
          "Share of jobs on time over 1,000 jobs per chip, mean over 10 chips; brackets: ours minus it, 95 % CI over chips.", "",
          "| track | ours (k = 1) | " + " | ".join(f"k = {v}" for v in K.values()) + " |", "|---|---|" + "---|" * len(K)]
    for t in ("L-elfar-real", "L-simple-real"):
        L = {r: np.load(os.path.join(RES, t, f"{r}.npz"))["success"].mean(1) for r in ["hv-reshaping"] + list(K)}
        cells = []
        for r in K:
            d = ss.bootstrap_chips([(L["hv-reshaping"], L[r])])
            cells.append(f"{100 * L[r].mean():.1f} % ({100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}])")
        md.append(f"| {t} | {100 * L['hv-reshaping'].mean():.1f} % | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_cost_exponent_life.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
