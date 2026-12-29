"""
Experiment 185: self-calibration on the fabricated chip's 30 x 60 shape. L-elfar-30x60 with a correct sensor and
L-elfar-30x60-bm25 (sensor 0.25 low); ours, ours + self-calibration (window 500) and health-aware A*, per-job
success over 10 chips x 1,000 jobs.

    python -m medabench.score --router R --track L-elfar-30x60[-bm25]   (R = hv-reshaping, hv-calibrated-chip-w500-e8, health-astar)
    python experiments/exp185_calibration_30x60.py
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
    md = ["# Experiment 185: self-calibration on a 30 x 60 chip (L-elfar-30x60, 10 chips x 1,000 jobs)", "",
          "| sensor | ours | ours + self-calibration (window 500) | health-aware A* | calibrated minus ours (95 % CI, chips ahead) |",
          "|---|---|---|---|---|"]
    for t, lab in (("L-elfar-30x60", "correct"), ("L-elfar-30x60-bm25", "0.25 low")):
        u, a, h = (np.load(os.path.join(RES, t, f"{r}.npz"))["success"].mean(1)
                   for r in ("hv-reshaping", "hv-calibrated-chip-w500-e8", "health-astar"))
        d = ss.bootstrap_chips([(a, u)])
        md.append(f"| {lab} | {100 * u.mean():.1f} % | {100 * a.mean():.1f} % | {100 * h.mean():.1f} % | "
                  f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}], {(a > u).sum()}/10 |")
    open(os.path.join(OUT, "SUMMARY_calibration_30x60.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
