"""
Experiment 174: is a 500-attempt calibration window a safe default? Exp 173 found it recovers faster from a sudden
sensor fault. Here hv-calibrated-chip-w500-e8 against the default (window 2,000) on every L-elfar sensor track where
both have run; per-job success over 10 chips x 1,000 jobs, paired over chips.

    python -m medabench.score --router hv-calibrated-chip-w500-e8 --track T
    python experiments/exp174_window_500.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")
T = [("L-elfar", "correct"), ("L-elfar-bp25", "0.25 high"), ("L-elfar-bm10", "0.1 low"), ("L-elfar-bm25", "0.25 low"),
     ("L-elfar-bm40", "0.4 low"), ("L-elfar-bm25-sd15", "N(-0.25, 0.15) per electrode"),
     ("L-elfar-sd20", "N(0, 0.2) per electrode"), ("L-elfar-drift", "drifting to 0.4 low"),
     ("L-elfar-step", "correct, then 0.25 low after job 150"), ("L-elfar-x07", "gain 0.7"), ("L-elfar-x05", "gain 0.5"),
     ("L-elfar-b1", "1-bit")]


def main():
    md = ["# Experiment 174: calibration window 500 against 2,000 (10 chips x 1,000 jobs)", "",
          "| sensor | track | ours | window 2,000 | window 500 | 500 minus 2,000 (95 % CI) | chips 500 ahead |",
          "|---|---|---|---|---|---|---|"]
    diffs = []
    for t, lab in T:
        f = [os.path.join(RES, t, f"{r}.npz") for r in ("hv-reshaping", "hv-calibrated-chip", "hv-calibrated-chip-w500-e8")]
        if not all(os.path.exists(x) for x in f):
            continue
        u, a, b = (np.load(x)["success"].mean(1) for x in f)
        d = ss.bootstrap_chips([(b, a)])
        diffs.append(d[0])
        md.append(f"| {lab} | {t} | {100 * u.mean():.1f} % | {100 * a.mean():.1f} % | {100 * b.mean():.1f} % | "
                  f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | {(b > a).sum()}/10 |")
    md += ["", f"Range of the difference over {len(diffs)} sensors: {100 * min(diffs):+.1f} to {100 * max(diffs):+.1f} points."]
    open(os.path.join(OUT, "SUMMARY_window_500.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
