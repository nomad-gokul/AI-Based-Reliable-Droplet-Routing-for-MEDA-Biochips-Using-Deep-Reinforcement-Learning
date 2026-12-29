"""
Experiment 149: the per-chip offset estimate (hv-calibrated-chip) under other sensor offsets over a chip's life.
L-elfar with the health sensor reading -0.4, -0.25 (Exp 148), -0.1, 0 (L-elfar) and +0.25; 10 chips x 1,000 jobs.
Per-job success of ours, hv-calibrated-chip and health-aware A*; calibrated minus ours, 95 % CI over chips.

    python -m medabench.score --router R --track L-elfar-<bm40|bm10|bp25>   (R = hv-calibrated-chip, hv-reshaping, health-astar)
    python experiments/exp149_calibration_bias_sizes.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")
TR = [("L-elfar-bm40", -0.4), ("L-elfar-bm25", -0.25), ("L-elfar-bm10", -0.1), ("L-elfar", 0.0), ("L-elfar-bp25", 0.25)]


def main():
    md = ["# Experiment 149: per-chip self-calibration against the sensor offset (L-elfar, 10 chips x 1,000 jobs)", "",
          "| sensor offset | ours | self-calibrating (per chip) | health-aware A* | calibrated minus ours | chips ahead |",
          "|---|---|---|---|---|---|"]
    for t, b in TR:
        S = {r: np.load(os.path.join(RES, t, r + ".npz"))["success"].mean(1)
             for r in ("hv-reshaping", "hv-calibrated-chip", "health-astar")}
        d = ss.bootstrap_chips([(S["hv-calibrated-chip"], S["hv-reshaping"])])
        md.append(f"| {b:+.2f} | {100 * S['hv-reshaping'].mean():.1f} % | {100 * S['hv-calibrated-chip'].mean():.1f} % | "
                  f"{100 * S['health-astar'].mean():.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | "
                  f"{(S['hv-calibrated-chip'] > S['hv-reshaping']).sum()}/10 |")
    open(os.path.join(OUT, "SUMMARY_calibration_sizes.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
