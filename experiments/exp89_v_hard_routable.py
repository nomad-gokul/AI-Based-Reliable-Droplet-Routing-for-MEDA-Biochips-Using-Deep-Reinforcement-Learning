"""
Experiment 89: the single-droplet walled track V-hard scored on routable tasks only (goal reachable with reshaping,
Exp 44), from the stored per-task results in results/benchmark/V-hard/.

    python experiments/exp89_v_hard_routable.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench.tracks import TRACKS, make_single                  # noqa: E402
from medaroute import scoring                                      # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402

OUT = os.path.join(ROOT, "results", "reachable")
ROUTERS = ["hv-reshaping", "deadline-dp", "health-astar", "astar", "shiro2022", "keszocze2017", "elfar2023-time",
           "elfar2023"]


def main():
    tr = TRACKS["V-hard"]
    mask = np.array([[plan(*make_single(tr, li, i)[:3], "unit", True) is not None for i in range(tr.n)]
                     for li in range(len(tr.levels))])
    R = {r: np.load(os.path.join(ROOT, "results", "benchmark", "V-hard", r + ".npz"))["on_time"].astype(float)
         for r in ROUTERS}
    best_all = np.max([R[r].mean(1) for r in ROUTERS], 0)
    best_rt = np.max([[R[r][li][mask[li]].mean() for li in range(len(tr.levels))] for r in ROUTERS], 0)
    tier = lambda x: "easy" if x >= 0.85 else "medium" if x >= 0.40 else "hard" if x >= 0.10 else "out"
    head_all = [li for li in range(len(tr.levels)) if tier(best_all[li]) in scoring.HEADLINE_TIERS]
    head_rt = [li for li in range(len(tr.levels)) if tier(best_rt[li]) in scoring.HEADLINE_TIERS]
    md = ["# Experiment 89: V-hard on routable tasks only", "",
          f"Headline levels, all tasks: {[tr.levels[l] for l in head_all]}; routable tasks: "
          f"{[tr.levels[l] for l in head_rt]}", "",
          "| router | headline (all tasks) | headline (routable) | vs health-aware A*, all | vs health-aware A*, routable |",
          "|---|---|---|---|---|"]
    ref = R["health-astar"]
    for r in ROUTERS:
        a = np.mean([R[r][l].mean() for l in head_all])
        b = np.mean([R[r][l][mask[l]].mean() for l in head_rt])
        da = scoring.bootstrap_diff([(R[r][l], ref[l]) for l in head_all], n_boot=5000)
        db = scoring.bootstrap_diff([(R[r][l][mask[l]], ref[l][mask[l]]) for l in head_rt], n_boot=5000)
        md.append(f"| {r} | {100 * a:.1f} % | {100 * b:.1f} % | {100 * da[0]:+.1f} [{100 * da[1]:+.1f}, {100 * da[2]:+.1f}] "
                  f"| {100 * db[0]:+.1f} [{100 * db[1]:+.1f}, {100 * db[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_v_hard_routable.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
