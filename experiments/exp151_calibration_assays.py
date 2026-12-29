"""
Experiment 151: self-calibration on the published bioassays. A-pcr, A-invitro and A-protein with 20 chips
(Exp 66's -c20 tracks) with the health sensor reading 0.25 low (-bm25), and unbiased. Chip life (runs before the
first late run) of ours, hv-calibrated-chip (offset estimate kept across the chip's runs) and health-aware A*;
calibrated minus ours, 95 % CI over chips.

    python -m medabench.score --router R --track A-<assay>-c20[-bm25]   (R = hv-calibrated-chip, hv-reshaping, health-astar)
    python experiments/exp151_calibration_assays.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")
R = ("hv-reshaping", "hv-calibrated-chip", "health-astar")


def life(ok):
    return np.array([int(np.argmin(r)) if (~r).any() else len(r) for r in ok.astype(bool)], float)


def main():
    rng = np.random.default_rng(0)
    md = ["# Experiment 151: self-calibration on the bioassays (20 chips, chip life in runs)", "",
          "| assay | sensor | ours | self-calibrating | health-aware A* | calibrated minus ours | chips ahead / level |",
          "|---|---|---|---|---|---|---|"]
    for a in ("A-pcr", "A-invitro", "A-protein"):
        for sfx, lab in (("-c20", "unbiased"), ("-c20-bm25", "reads 0.25 low")):
            L = {r: life(np.load(os.path.join(RES, a + sfx, r + ".npz"))["success"]) for r in R}
            d = L["hv-calibrated-chip"] - L["hv-reshaping"]
            bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)]
            md.append(f"| {a} | {lab} | " + " | ".join(f"{L[r].mean():.1f}" for r in R) +
                      f" | {d.mean():+.1f} [{np.percentile(bs, 2.5):+.1f}, {np.percentile(bs, 97.5):+.1f}] | "
                      f"{(d > 0).sum()} / {(d == 0).sum()} |")
    open(os.path.join(OUT, "SUMMARY_calibration_assays.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
