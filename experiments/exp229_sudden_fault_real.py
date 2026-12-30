"""
Experiment 229: a sensor that fails suddenly on the realistic chip-life track. L-elfar-real-step: the health sensor is correct for the first 150 jobs of
each chip, then reads 0.25 low for the rest of its life. Per-job success over 10 chips x 1,000 jobs, ours, ours +
self-calibration (window 2,000 attempts, and 500), health-aware A*; success in 50-job windows around the fault.

    python -m medabench.score --router R --track L-elfar-real-step
        (R = hv-reshaping, hv-calibrated-chip, health-astar, hv-calibrated-chip-w500-e8)
    python experiments/exp229_sudden_fault_real.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")
R = [("hv-reshaping", "ours"), ("hv-calibrated-chip", "ours + self-calibration"),
     ("hv-calibrated-chip-w500-e8", "ours + self-calibration, window 500"), ("health-astar", "health-aware A*")]
WIN = [(0, 150), (150, 200), (200, 250), (250, 300), (300, 400), (400, 1000)]


def load(track, r):
    return np.load(os.path.join(RES, track, f"{r}.npz"))["success"]


def main():
    md = ["# Experiment 229: a sensor that fails at job 150 on the realistic track (L-elfar-real-step, 10 chips x 1,000 jobs)", "",
          "| router | whole life | " + " | ".join(f"jobs {a + 1}-{b}" for a, b in WIN) + " |",
          "|---|---|" + "---|" * len(WIN)]
    S = {r: load("L-elfar-real-step", r) for r, _ in R}
    for r, lab in R:
        s = S[r]
        md.append(f"| {lab} | {100 * s.mean():.1f} % | " + " | ".join(f"{100 * s[:, a:b].mean():.1f} %" for a, b in WIN)
                  + " |")
    u = load("L-elfar-real", "hv-reshaping")
    md.append(f"| ours, sensor always correct (L-elfar-real) | {100 * u.mean():.1f} % | "
              + " | ".join(f"{100 * u[:, a:b].mean():.1f} %" for a, b in WIN) + " |")
    md.append("")
    base = S["hv-reshaping"].mean(1)
    for r, lab in R[1:3]:
        d = ss.bootstrap_chips([(S[r].mean(1), base)])
        md.append(f"- {lab} minus ours, whole life: {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}], "
                  f"ahead on {(S[r].mean(1) > base).sum()}/10 chips")
    open(os.path.join(OUT, "SUMMARY_sudden_fault_real.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
