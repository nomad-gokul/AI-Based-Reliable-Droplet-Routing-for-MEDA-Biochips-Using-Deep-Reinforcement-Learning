"""
Experiment 135: why every L-elfar chip stops working after about 700 jobs whatever the router. Ours and health-aware
A* replay the first four chips of L-elfar-3k (the same jobs, executor random numbers and wear as the scorer) for 1,000 jobs.
Every 100 jobs: success in the block, mean true health under the six site footprints (where every job starts and
ends) and over the rest of the electrodes the router has used, and the least possible time T of the block's jobs
on the worn chip relative to the fresh chip.

    python experiments/exp135_why_chips_die.py
"""
import math
import os
from multiprocessing import Pool
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench.api import run_task                                # noqa: E402
from medabench.registry import get_router                         # noqa: E402
from medabench.tracks import SLACK, get_track, make_lifetime      # noqa: E402
from medaroute.shapes import ShapeChip, plan                     # noqa: E402

OUT = os.path.join(ROOT, "results", "chip_death")
CHIPS, JOBS = get_track("L-elfar-3k").chips[:4], 1000   # the track's first four chips


def chip_run(rname, c):
    track = get_track("L-elfar-3k")
    router = get_router(rname)
    W, ports, order, base, rng, _ = make_lifetime(track, c, JOBS)
    router.reset(track.name, c)
    hh, ww = W.chip.shapes[base]
    site = np.zeros_like(W.health, bool)
    for y, x in ports:
        site[y:y + hh, x:x + ww] = True
    rows, succ, ratio = [], [], []
    for n, (i, j) in enumerate(order):
        s, g = (*ports[i], base), (*ports[j], base)
        ref = plan(W.chip, s, g, "time", True)
        T = sum(d for _, d, _ in ref) if ref else 1
        r = run_task(router, W.chip, s, g, math.ceil(SLACK * T), rng, wear=W.wear)
        W.refresh()
        succ.append(r.success)
        best = plan(ShapeChip(W.health, W.chip.shapes), s, g, "health_time", True)   # true health, mean model
        ratio.append(sum(d / max(p, 1e-9) for _, d, p in best) / T if best else np.inf)
        if (n + 1) % 100 == 0:
            used = W.used() & ~site
            rows.append((n + 1, np.mean(succ[-100:]), W.health[site].mean(), W.health[used].mean() if used.any() else 1.0,
                         float(np.median(ratio[-100:]))))
    return rows


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 135: why L-elfar chips stop working (the first four chips, mean over chips)", "",
          "| router | jobs | success | site health | other used electrodes' health | median best expected time / T |",
          "|---|---|---|---|---|---|"]
    for rname in ("hv-reshaping", "health-astar"):
        with Pool(4) as pool:
            R = np.array(pool.starmap(chip_run, [(rname, c) for c in CHIPS]))
        for k in range(R.shape[1]):
            m = R[:, k].mean(0)
            md.append(f"| {rname} | {int(m[0])} | {100 * m[1]:.1f} % | {m[2]:.2f} | {m[3]:.2f} | {m[4]:.2f} |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
