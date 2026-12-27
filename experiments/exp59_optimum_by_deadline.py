"""
Experiment 59: does the gap to the optimum grow with a tighter deadline? (which deadline keeps V discriminative)

Experiment 56's exact computation (deadline-aware DP value against each planner's fixed route, no dice) at
deadlines of 1.25, 1.5 (v1.0) and 2 x the least time, on all levels of V-soft and V-hard; the headline is the
mean over the levels whose optimum lies between 10 % and 85 % at that deadline (medium + hard by the optimum).

    python experiments/exp59_optimum_by_deadline.py
"""
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medabench.tracks import TRACKS                               # noqa: E402
import exp34_published_routers as e34                             # noqa: E402
import exp56_deadline_optimum as e56                              # noqa: E402

OUT = os.path.join(ROOT, "results", "optimum_by_deadline")
SLACKS = (1.25, 1.5, 2.0)


def main():
    os.makedirs(OUT, exist_ok=True)
    names = [e34.NAMES[r] for r in e56.PLANNERS] + ["optimum"]
    md = ["# Experiment 59: gap to the optimum by deadline (exact, no dice)", "",
          "| track | deadline | optimum | ours | gap | next best (gap) | headline levels |", "|---|---|---|---|---|---|---|"]
    for track in ("V-soft", "V-hard"):
        tr = TRACKS[track]
        for sl in SLACKS:
            with Pool(4) as pool:
                P = np.stack(pool.map(e56.job, [(track, li, sl) for li in range(len(tr.levels))]))
            np.save(os.path.join(OUT, f"{track}_s{sl:g}.npy"), P)
            opt = P[:, -1].mean(1)
            L = [li for li in range(len(tr.levels)) if 0.10 <= opt[li] <= 0.85]
            head = P[L].mean(axis=(0, 2))
            ours = head[e56.PLANNERS.index("hv-reshaping")]
            others = [(head[a], names[a]) for a in range(len(e56.PLANNERS)) if e56.PLANNERS[a] != "hv-reshaping"]
            nb = max(others)
            md.append(f"| {track} | {sl:g} x | {100 * head[-1]:.1f} % | {100 * ours:.1f} % | {100 * (head[-1] - ours):.1f} | "
                      f"{nb[1]} ({100 * (head[-1] - nb[0]):.1f}) | " + ", ".join(f"{tr.levels[li]:.0%}" for li in L) + " |")
            print(md[-1], flush=True)
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
