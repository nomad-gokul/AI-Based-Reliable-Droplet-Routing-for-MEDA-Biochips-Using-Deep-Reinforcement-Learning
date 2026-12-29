"""
Experiment 134: chip life over 3,000 jobs (L-simple-3k, L-elfar-3k: the L tracks with 3,000 jobs per chip; the
first 1,000 are the base tracks' jobs). Per-job success over each 1,000-job block, ours against each router (95 % CI
over the 10 chips, chips ours ahead), the number of successful jobs in all 3,000 and the index of the last
success (how long the chip stays useful), and a check that the first block equals the base track's result.

    python -m medabench.score --router R --track T   (R = hv-reshaping, health-astar, shiro2022, astar)
    python experiments/exp134_life_3k.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import seq_scoring as ss                           # noqa: E402

ROUTERS = ["hv-reshaping", "health-astar", "shiro2022", "astar"]
OUT = os.path.join(ROOT, "results", "wear_rate")


def load(t, r):
    return np.load(os.path.join(ROOT, "results", "benchmark", t, r + ".npz"))["success"]


def main():
    md = ["# Experiment 134: chip life over 3,000 jobs (10 chips)", "",
          "| track | jobs | " + " | ".join(ROUTERS) + " |", "|---|---|" + "---|" * len(ROUTERS)]
    for base in ("L-simple", "L-elfar"):
        t = base + "-3k"
        X = {r: load(t, r) for r in ROUTERS}
        same = all(np.array_equal(X[r][:, :1000], load(base, r)) for r in ROUTERS)
        for lo in (0, 1000, 2000):
            S = {r: X[r][:, lo:lo + 1000].mean(1) for r in ROUTERS}
            cells = [f"{100 * S['hv-reshaping'].mean():.1f} %"]
            for r in ROUTERS[1:]:
                pt, a, b = ss.bootstrap_chips([(S["hv-reshaping"], S[r])])
                w = int((S["hv-reshaping"] > S[r]).sum())
                cells.append(f"{100 * S[r].mean():.1f} % ({100 * pt:+.1f} [{100 * a:+.1f}, {100 * b:+.1f}], {w}/10)")
            md.append(f"| {base} | {lo + 1}-{lo + 1000} | " + " | ".join(cells) + " |")
        md.append(f"| {base} | first block equals the base track | {same} | | | |")
        tot = {r: X[r].sum(1) for r in ROUTERS}
        last = {r: np.array([np.nonzero(row)[0].max() + 1 if row.any() else 0 for row in X[r]]) for r in ROUTERS}
        cells = [f"{tot['hv-reshaping'].mean():.0f} jobs, last at {last['hv-reshaping'].mean():.0f}"]
        for r in ROUTERS[1:]:
            ratio = tot["hv-reshaping"] / tot[r]
            cells.append(f"{tot[r].mean():.0f} jobs, last at {last[r].mean():.0f} (ours x {ratio.mean():.2f}, "
                         f"range {ratio.min():.2f}-{ratio.max():.2f})")
        md.append(f"| {base} | successful jobs in 3,000 (mean index of the last success) | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_3k.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
