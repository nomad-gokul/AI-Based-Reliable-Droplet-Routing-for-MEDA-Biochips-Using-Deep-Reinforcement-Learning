"""
Experiment 179: a two-parameter self-calibration. hv-calibrated2 estimates a sensor offset d and a move-model exponent
k (grid 0.5-2.0) together, per chip, and plans with p(d) ** k; against ours and the one-offset hv-calibrated-chip
(window 500, the same window) on a correct sensor and model (L-elfar), a wrong move model (L-elfar-m07, -m15) and a
wrong sensor (L-elfar-bm25, -x05). Per-job success over 10 chips x 1,000 jobs. On the wrong-model tracks, also ours told
the true model (hv-known-k07 / -k15: plans with p ** 0.7 / p ** 1.5), the most any model estimate could give the planner.

    python -m medabench.score --router hv-calibrated2 --track T
    python -m medabench.score --router hv-known-k07 --track L-elfar-m07   (and hv-known-k15 on L-elfar-m15)
    python experiments/exp179_calibration_two.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")
T = [("L-elfar", "correct sensor and model"), ("L-elfar-m07", "true success p ** 0.7"),
     ("L-elfar-m15", "true success p ** 1.5"), ("L-elfar-bm25", "sensor 0.25 low"), ("L-elfar-x05", "sensor gain 0.5")]


def ci(a, b):
    d = ss.bootstrap_chips([(a, b)])
    return f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}], {(a > b).sum()}/10"


def main():
    md = ["# Experiment 179: two-parameter self-calibration (offset and move-model exponent; 10 chips x 1,000 jobs)", "",
          "| setting | ours | one offset (window 500) | offset + exponent | two minus one | two minus ours |",
          "|---|---|---|---|---|---|"]
    for t, lab in T:
        u, a, b = (np.load(os.path.join(RES, t, f"{r}.npz"))["success"].mean(1)
                   for r in ("hv-reshaping", "hv-calibrated-chip-w500-e8", "hv-calibrated2"))
        md.append(f"| {lab} | {100 * u.mean():.1f} % | {100 * a.mean():.1f} % | {100 * b.mean():.1f} % | "
                  f"{ci(b, a)} | {ci(b, u)} |")
    md += ["", "| setting | ours told the true model | minus ours |", "|---|---|---|"]
    for t, r in (("L-elfar-m07", "hv-known-k07"), ("L-elfar-m15", "hv-known-k15")):
        u, o = (np.load(os.path.join(RES, t, f"{x}.npz"))["success"].mean(1) for x in ("hv-reshaping", r))
        md.append(f"| {dict(T)[t]} | {100 * o.mean():.1f} % | {ci(o, u)} |")
    open(os.path.join(OUT, "SUMMARY_calibration_two.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
