"""
Experiment 69: planning time of the routers added on 27 Dec (deadline-dp on V-soft; joint-on-time on M, M-k4).

Median and 90th percentile of the planning time per task (ms, one core): for single-droplet routers the time of
`route` minus the time spent in the executor is not separable, so we time the plan itself: hv-reshaping.plan, the
DP tables and backward pass of deadline-dp; for joint routers the `begin` call (CBS / candidate plans).

    python experiments/exp69_planning_time_new.py
"""
import math
import os
import sys
import time

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench import get_router                                  # noqa: E402
from medabench.api import ChipView                                # noqa: E402
from medabench.tracks import TRACKS, make_single, make_multi      # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402

OUT = os.path.join(ROOT, "results", "planning_time_new")


def dp_plan(R, view, s, g, D):
    idx, states, nxt, dur, p = R._tables(view)
    N, gi = len(states), idx[g]
    V = np.zeros((D + 1, N)); V[:, gi] = 1.0
    cols = np.arange(N)
    for tau in range(1, D + 1):
        ok = dur <= tau
        left = np.where(ok, tau - dur, 0)
        q = np.where(ok, p * V[left, nxt] + (1 - p) * V[left, cols], -1.0)
        V[tau] = np.maximum(q.max(0), 0.0); V[tau, gi] = 1.0


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 69: planning time per task (ms, one core)", "", "| router | track | median | 90th percentile |", "|---|---|---|---|"]
    tr = TRACKS["V-soft"]
    hv, dp = get_router("hv-reshaping"), get_router("deadline-dp")
    T1, T2 = [], []
    for li in (2, 3, 4):
        for i in range(30):
            chip, s, g, (b_dl, _), _, _ = make_single(tr, li, i)
            v = ChipView(chip)
            t = time.perf_counter(); hv.plan(v, s, g, b_dl); T1.append(time.perf_counter() - t)
            ref = plan(chip, s, g, "time", True)
            D = math.ceil(1.5 * sum(d for _, d, _ in ref))
            t = time.perf_counter(); dp_plan(dp, v, s, g, D); T2.append(time.perf_counter() - t)
    for n, T in (("ours (hv-reshaping)", T1), ("deadline-dp", T2)):
        md.append(f"| {n} | V-soft 30-50 % | {1000 * np.median(T):.1f} | {1000 * np.percentile(T, 90):.1f} |")
    for track, ks in (("multi-droplet", ((0, 3), (0, 4), (1, 3), (1, 4))), ("M-k4", ((0, 0), (0, 1)))):
        tr = TRACKS[track]
        for r in ("joint-hv-reshaping", "joint-on-time"):
            R = get_router(r)
            T = []
            for a, li in ks:
                k = tr.droplets[a]
                for i in range(15):
                    chip, S, G, (_, b_nd), _, _ = make_multi(tr, k, li, i)
                    R.reset(track, i)
                    t = time.perf_counter(); R.begin(ChipView(chip), list(S), list(G), b_nd); T.append(time.perf_counter() - t)
            md.append(f"| {r} | {track} | {1000 * np.median(T):.0f} | {1000 * np.percentile(T, 90):.0f} |")
        print("\n".join(md[-2:]), flush=True)
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
