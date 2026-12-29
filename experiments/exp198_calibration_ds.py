"""
Experiment 198: self-calibration under Shiro et al.'s diagonal rule. L-elfar-ds with a correct sensor and
L-elfar-ds-bm25 (sensor 0.25 low); ours and ours + self-calibration (window 500; its planning copies follow the chip's
move rules), per-job success over 10 chips x 1,000 jobs, per-chip bootstrap.

    python -m medabench.score --router R --track L-elfar-ds[-bm25]   (R = hv-reshaping, hv-calibrated-chip-w500-e8)
    python experiments/exp198_calibration_ds.py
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
    md = ["# Experiment 198: self-calibration under Shiro et al.'s diagonal rule (L-elfar-ds, 10 chips x 1,000 jobs)", "",
          "| sensor | ours | ours + self-calibration (window 500) | calibrated minus ours (95 % CI, chips ahead) |",
          "|---|---|---|---|"]
    for t, lab in (("L-elfar-ds", "correct"), ("L-elfar-ds-bm25", "0.25 low")):
        u, a = (np.load(os.path.join(RES, t, f"{r}.npz"))["success"].mean(1)
                for r in ("hv-reshaping", "hv-calibrated-chip-w500-e8"))
        d = ss.bootstrap_chips([(a, u)])
        md.append(f"| {lab} | {100 * u.mean():.1f} % | {100 * a.mean():.1f} % | "
                  f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}], {(a > u).sum()}/10 |")
    open(os.path.join(OUT, "SUMMARY_calibration_ds.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
