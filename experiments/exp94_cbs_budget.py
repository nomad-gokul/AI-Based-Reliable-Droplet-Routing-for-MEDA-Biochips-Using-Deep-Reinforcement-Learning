"""
Experiment 94: joint planning under a planning-time budget. The CBS node limit (120 in joint-hv-reshaping) set to
5 and 20; on-time rate (2 x deadline, one die) on the routable headline tasks of M-hard and the planning time of
`begin` (ms, one core per worker).

    python experiments/exp94_cbs_budget.py
"""
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medabench import get_router                                  # noqa: E402
from medabench.multi import run_multi                             # noqa: E402
from medabench.tracks import TRACKS, make_multi                   # noqa: E402
from medaroute import scoring                                      # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402
import exp86_m_hard_dice as e86                                   # noqa: E402
import exp87_m_hard_routable as e87                               # noqa: E402

ROUTERS = ["joint-hv-nodes-5", "joint-hv-nodes-20", "joint-hv-reshaping"]


def job(arg):
    a, li, r = arg
    tr = TRACKS["M-hard"]
    k = tr.droplets[a]
    m = e87.routable(tr, k, li)
    ok, ms = np.full(tr.n, np.nan), np.full(tr.n, np.nan)
    for i in np.flatnonzero(m):
        chip, S, G, (_, b_nd), seed, _ = make_multi(tr, k, li, int(i))
        Ts = [plan(chip, S[j], G[j], "time", True) for j in range(k)]
        D = math.ceil(2.0 * max(sum(d for _, d, _ in t) for t in Ts))
        R = get_router(r)
        R.reset("M-hard", int(i))
        from medabench.api import ChipView
        t0 = time.perf_counter()
        R._cache = ((tuple(S), tuple(G)), R._cbs(ChipView(chip), S, G))
        ms[i] = 1000 * (time.perf_counter() - t0)
        good, t, _, _ = run_multi(R, chip, S, G, b_nd, np.random.default_rng(seed + 1))
        ok[i] = good and t <= D
    return ok, ms


def main():
    with Pool(4) as pool:
        res = pool.map(job, [(a, li, r) for r in ROUTERS for a, li in e86.SETS])
    n = len(e86.SETS)
    R = {r: res[x * n:(x + 1) * n] for x, r in enumerate(ROUTERS)}
    md = ["# Experiment 94: joint planning with a smaller CBS node limit (M-hard routable headline tasks, one die)", "",
          "| router | on time | vs node limit 120 | planning ms, median | 90th percentile |", "|---|---|---|---|---|"]
    for r in ROUTERS:
        ok = [o[~np.isnan(o)] for o, _ in R[r]]
        ref = [o[~np.isnan(o)] for o, _ in R["joint-hv-reshaping"]]
        ms = np.concatenate([t[~np.isnan(t)] for _, t in R[r]])
        d = scoring.bootstrap_diff(list(zip(ok, ref)), n_boot=5000)
        md.append(f"| {r} | {100 * np.mean([x.mean() for x in ok]):.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, "
                  f"{100 * d[2]:+.1f}] | {np.median(ms):.0f} | {np.percentile(ms, 90):.0f} |")
    open(os.path.join(e86.OUT, "SUMMARY_cbs_budget.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
