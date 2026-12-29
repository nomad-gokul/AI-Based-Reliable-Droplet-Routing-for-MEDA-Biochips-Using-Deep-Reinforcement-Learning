"""
Experiment 128: chip life on a 60 x 60 chip (L-simple-s60, L-elfar-s60: the L tracks' construction, 6 sites,
10 chips x 1,000 jobs) against the 30 x 30 tracks; mean per-job success over each chip's jobs, ours against each
router, 95 % CI over the 10 chips and the number of chips on which ours is ahead.

    python -m medabench.score --router R --track T   (R = hv-reshaping, health-astar, shiro2022, astar)
    python experiments/exp128_life_s60.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

OUT = os.path.join(ROOT, "results", "wear_rate")
ROUTERS = ["hv-reshaping", "health-astar", "shiro2022", "astar"]
TRACKS = [("L-simple", "simple wear, 30 x 30"), ("L-simple-s60", "simple wear, 60 x 60"), ("L-elfar", "Elfar wear, 30 x 30"), ("L-elfar-s60", "Elfar wear, 60 x 60")]


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 128: chip life on a 60 x 60 chip (10 chips x 1,000 jobs)", "",
          "| track | " + " | ".join(ROUTERS) + " |", "|---|" + "---|" * len(ROUTERS)]
    for t, label in TRACKS:
        S = {r: np.load(os.path.join(ROOT, "results", "benchmark", t, r + ".npz"))["success"].mean(1) for r in ROUTERS}
        cells = [f"{100 * S['hv-reshaping'].mean():.1f} %"]
        for r in ROUTERS[1:]:
            pt, lo, hi = ss.bootstrap_chips([(S["hv-reshaping"], S[r])])
            w = int((S["hv-reshaping"] > S[r]).sum())
            cells.append(f"{100 * S[r].mean():.1f} % (ours {100 * pt:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}], {w}/10 chips)")
        md.append(f"| {label} | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_s60.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
