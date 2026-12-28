"""
Experiment 103: the chip-life lead under faster and slower wear. L-elfar with Elfar's per-electrode c multiplied by
0.5 (wear twice as fast, L-elfar-w05) and 2 (half as fast, L-elfar-w2), same chips, sites and task orders; mean
per-job success over each chip's 1,000 jobs, ours against each router, 95 % CI over the 10 chips.

    python -m medabench.score --router R --track L-elfar-w05   (and -w2; R = hv-reshaping, health-astar, shiro2022, astar)
    python experiments/exp103_wear_rate.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

OUT = os.path.join(ROOT, "results", "wear_rate")
ROUTERS = ["hv-reshaping", "health-astar", "shiro2022", "astar"]
TRACKS = [("L-elfar-w05", "twice as fast"), ("L-elfar", "Elfar's rates"), ("L-elfar-w2", "half as fast"),
          ("L-elfar-t35", "tau 0.3-0.5 (deeper)"), ("L-elfar-t79", "tau 0.7-0.9 (shallower)")]


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 103: chip-life lead under faster and slower wear (10 chips x 1,000 jobs)", "",
          "| wear | " + " | ".join(ROUTERS) + " |", "|---|" + "---|" * len(ROUTERS)]
    for t, label in TRACKS:
        S = {r: np.load(os.path.join(ROOT, "results", "benchmark", t, r + ".npz"))["success"].mean(1) for r in ROUTERS}
        cells = [f"{100 * S['hv-reshaping'].mean():.1f} %"]
        for r in ROUTERS[1:]:
            pt, lo, hi = ss.bootstrap_chips([(S["hv-reshaping"], S[r])])
            w = int((S["hv-reshaping"] > S[r]).sum())
            cells.append(f"{100 * S[r].mean():.1f} % (ours {100 * pt:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}], {w}/10 chips)")
        md.append(f"| {label} | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
