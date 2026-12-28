"""
Experiment 113: the deadline-aware plan choice on the midpoint reading. joint-on-time-fast-mid on M-hard-elfar
(3-bit) and M-hard-elfar-b1 (1-bit), one die (the same dice as Exps 107 and 112), against the stored fast routers.

    python experiments/exp113_on_time_midpoint.py
"""
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medabench.tracks import TRACKS                               # noqa: E402
from medaroute import scoring                                      # noqa: E402
import exp86_m_hard_dice as e86                                   # noqa: E402
import exp87_m_hard_routable as e87                               # noqa: E402

RUNS = [("M-hard-elfar", "elfar_fast.npy", ["joint-hv-nodes-5", "joint-on-time-fast"]),
        ("M-hard-elfar-b1", "elfar_b1.npy", ["seq-health-astar", "seq-hv-reshaping", "joint-hv-nodes-5",
                                             "joint-on-time-fast"])]


def job(arg):
    track, a, li = arg
    import exp88_m_hard_elfar as e88
    e88.TRACK, e88.DICE = track, 1
    return e88.job((a, li, "joint-on-time-fast-mid"))


def main():
    tr = TRACKS["M-hard"]
    masks = [e87.routable(tr, tr.droplets[a], li) for a, li in e86.SETS]
    with Pool(4) as pool:
        res = pool.map(job, [(t, a, li) for t, _, _ in RUNS for a, li in e86.SETS])
    md = ["# Experiment 113: deadline-aware plan choice on the midpoint reading (one die, routable headline tasks)", "",
          "| track | joint-on-time-fast-mid | vs joint planning (limit 5) | vs joint-on-time-fast |", "|---|---|---|---|"]
    n = len(e86.SETS)
    for x, (track, npy, routers) in enumerate(RUNS):
        new = res[x * n:(x + 1) * n]
        P = np.load(os.path.join(e86.OUT, npy))
        base = [P[routers.index("joint-hv-nodes-5"), s][m].mean(1) for s, m in enumerate(masks)]
        fast = [P[routers.index("joint-on-time-fast"), s][m].mean(1) for s, m in enumerate(masks)]
        mid = [new[s][m].mean(1) for s, m in enumerate(masks)]
        d1 = scoring.bootstrap_diff(list(zip(mid, base)), n_boot=5000)
        d2 = scoring.bootstrap_diff(list(zip(mid, fast)), n_boot=5000)
        md.append(f"| {track} | {100 * np.mean([v.mean() for v in mid]):.1f} % | {100 * d1[0]:+.1f} [{100 * d1[1]:+.1f}, "
                  f"{100 * d1[2]:+.1f}] | {100 * d2[0]:+.1f} [{100 * d2[1]:+.1f}, {100 * d2[2]:+.1f}] |")
    open(os.path.join(e86.OUT, "SUMMARY_on_time_mid.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
