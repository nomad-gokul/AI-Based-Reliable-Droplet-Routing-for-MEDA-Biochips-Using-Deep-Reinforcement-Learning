"""
Experiment 225: how close does self-calibration get to a router told the sensor's true error? On the chip-life tracks
with the sensor 0.25 low (L-elfar-bm25, L-elfar-30x60-bm25, L-elfar-real-bm25): ours, ours + self-calibration
(window 500) and ours planning on the reading + 0.25 (hv-known-offset-p25, an upper bound), with ours on the same
track and a correct sensor. Per-job success over 10 chips x 1,000 jobs, per-chip bootstrap.

    python -m medabench.score --router hv-known-offset-p25 --track L-elfar[-30x60|-real]-bm25
    python experiments/exp225_known_offset.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")


def life(t, r):
    return np.load(os.path.join(RES, t, f"{r}.npz"))["success"].mean(1)


def main():
    md = ["# Experiment 225: self-calibration against a router told the true sensor offset (sensor 0.25 low)", "",
          "| track | ours | ours + self-calibration | told the offset | correct sensor | calibrated minus told (95 % CI) |",
          "|---|---|---|---|---|---|"]
    for base in ("L-elfar", "L-elfar-30x60", "L-elfar-real"):
        t = f"{base}-bm25"
        u, c, k, ok = life(t, "hv-reshaping"), life(t, "hv-calibrated-chip-w500-e8"), life(t, "hv-known-offset-p25"), \
            life(base, "hv-reshaping")
        d = ss.bootstrap_chips([(c, k)])
        md.append(f"| {t} | {100 * u.mean():.1f} % | {100 * c.mean():.1f} % | {100 * k.mean():.1f} % | {100 * ok.mean():.1f} % | "
                  f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_known_offset.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
