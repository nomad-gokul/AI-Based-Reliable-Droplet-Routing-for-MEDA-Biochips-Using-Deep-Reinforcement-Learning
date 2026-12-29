"""
Experiment 155: self-calibration with a noisy sensor (L-elfar-n05/-n10/-n20: every reading gets fresh N(0, sigma)
noise before clipping to [0, 1] and rounding, Exp 55). Clipping makes the noise one-sided near full health, so a
noisy sensor also reads healthy electrodes low on average. Per-job success over 10 chips x 1,000 jobs: ours, ours
with the bin midpoint, hv-calibrated-chip and health-aware A*.

    python -m medabench.score --router hv-calibrated-chip --track L-elfar-n<05|10|20>
    python experiments/exp155_calibration_noise.py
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
    md = ["# Experiment 155: self-calibration with a noisy sensor (L-elfar, 10 chips x 1,000 jobs)", "",
          "| noise | ours | ours, midpoint | self-calibrating | health-aware A* | calibrated minus ours | calibrated minus midpoint |",
          "|---|---|---|---|---|---|---|"]
    for t, lab in (("L-elfar", "0"), ("L-elfar-n05", "0.05"), ("L-elfar-n10", "0.10"), ("L-elfar-n20", "0.20")):
        S = {r: np.load(os.path.join(RES, t, r + ".npz"))["success"].mean(1) for r in R}
        cells = []
        for o in ("hv-reshaping", "hv-reshaping-mid"):
            d = ss.bootstrap_chips([(S["hv-calibrated-chip"], S[o])])
            cells.append(f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
        md.append(f"| {lab} | " + " | ".join(f"{100 * S[r].mean():.1f} %" for r in R) + " | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_calibration_noise.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
