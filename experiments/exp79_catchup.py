"""
Experiment 79: a cheap catch-up rule against the deadline-aware DP (V-hard-elfar, V-soft; 5 dice per task).

`hv-catchup` (medabench/routers.py) follows our route and, once the expected time of the rest exceeds the time left
to the deadline, re-plans the rest with the time-only cost. Compared with our router and the deadline-aware DP on the
headline settings (frozen Exp 34 tiers), paired over tasks.

    python experiments/exp79_catchup.py
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medabench import get_router, run_task                       # noqa: E402
from medabench.tracks import TRACKS, make_single                 # noqa: E402
from medaroute import scoring                                     # noqa: E402
from medaroute.shapes import plan                                 # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "catchup")
ROUTERS = ("hv-reshaping", "hv-catchup", "deadline-dp")


def job(a):
    track, li, r = a
    tr = TRACKS[track]
    R = get_router(r)
    out = np.zeros((tr.n, 5))
    for i in range(tr.n):
        chip, s, g, (_, b_nd), seed, _ = make_single(tr, li, i)
        ref = plan(chip, s, g, "time", True)
        D = math.ceil(1.5 * (sum(d for _, d, _ in ref) if ref else 1))
        for d in range(5):
            res = run_task(R, chip, s, g, b_nd, np.random.default_rng(seed + 1 + d * 10_000_000))
            out[i, d] = res.success and res.time <= D
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 79: catch-up rule (5 dice per task, headline settings)", "",
          "| track | ours | ours + catch-up | deadline-aware DP | catch-up minus ours (pts, 95 % CI) |", "|---|---|---|---|---|"]
    for track in ("V-hard-elfar", "V-soft"):
        tr = TRACKS[track]
        tiers = scoring.tiers_from_results(scoring.load(os.path.join(e34.OUT, f"{track}_long.csv")), 1.5)
        L = [li for li, b in enumerate(tr.levels) if tiers[f"b{b:.2f}"] in scoring.HEADLINE_TIERS]
        with Pool(4) as p:
            res = p.map(job, [(track, li, r) for r in ROUTERS for li in L])
        n = len(L)
        A, B, C = res[:n], res[n:2 * n], res[2 * n:]
        d = scoring.bootstrap_diff([(b.mean(1), a.mean(1)) for a, b in zip(A, B)], n_boot=5000)
        h = lambda X: 100 * np.mean([x.mean() for x in X])
        md.append(f"| {track} | {h(A):.1f} % | {h(B):.1f} % | {h(C):.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
        print(md[-1], flush=True)
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
