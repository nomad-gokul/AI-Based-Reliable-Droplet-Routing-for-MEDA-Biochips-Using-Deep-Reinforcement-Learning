"""
Experiment 85: does the deadline-aware plan choice help at other deadlines? (track M, exact values, no dice)

For every task of M's headline settings: the candidate joint plans of joint-on-time (CBS and prioritised plans in
every droplet order), and for deadlines of 1.5, 2 (v1.0) and 3 x the least time, the exact on-time value of the CBS
plan (joint planning's choice) and of the best candidate (the plan choice for that deadline).

    python experiments/exp85_plan_choice_slack.py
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
from medabench.multi import _plan_on_time, _m                     # noqa: E402
from medabench.tracks import TRACKS, make_multi                   # noqa: E402
from medaroute import scoring                                      # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402
import exp60_multi_headroom as e60                                # noqa: E402

OUT = os.path.join(ROOT, "results", "plan_choice_slack")
SLACKS = (1.5, 2.0, 3.0)


def job(arg):
    a, li = arg
    tr = TRACKS[e60.TRACK]
    k = tr.droplets[a]
    R = get_router("joint-on-time")
    out = np.zeros((len(SLACKS), 2, tr.n))
    for i in range(tr.n):
        chip, S, G, _, _, _ = make_multi(tr, k, li, i)
        T = max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(k))
        cbs = _m.cbs(chip, S, G, R.cost, R.reshapes)[0]
        cands = R._candidates(chip, S, G)
        for x, sl in enumerate(SLACKS):
            D = math.ceil(sl * T)
            out[x, 0, i] = _plan_on_time(chip, S, cbs, D) if cbs is not None else 0.0
            out[x, 1, i] = max(_plan_on_time(chip, S, c, D) for c in cands) if cands else 0.0
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    tr = TRACKS[e60.TRACK]
    data = scoring.load(os.path.join(e60.OUT, "M_long.csv"))
    tiers = scoring.tiers_from_results(data, 2.0)
    sets = [(a, li) for a, k in enumerate(tr.droplets) for li, b in enumerate(tr.levels)
            if tiers[f"k{k}_b{b:.2f}"] in scoring.HEADLINE_TIERS]
    with Pool(4) as pool:
        res = pool.map(job, sets)
    P = np.stack(res)                                    # settings x slacks x (cbs, best) x tasks
    np.save(os.path.join(OUT, "exact.npy"), P)
    md = ["# Experiment 85: plan choice at other deadlines (M headline settings, exact values)", "",
          "| deadline | CBS plan | best candidate | gain (pts) |", "|---|---|---|---|"]
    for x, sl in enumerate(SLACKS):
        c, b = P[:, x, 0].mean(), P[:, x, 1].mean()
        md.append(f"| {sl:g} x | {100 * c:.1f} % | {100 * b:.1f} % | {100 * (b - c):+.1f} |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
