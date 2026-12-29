"""
Experiment 157: is self-calibration a general add-on? health-astar-calibrated-chip (health-aware A* with the same
per-chip sensor-offset estimate as hv-calibrated-chip) on L-elfar with a correct sensor, reading 0.25 low, gain 0.5
and a 1-bit sensor; per-job success over 10 chips x 1,000 jobs, calibrated minus plain, 95 % CI over chips.

    python -m medabench.score --router health-astar-calibrated-chip --track L-elfar[-bm25|-x05|-b1]
    python experiments/exp157_calibration_astar.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")


def main():
    md = ["# Experiment 157: self-calibration added to health-aware A* (L-elfar, 10 chips x 1,000 jobs)", "",
          "| sensor | health-aware A* | + calibration | difference | ours | + calibration | difference |",
          "|---|---|---|---|---|---|---|"]
    for t, lab in (("L-elfar", "correct"), ("L-elfar-bm25", "0.25 low"), ("L-elfar-x05", "gain 0.5"), ("L-elfar-b1", "1 bit")):
        S = {r: np.load(os.path.join(RES, t, r + ".npz"))["success"].mean(1)
             for r in ("health-astar", "health-astar-calibrated-chip", "hv-reshaping", "hv-calibrated-chip")}
        cells = []
        for a, b in (("health-astar", "health-astar-calibrated-chip"), ("hv-reshaping", "hv-calibrated-chip")):
            d = ss.bootstrap_chips([(S[b], S[a])])
            cells.append(f"{100 * S[a].mean():.1f} % | {100 * S[b].mean():.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
        md.append(f"| {lab} | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_calibration_astar.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
