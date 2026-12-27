"""
Experiment 64: the single-droplet board with 5 dice per task.

Exp 50 found that most of the per-task variance of a lead on V-soft is the move-outcome dice. Here every router
on V-soft and V-hard is run with 5 dice per task (seed + 1 + d x 10^7; d = 0 is the frozen board's die) on the
headline settings (frozen Exp 34 tiers). Reported: headline on time with 5 dice, paired 95 % CI against
health-aware A* over tasks (per-task mean of 5 dice), and the 1-die board value for comparison.

    python experiments/exp64_five_dice_board.py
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
from medaroute.shapes import plan                                 # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "five_dice_board")
DICE = 5
ROUTERS = ["astar", "keszocze2017", "health-astar", "shiro2022", "elfar2023", "hv-reshaping", "deadline-dp"]
e34.NAMES["deadline-dp"] = "optimum (deadline-aware DP)"


def job(arg):
    track, li, r = arg
    tr = TRACKS[track]
    R = get_router(r)
    out = np.zeros((tr.n, DICE))
    for i in range(tr.n):
        chip, s, g, (b_dl, b_nd), seed, _ = make_single(tr, li, i)
        ref = plan(chip, s, g, "time", True)
        D = math.ceil(1.5 * (sum(d for _, d, _ in ref) if ref else 1))
        R.reset(track, li * 10_000 + i)
        for d in range(DICE):
            res = run_task(R, chip, s, g, b_nd, np.random.default_rng(seed + 1 + d * 10_000_000))
            out[i, d] = res.success and res.time <= D
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 64: single-droplet board with 5 dice per task", ""]
    for track in ("V-soft", "V-hard"):
        tr = TRACKS[track]
        ref = scoring.load(os.path.join(e34.OUT, f"{track}_long.csv"))
        tiers = scoring.tiers_from_results(ref, 1.5)
        L = [li for li, b in enumerate(tr.levels) if tiers[f"b{b:.2f}"] in scoring.HEADLINE_TIERS]
        jobs = [(track, li, r) for r in ROUTERS for li in L]
        with Pool(4) as pool:
            res = pool.map(job, jobs)
        R = {r: [res[a * len(L) + b] for b in range(len(L))] for a, r in enumerate(ROUTERS)}
        np.save(os.path.join(OUT, f"{track}.npy"), np.stack([np.stack(R[r]) for r in ROUTERS]))
        ha = R["health-astar"]
        md += [f"## {track}", "", "| router | 5 dice | vs health-aware A* (pts, 95 % CI) | board (die 0) |", "|---|---|---|---|"]
        rows = []
        for r in ROUTERS:
            h5 = np.mean([x.mean() for x in R[r]])
            h1 = np.mean([x[:, 0].mean() for x in R[r]])
            d = scoring.bootstrap_diff([(a.mean(1), b.mean(1)) for a, b in zip(R[r], ha)], n_boot=5000)
            rows.append((h5, f"| {e34.NAMES[r]} | {100 * h5:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | {100 * h1:.1f} % |"))
        md += [x for _, x in sorted(rows, key=lambda t: -t[0])] + [""]
        print("\n".join(md[-len(ROUTERS) - 4:]), flush=True)
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
