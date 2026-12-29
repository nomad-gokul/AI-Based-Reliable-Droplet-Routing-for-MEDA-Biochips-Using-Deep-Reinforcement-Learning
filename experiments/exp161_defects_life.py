"""
Experiment 161: sensor-missed defects over a chip's life, and a defect belief kept across the chip's jobs.
L-elfar-h03: L-elfar with 3 % of the electrodes (sites spared) dead but reading as their wear alone would make them.
Per-job success over 10 chips x 1,000 jobs: ours, hv-defect-posterior-chip (per-electrode Bayesian belief kept
across the chip's jobs) and health-aware A*; also hv-defect-posterior-chip on the defect-free L-elfar.

    python -m medabench.score --router R --track L-elfar-h03   (R = hv-defect-posterior-chip, hv-reshaping, health-astar)
    python -m medabench.score --router hv-defect-posterior-chip --track L-elfar
    python experiments/exp161_defects_life.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")
R = ("hv-reshaping", "hv-defect-posterior-chip", "health-astar")


def main():
    md = ["# Experiment 161: sensor-missed defects over a chip's life (10 chips x 1,000 jobs)", "",
          "| track | ours | defect belief (per chip) | health-aware A* | belief minus ours | chips ahead |", "|---|---|---|---|---|---|"]
    for t in ("L-elfar", "L-elfar-h03"):
        S = {r: np.load(os.path.join(RES, t, r + ".npz"))["success"].mean(1) for r in R}
        d = ss.bootstrap_chips([(S["hv-defect-posterior-chip"], S["hv-reshaping"])])
        md.append(f"| {t} | " + " | ".join(f"{100 * S[r].mean():.1f} %" for r in R) +
                  f" | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | {(S['hv-defect-posterior-chip'] > S['hv-reshaping']).sum()}/10 |")
    open(os.path.join(OUT, "SUMMARY_defects_life.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
