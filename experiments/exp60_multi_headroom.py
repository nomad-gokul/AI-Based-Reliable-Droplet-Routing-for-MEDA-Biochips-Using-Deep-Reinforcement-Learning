"""
Experiment 60: where is the headroom on the multi-droplet track?

For every task of the headline settings of track M (2 and 3 droplets, 40-60 % blocked; deadline 2 x the
least time of the slowest droplet) we compute exactly, without dice:
  * the independence bound: the product over droplets of each droplet's deadline-aware optimum alone on the
    chip (Experiment 56's DP). Other droplets only remove options (spacing, no merging), and each droplet's
    moves have their own dice, so no router can expect more;
  * ours alone: the product of the on-time probabilities of each droplet's own expected-time route, as if
    the others were not there;
and compare with the measured joint on-time rate of joint planning (ours, dice). The gaps split the headroom
into routing (bound - ours alone) and interaction between droplets (ours alone - joint).

    python experiments/exp60_multi_headroom.py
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
from medabench.api import ChipView                                # noqa: E402
from medabench.tracks import TRACKS, make_multi                   # noqa: E402
from medaroute import scoring                                      # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402
import exp34_published_routers as e34                             # noqa: E402
from exp56_deadline_optimum import on_time_prob                   # noqa: E402
from exp57_sensing_gap import tables, dp                          # noqa: E402

OUT = os.path.join(ROOT, "results", "multi_headroom")
TRACK = "multi-droplet"


def job(arg):
    a, li = arg
    tr = TRACKS[TRACK]
    k = tr.droplets[a]
    hv = get_router("hv-reshaping")
    out = np.zeros((2, tr.n))
    for i in range(tr.n):
        chip, S, G, _, _, _ = make_multi(tr, k, li, i)
        T = max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(k))
        D = math.ceil(2.0 * T)
        view = ChipView(chip)
        idx, states, nxt, dur, ps, pt = tables(chip)
        bound, solo = 1.0, 1.0
        for j in range(k):
            V, _ = dp(nxt, dur, pt, D, idx[G[j]])
            bound *= V[D, idx[S[j]]]
            path = hv.plan(view, S[j], G[j], D)
            solo *= on_time_prob(chip, S[j], path, D) if path else 0.0
        out[:, i] = bound, solo
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    tr = TRACKS[TRACK]
    rows = e34.multi_long(TRACK, routers=["joint-hv-reshaping"])
    p = os.path.join(OUT, "M_long.csv")
    e34.write_long(p, rows)
    data = scoring.load(p)
    tiers = scoring.tiers_from_results(data, 2.0)
    name = e34.NAMES["joint-hv-reshaping"]
    jobs = [(a, li) for a, k in enumerate(tr.droplets) for li, b in enumerate(tr.levels)
            if tiers[f"k{k}_b{b:.2f}"] in scoring.HEADLINE_TIERS]
    with Pool(4) as pool:
        res = pool.map(job, jobs)
    md = ["# Experiment 60: headroom on the multi-droplet track (exact bounds, measured joint planning)", "",
          "| setting | independence bound | ours, each droplet alone | joint planning (measured) | routing gap | interaction gap |",
          "|---|---|---|---|---|---|"]
    tot = []
    for (a, li), r in zip(jobs, res):
        k, b = tr.droplets[a], tr.levels[li]
        meas = scoring.on_time(data[f"k{k}_b{b:.2f}"][name], 2.0).mean()
        bd, so = r[0].mean(), r[1].mean()
        tot.append((bd, so, meas))
        md.append(f"| {k} droplets, {b:.0%} | {100 * bd:.1f} % | {100 * so:.1f} % | {100 * meas:.1f} % | "
                  f"{100 * (bd - so):.1f} | {100 * (so - meas):.1f} |")
    bd, so, me = np.mean(tot, axis=0)
    md.append(f"| headline | {100 * bd:.1f} % | {100 * so:.1f} % | {100 * me:.1f} % | {100 * (bd - so):.1f} | {100 * (so - me):.1f} |")
    np.save(os.path.join(OUT, "exact.npy"), np.stack(res))
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
