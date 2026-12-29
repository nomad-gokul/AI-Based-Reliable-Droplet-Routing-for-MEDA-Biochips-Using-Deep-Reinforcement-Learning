"""
Experiment 172: self-calibration under other wear rates and depths. L-elfar's wear variants (Exps 103-104: Elfar's c
x 0.5 and x 2, tau 0.3-0.5 and 0.7-0.9) with the sensor reading 0.25 low (-bm25); per-job success over 10 chips x
1,000 jobs, ours and hv-calibrated-chip, with ours on the unbiased variant for reference.

    python -m medabench.score --router R --track L-elfar-<w05|w2|t35|t79>-bm25   (R = hv-calibrated-chip, hv-reshaping)
    python experiments/exp172_calibration_wear.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")
V = [("L-elfar-w05", "wear twice as fast"), ("L-elfar", "Elfar's rates"), ("L-elfar-w2", "wear half as fast"),
     ("L-elfar-t35", "tau 0.3-0.5 (deeper)"), ("L-elfar-t79", "tau 0.7-0.9 (shallower)")]


def main():
    md = ["# Experiment 172: self-calibration under other wear (sensor 0.25 low, 10 chips x 1,000 jobs)", "",
          "| wear | ours, correct sensor | ours, 0.25 low | self-calibrating, 0.25 low | calibrated minus ours (95 % CI) | chips ahead |",
          "|---|---|---|---|---|---|"]
    for t, lab in V:
        u = np.load(os.path.join(RES, t, "hv-reshaping.npz"))["success"].mean(1)
        a = np.load(os.path.join(RES, t + "-bm25", "hv-calibrated-chip.npz"))["success"].mean(1)
        b = np.load(os.path.join(RES, t + "-bm25", "hv-reshaping.npz"))["success"].mean(1)
        d = ss.bootstrap_chips([(a, b)])
        md.append(f"| {lab} | {100 * u.mean():.1f} % | {100 * b.mean():.1f} % | {100 * a.mean():.1f} % | "
                  f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | {(a > b).sum()}/10 |")
    open(os.path.join(OUT, "SUMMARY_calibration_wear.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
