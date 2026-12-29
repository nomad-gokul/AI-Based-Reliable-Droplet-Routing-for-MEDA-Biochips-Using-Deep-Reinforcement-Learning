"""
Experiment 164: when in a chip's life does self-calibration pay? Per-job success of hv-calibrated-chip minus ours
by 100-job block on L-elfar (correct sensor), L-elfar-bm25 and L-elfar-bm40 (sensor 0.25 and 0.4 low), 10 chips.

    python experiments/exp164_calibration_by_age.py   (after the runs of Exps 148-149)
"""
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")


def main():
    md = ["# Experiment 164: self-calibration gain by chip age (points, calibrated minus ours, 10 chips)", "",
          "| track | jobs 1-100 | 101-200 | 201-300 | 301-400 | 401-500 | 501-600 | ours, jobs 1-100 / 201-300 |",
          "|---|---|---|---|---|---|---|---|"]
    for t in ("L-elfar", "L-elfar-bm25", "L-elfar-bm40"):
        a = np.load(os.path.join(RES, t, "hv-calibrated-chip.npz"))["success"]
        b = np.load(os.path.join(RES, t, "hv-reshaping.npz"))["success"]
        md.append(f"| {t} | " + " | ".join(f"{100 * (a[:, i:i + 100].mean() - b[:, i:i + 100].mean()):+.1f}" for i in range(0, 600, 100))
                  + f" | {100 * b[:, :100].mean():.1f} / {100 * b[:, 200:300].mean():.1f} % |")
    open(os.path.join(OUT, "SUMMARY_calibration_age.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
