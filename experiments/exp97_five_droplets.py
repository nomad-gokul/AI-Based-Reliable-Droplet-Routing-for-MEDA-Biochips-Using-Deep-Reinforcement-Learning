"""
Experiment 97: five droplets (the most the 30 x 30 chip places; 30, 40, 50 % blocked, 100 tasks each, one die), as
M-k4 (Exp 63) with k = 5; on time at 2 x the least time, and the planning time of joint routers (`_cbs`, ms).

    python experiments/exp97_five_droplets.py
"""
import math
import os
import sys
import time
from dataclasses import replace
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench import get_router                                  # noqa: E402
from medabench.api import ChipView                                # noqa: E402
from medabench.multi import run_multi                             # noqa: E402
from medabench.tracks import TRACKS, make_multi                   # noqa: E402
from medaroute import scoring                                      # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402

OUT = os.path.join(ROOT, "results", "five_droplets")
TR = replace(TRACKS["M-k4"], name="M-k5", droplets=(5,), description="M-k4 with five droplets (Experiment 97).")
ROUTERS = ["seq-health-astar", "seq-hv-reshaping", "joint-hv-nodes-5", "joint-hv-reshaping", "joint-on-time"]


def job(arg):
    li, r = arg
    ok, ms = np.zeros(TR.n), np.full(TR.n, np.nan)
    for i in range(TR.n):
        chip, S, G, (_, b_nd), seed, _ = make_multi(TR, 5, li, i)
        D = math.ceil(2.0 * max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(5)))
        R = get_router(r)
        R.reset(TR.name, i)
        if hasattr(R, "_cbs"):
            t0 = time.perf_counter()
            R._cache = ((tuple(S), tuple(G)), R._cbs(ChipView(chip), S, G))
            ms[i] = 1000 * (time.perf_counter() - t0)
        good, t, _, _ = run_multi(R, chip, S, G, b_nd, np.random.default_rng(seed + 1))
        ok[i] = good and t <= D
    return ok, ms


def main():
    os.makedirs(OUT, exist_ok=True)
    with Pool(4) as pool:
        res = pool.map(job, [(li, r) for r in ROUTERS for li in range(len(TR.levels))])
    n = len(TR.levels)
    R = {r: res[x * n:(x + 1) * n] for x, r in enumerate(ROUTERS)}
    np.save(os.path.join(OUT, "on_time.npy"), np.array([[o for o, _ in R[r]] for r in ROUTERS]))
    ref = [o for o, _ in R["joint-hv-reshaping"]]
    md = ["# Experiment 97: five droplets (30-50 % blocked, one die)", "",
          "| router | on time | vs joint planning | planning ms, median | 90th percentile |", "|---|---|---|---|---|"]
    for r in ROUTERS:
        ok = [o for o, _ in R[r]]
        ms = np.concatenate([t for _, t in R[r]])
        d = scoring.bootstrap_diff(list(zip(ok, ref)), n_boot=5000)
        tm = (f"{np.nanmedian(ms):.0f} | {np.nanpercentile(ms, 90):.0f}" if not np.isnan(ms).all() else "- | -")
        md.append(f"| {r} | {100 * np.mean([x.mean() for x in ok]):.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, "
                  f"{100 * d[2]:+.1f}] | {tm} |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
