"""
Experiment 152: self-calibration with a drifting sensor. L-elfar-drift: L-elfar with the health reading 0.0004 lower
after every job (0 at the start, 0.4 low by job 1,000). Per-job success by 250-job block and over the life, ours,
hv-calibrated-chip (estimate from the last 2,000 move attempts) and health-aware A*; unbiased L-elfar for reference.

    python -m medabench.score --router R --track L-elfar-drift   (R = hv-calibrated-chip, hv-reshaping, health-astar)
    python experiments/exp152_drifting_sensor.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")
R = ("hv-reshaping", "hv-calibrated-chip", "health-astar")


def main():
    md = ["# Experiment 152: a drifting sensor (L-elfar-drift, 10 chips x 1,000 jobs)", "",
          "| track | router | jobs 1-250 | 251-500 | 501-750 | 751-1000 | whole life |", "|---|---|---|---|---|---|---|"]
    for t in ("L-elfar", "L-elfar-drift"):
        S = {r: np.load(os.path.join(RES, t, r + ".npz"))["success"] for r in R}
        for r in R:
            md.append(f"| {t} | {r} | " + " | ".join(f"{100 * S[r][:, a:a + 250].mean():.1f} %" for a in (0, 250, 500, 750))
                      + f" | {100 * S[r].mean():.1f} % |")
        d = ss.bootstrap_chips([(S["hv-calibrated-chip"].mean(1), S["hv-reshaping"].mean(1))])
        md.append(f"| {t} | calibrated minus ours | | | | | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}], "
                  f"{(S['hv-calibrated-chip'].mean(1) > S['hv-reshaping'].mean(1)).sum()}/10 chips |")
    open(os.path.join(OUT, "SUMMARY_drift.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
