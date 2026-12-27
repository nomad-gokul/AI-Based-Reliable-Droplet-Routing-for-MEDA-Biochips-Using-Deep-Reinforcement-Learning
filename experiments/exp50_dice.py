"""
Experiment 50: how much of the benchmark's uncertainty comes from the move-outcome dice?

Each frozen task has one dice seed. Here our router and health-aware A* are run on V-soft and V-hard with
5 dice seeds per task (seed + 1 is the benchmark's own; the others add multiples of 10^7). For the headline
lead we compare the 95 % paired bootstrap CI over tasks with 1 die and with the mean of 5 dice per task,
and split the variance of the per-task lead into a between-task and a within-task (dice) part.

    python experiments/exp50_dice.py
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medabench import get_router, run_task                       # noqa: E402
from medabench.tracks import TRACKS, make_single                 # noqa: E402
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "dice")
DICE = 5
ROUTERS = ("hv-reshaping", "health-astar")


def _level(job):
    track, li = job
    tr = TRACKS[track]
    out = np.zeros((len(ROUTERS), tr.n, DICE), bool)
    for i in range(tr.n):
        chip, s, g, (b_dl, _), seed, _ = make_single(tr, li, i)
        for a, r in enumerate(ROUTERS):
            R = get_router(r)
            for k in range(DICE):
                res = run_task(R, chip, s, g, b_dl, np.random.default_rng(seed + 1 + k * 10_000_000))
                out[a, i, k] = res.success
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 50: dice against tasks", "",
          "| track | lead, 1 die (pts, 95 % CI) | lead, mean of 5 dice | CI width 1 die / 5 dice | share of per-task variance from dice |",
          "|---|---|---|---|---|"]
    for track in ("V-soft", "V-hard"):
        ref = scoring.load(os.path.join(e34.OUT, f"{track}_long.csv"))
        tiers = scoring.tiers_from_results(ref, 1.5)
        L = [li for li, b in enumerate(TRACKS[track].levels) if tiers[f"b{b:.2f}"] in scoring.HEADLINE_TIERS]
        with Pool(4) as pool:
            res = pool.map(_level, [(track, li) for li in L])
        g1 = [(r[0, :, 0].astype(float), r[1, :, 0].astype(float)) for r in res]
        g5 = [(r[0].mean(1), r[1].mean(1)) for r in res]
        d1 = scoring.bootstrap_diff(g1, n_boot=5000)
        d5 = scoring.bootstrap_diff(g5, n_boot=5000)
        diff = np.concatenate([r[0].astype(float) - r[1].astype(float) for r in res])     # tasks x dice
        within = diff.var(axis=1, ddof=1).mean()
        between = diff.mean(axis=1).var(ddof=1) - within / DICE
        share = within / (within + max(between, 0))
        md.append(f"| {track} | {100 * d1[0]:+.1f} [{100 * d1[1]:+.1f}, {100 * d1[2]:+.1f}] | "
                  f"{100 * d5[0]:+.1f} [{100 * d5[1]:+.1f}, {100 * d5[2]:+.1f}] | "
                  f"{100 * (d1[2] - d1[1]):.1f} / {100 * (d5[2] - d5[1]):.1f} | {100 * share:.0f} % |")
        print(md[-1], flush=True)
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
