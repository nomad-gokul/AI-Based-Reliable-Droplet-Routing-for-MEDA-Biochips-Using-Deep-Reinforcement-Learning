"""
Experiment 90: M-hard router ranking at other deadlines (1.5, 2, 3 and 4 x the least time), routable tasks of the
headline settings, from the stored per-task delivery times (one die, results/benchmark/M-hard/).

    python experiments/exp90_m_hard_deadline.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medabench.tracks import TRACKS, make_multi                   # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402
from medaroute import scoring                                      # noqa: E402
import exp86_m_hard_dice as e86                                   # noqa: E402
import exp87_m_hard_routable as e87                               # noqa: E402

ROUTERS = ["seq-health-astar", "seq-shiro2022", "seq-hv-reshaping", "joint-fixed-shape", "joint-time-only",
           "joint-health-only", "joint-hv-reshaping", "joint-on-time"]
SLACKS = (1.5, 2.0, 3.0, 4.0)


def main():
    tr = TRACKS["M-hard"]
    def least(a, li, i):
        chip, S, G, *_ = make_multi(tr, tr.droplets[a], li, i)
        ts = [plan(chip, S[j], G[j], "time", True) for j in range(len(S))]
        return max(sum(d for _, d, _ in t) if t else 1 for t in ts)

    T = {(a, li): np.array([least(a, li, i) for i in range(tr.n)]) for a, li in e86.SETS}
    masks = {(a, li): e87.routable(tr, tr.droplets[a], li) for a, li in e86.SETS}
    Z = {r: np.load(os.path.join(ROOT, "results", "benchmark", "M-hard", r + ".npz")) for r in ROUTERS}

    def ok(r, a, li, s):
        z, m = Z[r], masks[(a, li)]
        return ((z["delivered"][a, li] > 0) & (z["time"][a, li] <= np.ceil(s * T[(a, li)])))[m].astype(float)

    md = ["# Experiment 90: M-hard at other deadlines (routable headline tasks, one die)", "",
          "| router | " + " | ".join(f"{s:g} x" for s in SLACKS) + " |", "|---|" + "---|" * len(SLACKS)]
    for r in ROUTERS:
        cells = []
        for s in SLACKS:
            v = np.mean([ok(r, a, li, s).mean() for a, li in e86.SETS])
            d = scoring.bootstrap_diff([(ok(r, a, li, s), ok("joint-hv-reshaping", a, li, s)) for a, li in e86.SETS],
                                       n_boot=3000)
            cells.append(f"{100 * v:.1f} % ({100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}])")
        md.append(f"| {r} | " + " | ".join(cells) + " |")
    out = os.path.join(e86.OUT, "SUMMARY_deadline.md")
    open(out, "w").write("\n".join(md) + "\n\nIn brackets: points against joint-hv-reshaping, 95 % CI.\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
