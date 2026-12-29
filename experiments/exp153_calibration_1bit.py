"""
Experiment 153: with a 1-bit sensor, does self-calibration find the bin-midpoint correction by itself? L-elfar-b1
(L-elfar with a 1-bit health sensor), 10 chips x 1,000 jobs: ours (plans on the bin's lower edge), hv-reshaping-mid
(plans on the bin middle, Exp 49), hv-calibrated-chip (one chip-wide offset learned from move outcomes), and
health-aware A* with and without the midpoint; per-job success, 95 % CI over chips.

    python -m medabench.score --router hv-calibrated-chip --track L-elfar-b1
    python experiments/exp153_calibration_1bit.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark", "L-elfar-b1")
OUT = os.path.join(ROOT, "results", "stale_health")
R = ["hv-reshaping", "hv-reshaping-mid", "hv-calibrated-chip", "health-astar", "health-astar-mid"]


def main():
    S = {r: np.load(os.path.join(RES, r + ".npz"))["success"].mean(1) for r in R}
    md = ["# Experiment 153: self-calibration with a 1-bit sensor (L-elfar-b1, 10 chips x 1,000 jobs)", "",
          "| router | per-job success | self-calibrating minus this (95 % CI) | chips calibrated ahead |", "|---|---|---|---|"]
    for r in R:
        cell = ""
        if r != "hv-calibrated-chip":
            d = ss.bootstrap_chips([(S["hv-calibrated-chip"], S[r])])
            cell = f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | {(S['hv-calibrated-chip'] > S[r]).sum()}/10"
        md.append(f"| {r} | {100 * S[r].mean():.1f} % | {cell or ' |'} |")
    open(os.path.join(OUT, "SUMMARY_calibration_1bit.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
