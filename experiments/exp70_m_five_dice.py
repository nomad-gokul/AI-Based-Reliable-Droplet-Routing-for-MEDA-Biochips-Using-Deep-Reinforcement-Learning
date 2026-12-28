"""
Experiment 70: the multi-droplet board (M) with 5 dice per task, every router.

Headline settings of M (2 and 3 droplets, 40-60 % blocked, deadline 2 x), 5 dice per task (same seeds as Exps 60
and 61, whose joint planning and joint-on-time results are reused), paired against joint planning over tasks.

    python experiments/exp70_m_five_dice.py
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medabench import get_router                                  # noqa: E402
from medabench.multi import run_multi                             # noqa: E402
from medabench.tracks import TRACKS, make_multi                   # noqa: E402
from medaroute import scoring                                      # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402
import exp34_published_routers as e34                             # noqa: E402
import exp60_multi_headroom as e60                                # noqa: E402

OUT = os.path.join(ROOT, "results", "m_five_dice")
NEW = ["seq-health-astar", "seq-shiro2022", "seq-hv-reshaping", "liang2021", "liang2021-health"]


def job(arg):
    a, li, r = arg
    tr = TRACKS[e60.TRACK]
    k = tr.droplets[a]
    R = get_router(r)
    out = np.zeros((tr.n, e60.DICE))
    for i in range(tr.n):
        chip, S, G, (_, b_nd), seed, _ = make_multi(tr, k, li, i)
        D = math.ceil(2.0 * max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(k)))
        R.reset(e60.TRACK, i)
        for d in range(e60.DICE):
            ok, t, _, _ = run_multi(R, chip, S, G, b_nd, np.random.default_rng(seed + 1 + d * 10_000_000))
            out[i, d] = ok and t <= D
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    tr = TRACKS[e60.TRACK]
    data = scoring.load(os.path.join(e60.OUT, "M_long.csv"))
    tiers = scoring.tiers_from_results(data, 2.0)
    sets = [(a, li) for a, k in enumerate(tr.droplets) for li, b in enumerate(tr.levels)
            if tiers[f"k{k}_b{b:.2f}"] in scoring.HEADLINE_TIERS]
    with Pool(4) as pool:
        res = pool.map(job, [(a, li, r) for r in NEW for a, li in sets])
    R = {r: res[x * len(sets):(x + 1) * len(sets)] for x, r in enumerate(NEW)}
    base = np.load(os.path.join(e60.OUT, "exact.npy"))
    jot = np.load(os.path.join(ROOT, "results", "joint_on_time", "joint_on_time.npy"))
    R["joint-hv-reshaping"] = [base[s, 3] for s in range(len(sets))]     # per-task mean of 5 dice
    R["joint-on-time"] = [jot[s, 0] for s in range(len(sets))]
    mean = lambda x: x.mean(1) if x.ndim == 2 else x
    e34.NAMES["joint-on-time"] = "Joint planning, plan chosen for the deadline"
    ref = R["joint-hv-reshaping"]
    rows = []
    for r, v in R.items():
        h = np.mean([mean(x).mean() for x in v])
        d = scoring.bootstrap_diff([(mean(x), mean(y)) for x, y in zip(v, ref)], n_boot=5000)
        rows.append((h, f"| {e34.NAMES[r]} | {100 * h:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |"))
    md = ["# Experiment 70: M with 5 dice per task (headline settings)", "", "| router | on time | vs joint planning (pts, 95 % CI) |",
          "|---|---|---|"] + [x for _, x in sorted(rows, key=lambda t: -t[0])]
    np.save(os.path.join(OUT, "new_routers.npy"), np.stack([np.stack(R[r]) for r in NEW]))
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
