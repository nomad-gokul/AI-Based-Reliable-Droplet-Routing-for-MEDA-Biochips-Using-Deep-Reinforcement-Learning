"""
Experiment 88: M-hard under Elfar et al.'s frontier move model with a 3-bit health sensor (track M-hard-elfar, same tasks), 3 dice per task, routable tasks only (headline settings of M-hard:
2 droplets at 8 %, 3 droplets at 6 and 8 % walls), paired against joint planning over tasks.

    python experiments/exp88_m_hard_elfar.py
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

OUT = os.path.join(ROOT, "results", "m_hard")
ROUTERS = ["seq-health-astar", "seq-hv-reshaping", "joint-fixed-shape", "joint-hv-reshaping"]
SETS = [(0, 3), (1, 2), (1, 3)]        # (droplet index, level index): k2 8 %, k3 6 %, k3 8 %
DICE = 3
TRACK = "M-hard-elfar"


def job(arg):
    a, li, r = arg
    tr = TRACKS[TRACK]
    k = tr.droplets[a]
    R = get_router(r)
    out = np.zeros((tr.n, DICE))
    for i in range(tr.n):
        chip, S, G, (_, b_nd), seed, _ = make_multi(tr, k, li, i)
        Ts = [plan(chip, S[j], G[j], "time", True) for j in range(k)]
        D = math.ceil(2.0 * max(sum(d for _, d, _ in t) if t else 1 for t in Ts))
        R.reset(TRACK, i)
        for d in range(DICE):
            ok, t, _, _ = run_multi(R, chip, S, G, b_nd, np.random.default_rng(seed + 1 + d * 10_000_000))
            out[i, d] = ok and t <= D
    return out


def main():
    with Pool(4) as pool:
        res = pool.map(job, [(a, li, r) for r in ROUTERS for a, li in SETS])
    n = len(SETS)
    R = {r: res[x * n:(x + 1) * n] for x, r in enumerate(ROUTERS)}
    np.save(os.path.join(OUT, "elfar_dice.npy"), np.stack([np.stack(R[r]) for r in ROUTERS]))
    ref = R["joint-hv-reshaping"]
    md = ["", "## Frontier model, 3-bit sensor, 3 dice (Experiment 88; all tasks)", "", "| router | on time | vs joint planning (pts, 95 % CI) |", "|---|---|---|"]
    for r in ROUTERS:
        h = np.mean([x.mean() for x in R[r]])
        d = scoring.bootstrap_diff([(x.mean(1), y.mean(1)) for x, y in zip(R[r], ref)], n_boot=5000)
        md.append(f"| {r} | {100 * h:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    with open(os.path.join(OUT, "SUMMARY.md"), "a") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
