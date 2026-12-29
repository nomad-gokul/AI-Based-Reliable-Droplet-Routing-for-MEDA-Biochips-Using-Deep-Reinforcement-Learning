"""
Experiment 156: self-calibration when the sensor has the wrong gain (L-elfar-x07, -x05: every reading is multiplied
by 0.7 or 0.5 before rounding). The router learns one additive offset, so a gain error is outside its model; the
question is how much of the loss it still recovers. Per-job success over 10 chips x 1,000 jobs: ours, ours
with the bin midpoint, hv-calibrated-chip and health-aware A*.

    python -m medabench.score --router hv-calibrated-chip --track L-elfar-x0<7|5>
    python experiments/exp156_calibration_gain.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")
R = ["hv-reshaping", "hv-reshaping-mid", "hv-calibrated-chip", "health-astar"]


def main():
    md = ["# Experiment 156: self-calibration with a wrong sensor gain (L-elfar, 10 chips x 1,000 jobs)", "",
          "| sensor gain | ours | ours, midpoint | self-calibrating | health-aware A* | calibrated minus ours | calibrated minus midpoint |",
          "|---|---|---|---|---|---|---|"]
    for t, lab in (("L-elfar", "1.0"), ("L-elfar-x07", "0.7"), ("L-elfar-x05", "0.5")):
        S = {r: np.load(os.path.join(RES, t, r + ".npz"))["success"].mean(1) for r in R}
        cells = []
        for o in ("hv-reshaping", "hv-reshaping-mid"):
            d = ss.bootstrap_chips([(S["hv-calibrated-chip"], S[o])])
            cells.append(f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
        md.append(f"| {lab} | " + " | ".join(f"{100 * S[r].mean():.1f} %" for r in R) + " | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_calibration_gain.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
