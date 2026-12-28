"""
Experiment 105: how often must the chip's health be read? L-elfar (3-bit sensor), with the router's health map
refreshed only every N jobs (N = 1 is the benchmark; N = 1000 reads the chip once, when new); execution always
uses the true, current health. Mean per-job success over 10 chips x 1,000 jobs.

    python experiments/exp105_stale_health.py
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench import get_router                                  # noqa: E402
from medabench.api import run_task                                # noqa: E402
from medabench.tracks import TRACKS, make_lifetime, SLACK         # noqa: E402
from medaroute import seq_scoring as ss                           # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402

OUT = os.path.join(ROOT, "results", "stale_health")
ROUTERS = ["hv-reshaping", "health-astar"]
EVERY = (1, 10, 100, 1000)


def chip_run(arg):
    r, n_every, c = arg
    track = TRACKS["L-elfar"]
    W, ports, order, base, exec_rng, _ = make_lifetime(track, c)
    R = get_router(r)
    R.reset(track.name, c)
    chip = W.chip
    stale = chip.obs.copy()
    succ = []
    for k, (i, j) in enumerate(order):
        s, g = (*ports[i], base), (*ports[j], base)
        ref = plan(chip, s, g, "time", True)
        T = sum(d for _, d, _ in ref) if ref else 1
        res = run_task(R, chip, s, g, math.ceil(SLACK * T), exec_rng, wear=W.wear)
        succ.append(res.success)
        W.refresh()                                    # true health tables are current
        if (k + 1) % n_every == 0:
            stale = chip.obs.copy()                    # a read: the router sees the new health
        else:
            chip.obs = stale.copy()                    # no read: the router keeps the old map
            chip._cs["obs"] = (np.pad(chip.obs, ((1, 0), (1, 0))).cumsum(0).cumsum(1),)
    return np.array(succ, float)


def main():
    os.makedirs(OUT, exist_ok=True)
    chips = TRACKS["L-elfar"].chips
    jobs = [(r, n, c) for r in ROUTERS for n in EVERY for c in chips]
    with Pool(4) as pool:
        res = pool.map(chip_run, jobs, chunksize=1)
    S = {}
    for (r, n, c), v in zip(jobs, res):
        S.setdefault((r, n), []).append(v.mean())
    S = {k: np.array(v) for k, v in S.items()}
    md = ["# Experiment 105: router health map refreshed every N jobs (L-elfar, 10 chips x 1,000 jobs)", "",
          "| read every | ours | health-aware A* | ours vs health-aware A* (95 % CI over chips) |", "|---|---|---|---|"]
    for n in EVERY:
        a, b = S[("hv-reshaping", n)], S[("health-astar", n)]
        pt, lo, hi = ss.bootstrap_chips([(a, b)])
        md.append(f"| {n} job{'s' if n > 1 else ''} | {100 * a.mean():.1f} % | {100 * b.mean():.1f} % | "
                  f"{100 * pt:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
