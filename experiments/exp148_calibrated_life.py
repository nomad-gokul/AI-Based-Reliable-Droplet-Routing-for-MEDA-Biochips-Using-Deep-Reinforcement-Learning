"""
Experiment 148: the sensor-offset estimate carried across a chip's life. L-elfar-bm25 (L-elfar's chips, sites and
jobs; the health sensor reads 0.25 low before rounding), 10 chips x 1,000 jobs. Per-job success and successful
jobs per chip for ours, hv-calibrated (estimate per task) and hv-calibrated-chip (estimate kept across the chip's
jobs, last 2,000 move attempts), with health-aware A*; paired over chips. The unbiased L-elfar results are shown
for reference.

    python -m medabench.score --router R --track L-elfar-bm25   (R = hv-calibrated-chip, hv-reshaping, hv-calibrated, health-astar)
    python -m medabench.score --router hv-calibrated-chip --track L-elfar
    python experiments/exp148_calibrated_life.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "stale_health")
ROUTERS = ["hv-reshaping", "hv-calibrated", "hv-calibrated-chip", "health-astar"]


def main():
    md = ["# Experiment 148: self-calibration over a chip's life (L-elfar-bm25, 10 chips x 1,000 jobs)", "",
          "| router | per-job success | successful jobs per chip | minus ours (95 % CI over chips, chips ahead) |",
          "|---|---|---|---|"]
    S = {r: np.load(os.path.join(RES, "L-elfar-bm25", r + ".npz"))["success"] for r in ROUTERS}
    base = S["hv-reshaping"].mean(1)
    for r in ROUTERS:
        m = S[r].mean(1)
        d = "" if r == "hv-reshaping" else "{:+.1f} [{:+.1f}, {:+.1f}]".format(*[100 * x for x in ss.bootstrap_chips([(m, base)])]) + f", {(m > base).sum()}/10"
        md.append(f"| {r} | {100 * m.mean():.1f} % | {S[r].sum(1).mean():.0f} | {d} |")
    U = {r: np.load(os.path.join(RES, "L-elfar", r + ".npz"))["success"].mean(1)
         for r in ("hv-reshaping", "hv-calibrated-chip", "health-astar")}
    d = ss.bootstrap_chips([(U["hv-calibrated-chip"], U["hv-reshaping"])])
    md += ["", "Unbiased sensor (L-elfar): ours {:.1f} %, hv-calibrated-chip {:.1f} % ({:+.1f} [{:+.1f}, {:+.1f}], {}/10 chips "
           "ahead), health-aware A* {:.1f} %.".format(100 * U["hv-reshaping"].mean(), 100 * U["hv-calibrated-chip"].mean(),
                                                     *[100 * x for x in d], (U["hv-calibrated-chip"] > U["hv-reshaping"]).sum(),
                                                     100 * U["health-astar"].mean())]
    open(os.path.join(OUT, "SUMMARY_calibrated_life.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
