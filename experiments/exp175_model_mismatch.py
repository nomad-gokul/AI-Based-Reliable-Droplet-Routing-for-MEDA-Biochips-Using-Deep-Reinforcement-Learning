"""
Experiment 175: a wrong move model. On L-elfar-m07 / -m15 the true step success is p ** 0.7 (steps succeed more often
than Elfar's frontier model says) or p ** 1.5 (less often), with a correct sensor; every router still plans with p,
and the self-calibrating router's offset is the only thing that can absorb the error. Per-job success over 10 chips
x 1,000 jobs.

    python -m medabench.score --router R --track L-elfar-m07 / L-elfar-m15
        (R = hv-reshaping, hv-calibrated-chip, hv-calibrated-chip-w500-e8, health-astar)
    python experiments/exp175_model_mismatch.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")
T = [("L-elfar-m07", "p ** 0.7 (easier than modelled)"), ("L-elfar", "p (the model is right)"),
     ("L-elfar-m15", "p ** 1.5 (harder than modelled)")]


def ci(a, b):
    d = ss.bootstrap_chips([(a, b)])
    return f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}], {(a > b).sum()}/10"


def main():
    md = ["# Experiment 175: a wrong move model (correct sensor; 10 chips x 1,000 jobs)", "",
          "| true step success | ours | + calibration (2,000) | + calibration (500) | health-aware A* | "
          "ours minus health-aware A* | calibration (500) minus ours |",
          "|---|---|---|---|---|---|---|"]
    for t, lab in T:
        S = {r: np.load(os.path.join(RES, t, f"{r}.npz"))["success"].mean(1)
             for r in ("hv-reshaping", "hv-calibrated-chip", "hv-calibrated-chip-w500-e8", "health-astar")}
        md.append(f"| {lab} | {100 * S['hv-reshaping'].mean():.1f} % | {100 * S['hv-calibrated-chip'].mean():.1f} % | "
                  f"{100 * S['hv-calibrated-chip-w500-e8'].mean():.1f} % | {100 * S['health-astar'].mean():.1f} % | "
                  f"{ci(S['hv-reshaping'], S['health-astar'])} | {ci(S['hv-calibrated-chip-w500-e8'], S['hv-reshaping'])} |")
    open(os.path.join(OUT, "SUMMARY_model_mismatch.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
