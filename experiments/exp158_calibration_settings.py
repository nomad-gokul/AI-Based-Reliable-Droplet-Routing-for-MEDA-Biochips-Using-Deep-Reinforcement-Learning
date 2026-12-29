"""
Experiment 158: sensitivity of hv-calibrated-chip to its two settings: the window (how many of the most recent move
attempts the estimate uses; default 2,000) and how often it updates (every 8 attempts by default). L-elfar-bm25
(sensor 0.25 low) and L-elfar-drift (drifting to 0.4 low); per-job success over 10 chips x 1,000 jobs, each variant
minus the default (95 % CI over chips).

    python -m medabench.score --router hv-calibrated-chip-w<W>-e<E> --track L-elfar-<bm25|drift>
    python experiments/exp158_calibration_settings.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")
V = [("hv-calibrated-chip", "window 2,000, every 8 (default)"), ("hv-calibrated-chip-w500-e8", "window 500, every 8"),
     ("hv-calibrated-chip-w8000-e8", "window 8,000, every 8"), ("hv-calibrated-chip-w2000-e32", "window 2,000, every 32"),
     ("hv-calibrated-chip-w2000-e2", "window 2,000, every 2")]


def main():
    md = ["# Experiment 158: self-calibration settings (10 chips x 1,000 jobs)", "",
          "| track | settings | per-job success | minus the default (95 % CI) |", "|---|---|---|---|"]
    for t in ("L-elfar-bm25", "L-elfar-drift"):
        S = {r: np.load(os.path.join(RES, t, r + ".npz"))["success"].mean(1) for r, _ in V}
        for r, lab in V:
            cell = "" if r == "hv-calibrated-chip" else "{:+.1f} [{:+.1f}, {:+.1f}]".format(
                *[100 * x for x in ss.bootstrap_chips([(S[r], S["hv-calibrated-chip"])])])
            md.append(f"| {t} | {lab} | {100 * S[r].mean():.1f} % | {cell} |")
    open(os.path.join(OUT, "SUMMARY_calibration_settings.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
