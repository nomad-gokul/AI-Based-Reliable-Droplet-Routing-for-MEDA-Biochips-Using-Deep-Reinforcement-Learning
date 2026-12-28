"""
Experiment 117: M-hard-r2's headline (3 droplets, 10 and 12 % walls) with 3 dice per task, fast routers, paired task
bootstrap against joint planning with a 5-node limit.

    python experiments/exp117_m_hard_r2_dice.py
"""
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402

OUT = os.path.join(ROOT, "results", "m_hard")
SETS = [(1, 0), (1, 1)]
ROUTERS = ["seq-hv-reshaping", "joint-hv-nodes-5", "joint-on-time-fast"]


def job(arg):
    a, li, r = arg
    import exp88_m_hard_elfar as e88
    e88.TRACK, e88.DICE = "M-hard-r2", 3
    return e88.job((a, li, r))


def main():
    with Pool(4) as pool:
        res = pool.map(job, [(a, li, r) for r in ROUTERS for a, li in SETS])
    n = len(SETS)
    R = {r: res[x * n:(x + 1) * n] for x, r in enumerate(ROUTERS)}
    np.save(os.path.join(OUT, "m_hard_r2_dice.npy"), np.array([np.stack(R[r]) for r in ROUTERS]))
    ref = R["joint-hv-nodes-5"]
    md = ["# Experiment 117: M-hard-r2 headline (3 droplets, 10 and 12 % walls), 3 dice per task", "",
          "| router | on time | vs joint planning (limit 5) |", "|---|---|---|"]
    for r in ROUTERS:
        d = scoring.bootstrap_diff([(x.mean(1), y.mean(1)) for x, y in zip(R[r], ref)], n_boot=5000)
        md.append(f"| {r} | {100 * np.mean([x.mean() for x in R[r]]):.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, "
                  f"{100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_M-hard-r2_dice.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
