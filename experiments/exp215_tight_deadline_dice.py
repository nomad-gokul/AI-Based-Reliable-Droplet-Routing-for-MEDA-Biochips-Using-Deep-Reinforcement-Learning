"""
Experiment 215: is the narrow lead on V-hard-elfar at a tight deadline (1.25 T: +3.3 [-0.3, +7.3] over health-aware
A* on one headline setting, Exp 181) real or noise? Five dice per task (--die 0-4) for ours, health-aware A* and Shiro
2022; on time within ceil(s T) for s = 1.25 and 1.5; tiers at each slack from die 0's five-planner results (Exp 181's
rule). Lead on the headline settings with the per-task on-time rate averaged over the dice, paired task bootstrap,
and the same with die 0 only.

    python -m medabench.score --router R --track V-hard-elfar --die d   (R = hv-reshaping, health-astar, shiro2022; d = 3, 4)
    python experiments/exp215_tight_deadline_dice.py
"""
import math
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp34_published_routers as e34                             # noqa: E402
from medabench.tracks import TRACKS                               # noqa: E402

TRACK = "V-hard-elfar"
OUT = os.path.join(ROOT, "results", "deadline_sensitivity")
R = [("hv-reshaping", "ours"), ("health-astar", "health-aware A*"), ("shiro2022", "Shiro 2022")]
DICE = 5


def on_time(r, T, s, dice):
    out = []
    for d in range(dice):
        z = np.load(os.path.join(ROOT, "results", "benchmark", TRACK, r + (f".die{d}" if d else "") + ".npz"))
        out.append(z["delivered"] & (z["time"] <= np.ceil(s * T)))
    return np.stack(out, -1).astype(float)                        # levels x tasks x dice


def main():
    T = e34.least_times_single(TRACK)
    rows, _ = e34.single_long(TRACK, routers=["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"])
    p = os.path.join(OUT, f"{TRACK}_five_long.csv")
    e34.write_long(p, rows)
    data = scoring.load(p)
    levels = [f"b{b:.2f}" for b in TRACKS[TRACK].levels]
    md = [f"# Experiment 215: {TRACK} at a tight deadline with {DICE} dice per task", "",
          "| deadline | headline levels | dice | ours | health-aware A* | Shiro 2022 | ours minus health-aware A* | ours minus Shiro 2022 |",
          "|---|---|---|---|---|---|---|---|"]
    for s in (1.25, 1.5):
        tiers = scoring.tiers_from_results(data, s)
        L = [i for i, k in enumerate(levels) if tiers[k] in scoring.HEADLINE_TIERS]
        for dice in (1, DICE):
            X = {r: on_time(r, T, s, dice).mean(-1) for r, _ in R}
            head = {r: np.mean([X[r][li].mean() for li in L]) for r, _ in R}
            cells = []
            for o in ("health-astar", "shiro2022"):
                d = scoring.bootstrap_diff([(X["hv-reshaping"][li], X[o][li]) for li in L], n_boot=5000)
                cells.append(f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
            md.append(f"| {s:g} T | {', '.join(levels[i] for i in L)} | {dice} | " +
                      " | ".join(f"{100 * head[r]:.1f} %" for r, _ in R) + " | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_tight_dice.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
