"""
Experiment 87: how many M-hard tasks can be routed at all, and the 5-dice results of Experiment 86 on the routable
tasks only (every droplet's goal reachable from its start with reshaping, walls only, others ignored).

    python experiments/exp87_m_hard_routable.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medabench.tracks import TRACKS, make_multi                   # noqa: E402
from medaroute import scoring                                      # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402
import exp86_m_hard_dice as e86                                   # noqa: E402


def routable(tr, k, li):
    out = np.zeros(tr.n, bool)
    for i in range(tr.n):
        chip, S, G, _, _, _ = make_multi(tr, k, li, i)
        out[i] = all(plan(chip, S[j], G[j], "time", True) for j in range(k))
    return out


def main():
    tr = TRACKS["M-hard"]
    md = ["# Experiment 87: routable M-hard tasks", "", "| droplets | walls | routable |", "|---|---|---|"]
    for k in tr.droplets:
        for li, b in enumerate(tr.levels):
            md.append(f"| {k} | {100 * b:.0f} % | {100 * routable(tr, k, li).mean():.0f} % |")
    P = np.load(os.path.join(e86.OUT, "dice.npy"))          # routers x settings x tasks x dice
    masks = [routable(tr, tr.droplets[a], li) for a, li in e86.SETS]
    ref = e86.ROUTERS.index("joint-hv-reshaping")
    md += ["", "Headline settings (Exp 86), 5 dice, routable tasks only:", "",
           "| router | on time (all tasks) | on time (routable) | vs joint planning, routable |", "|---|---|---|---|"]
    for x, r in enumerate(e86.ROUTERS):
        a = np.mean([P[x, s].mean() for s in range(len(masks))])
        h = np.mean([P[x, s][m].mean() for s, m in enumerate(masks)])
        d = scoring.bootstrap_diff([(P[x, s][m].mean(1), P[ref, s][m].mean(1)) for s, m in enumerate(masks)], n_boot=5000)
        md.append(f"| {r} | {100 * a:.1f} % | {100 * h:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    with open(os.path.join(e86.OUT, "SUMMARY_routable.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
