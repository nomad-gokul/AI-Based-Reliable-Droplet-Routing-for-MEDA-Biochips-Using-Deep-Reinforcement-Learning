"""
Experiment 99: five droplets with 3 dice per task, fast routers only (as Exp 97: 30-50 % blocked, 100 tasks per
level), paired task bootstrap against joint planning with a 5-node CBS limit.

    python experiments/exp99_five_droplets_dice.py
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
from medabench.tracks import make_multi                           # noqa: E402
from medaroute import scoring                                      # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402
import exp97_five_droplets as e97                                 # noqa: E402

ROUTERS = ["seq-health-astar", "seq-hv-reshaping", "joint-hv-nodes-5", "joint-on-time-fast"]
DICE = 3


def job(arg):
    li, r = arg
    TR = e97.TR
    out = np.zeros((TR.n, DICE))
    for i in range(TR.n):
        chip, S, G, (_, b_nd), seed, _ = make_multi(TR, 5, li, i)
        D = math.ceil(2.0 * max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(5)))
        R = get_router(r)
        R.reset(TR.name, i)
        for d in range(DICE):
            ok, t, _, _ = run_multi(R, chip, S, G, b_nd, np.random.default_rng(seed + 1 + d * 10_000_000))
            out[i, d] = ok and t <= D
    return out


def main():
    TR = e97.TR
    with Pool(4) as pool:
        res = pool.map(job, [(li, r) for r in ROUTERS for li in range(len(TR.levels))])
    n = len(TR.levels)
    R = {r: res[x * n:(x + 1) * n] for x, r in enumerate(ROUTERS)}
    np.save(os.path.join(e97.OUT, "dice.npy"), np.array([np.stack(R[r]) for r in ROUTERS]))
    ref = R["joint-hv-nodes-5"]
    md = ["", "## 3 dice per task, fast routers (Experiment 99)", "", "| router | on time | vs joint planning (limit 5) |",
          "|---|---|---|"]
    for r in ROUTERS:
        d = scoring.bootstrap_diff([(x.mean(1), y.mean(1)) for x, y in zip(R[r], ref)], n_boot=5000)
        md.append(f"| {r} | {100 * np.mean([x.mean() for x in R[r]]):.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, "
                  f"{100 * d[2]:+.1f}] |")
    with open(os.path.join(e97.OUT, "SUMMARY.md"), "a") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
