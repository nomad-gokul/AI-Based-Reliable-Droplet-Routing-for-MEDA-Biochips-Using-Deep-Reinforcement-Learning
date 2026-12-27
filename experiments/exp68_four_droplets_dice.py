"""
Experiment 68: four droplets with 5 dice per task (M-k4, 300 tasks): joint planning against joint planning with the
deadline-aware plan choice, paired over tasks (per-task mean of 5 dice).

    python experiments/exp68_four_droplets_dice.py
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench import get_router                                  # noqa: E402
from medabench.multi import run_multi                             # noqa: E402
from medabench.tracks import TRACKS, make_multi                   # noqa: E402
from medaroute import scoring                                      # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402

OUT = os.path.join(ROOT, "results", "four_droplets")
DICE = 5
ROUTERS = ("joint-hv-reshaping", "joint-on-time")


def job(arg):
    li, r = arg
    tr = TRACKS["M-k4"]
    k = tr.droplets[0]
    R = get_router(r)
    out = np.zeros((tr.n, DICE))
    for i in range(tr.n):
        chip, S, G, (_, b_nd), seed, _ = make_multi(tr, k, li, i)
        D = math.ceil(2.0 * max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(k)))
        R.reset("M-k4", i)
        for d in range(DICE):
            ok, t, _, _ = run_multi(R, chip, S, G, b_nd, np.random.default_rng(seed + 1 + d * 10_000_000))
            out[i, d] = ok and t <= D
    return out


def main():
    tr = TRACKS["M-k4"]
    jobs = [(li, r) for r in ROUTERS for li in range(len(tr.levels))]
    with Pool(4) as pool:
        res = pool.map(job, jobs)
    n = len(tr.levels)
    A, B = res[:n], res[n:]
    np.save(os.path.join(OUT, "dice.npy"), np.stack(res))
    md = ["", "## 5 dice per task (Experiment 68)", "", "| setting | joint planning | plan chosen for the deadline |", "|---|---|---|"]
    for li, b in enumerate(tr.levels):
        md.append(f"| {b:.0%} | {100 * A[li].mean():.1f} % | {100 * B[li].mean():.1f} % |")
    d = scoring.bootstrap_diff([(b_.mean(1), a_.mean(1)) for a_, b_ in zip(A, B)], n_boot=5000)
    md.append(f"| mean | {100 * np.mean([a.mean() for a in A]):.1f} % | {100 * np.mean([b.mean() for b in B]):.1f} % |")
    md.append("")
    md.append(f"Difference: {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] pts.")
    with open(os.path.join(OUT, "SUMMARY.md"), "a") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
