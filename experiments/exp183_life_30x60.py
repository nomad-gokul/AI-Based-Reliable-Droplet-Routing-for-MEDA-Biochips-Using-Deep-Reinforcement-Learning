"""
Experiment 183: chip life on the fabricated chip's 30 x 60 shape (L-simple-30x60, L-elfar-30x60: the lifetime tracks
with a 30 x 60 chip; six sites, 10 chips x 1,000 jobs). Per-job success of ours, health-aware A*, Shiro 2022 and A*,
against the square 30 x 30 tracks; lead of ours over each with the per-chip bootstrap.

    python -m medabench.score --router R --track L-<simple|elfar>-30x60   (R = hv-reshaping, health-astar, shiro2022, astar)
    python experiments/exp183_life_30x60.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "chip_size")
R = [("health-astar", "health-aware A*"), ("shiro2022", "Shiro 2022"), ("astar", "A*")]


def main():
    md = ["# Experiment 183: chip life on a 30 x 60 chip (10 chips x 1,000 jobs, per-job success)", "",
          "| track | ours | " + " | ".join(lab for _, lab in R) + " |", "|---|---|" + "---|" * len(R)]
    for t in ("L-simple", "L-simple-30x60", "L-elfar", "L-elfar-30x60"):
        S = {r: np.load(os.path.join(RES, t, f"{r}.npz"))["success"].mean(1) for r in ["hv-reshaping"] + [x for x, _ in R]}
        cells = []
        for r, _ in R:
            d = ss.bootstrap_chips([(S["hv-reshaping"], S[r])])
            cells.append(f"{100 * S[r].mean():.1f} % (ours {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}], "
                         f"{(S['hv-reshaping'] > S[r]).sum()}/10)")
        md.append(f"| {t} | {100 * S['hv-reshaping'].mean():.1f} % | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_life_30x60.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
