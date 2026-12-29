"""
Experiment 167: several droplets over a chip's life. L-elfar's chips, six sites and Elfar wear (10 chips); every job
moves two droplets at once between two disjoint site pairs drawn from the chip's own random stream, with the
deadline 2 x the larger of the two droplets' least times (health ignored), as on the M tracks. The chip wears after
every attempt of either droplet (MultiActuator's wear hook). 500 jobs per chip. Joint planning (joint-on-time-fast)
against sequential reshaping and sequential health-aware A*: per-job on-time success, paired over chips.

    python experiments/exp167_multi_life.py
    K=3 python experiments/exp167_multi_life.py   # Experiment 168: three droplets per job, 300 jobs
    TRACK=L-elfar-bm25 python experiments/exp167_multi_life.py   # Experiment 170: sensor 0.25 low
    CAL=1 TRACK=L-elfar-bm25 python experiments/exp167_multi_life.py   # Experiment 171: self-calibrating joint planner
    EXP=226 TRACK=L-elfar-real python experiments/exp167_multi_life.py   # Experiment 226: the realistic chip-life track
"""
import math
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench.multi import run_multi                             # noqa: E402
from medabench.registry import get_router                         # noqa: E402
from medabench.tracks import get_track, make_lifetime             # noqa: E402
from medaroute import seq_scoring as ss                           # noqa: E402
from medaroute.shapes import plan                                 # noqa: E402

OUT = os.path.join(ROOT, "results", "multi_life")
ROUTERS = ["joint-on-time-fast", "seq-hv-reshaping", "seq-health-astar"]
if os.environ.get("CAL"):                       # Experiment 171: add the self-calibrating joint planner
    ROUTERS = ["joint-on-time-fast-calibrated", "joint-on-time-fast"]
K = int(os.environ.get("K", "2"))            # droplets per job (Experiment 168: 3)
JOBS = 500 if K == 2 else 300
TRACK = os.environ.get("TRACK", "L-elfar")    # Experiment 170: L-elfar-bm25 (sensor 0.25 low)


def chip_run(rname, c):
    track = get_track(TRACK)
    W, ports, _, base, rng, _ = make_lifetime(track, c, 1)
    pick = np.random.default_rng(70_000 + c)
    router = get_router(rname)
    ok = []
    for n in range(JOBS):
        idx = [int(x) for x in pick.choice(len(ports), 2 * K, replace=False)]
        S = [(*ports[j], base) for j in idx[:K]]
        G = [(*ports[j], base) for j in idx[K:]]
        T = 0
        for s, g in zip(S, G):
            ref = plan(W.chip, s, g, "time", True)
            T = max(T, sum(x for _, x, _ in ref) if ref else 1)
        router.reset("L-elfar-multi", n)
        done, t, _, merged = run_multi(router, W.chip, S, G, math.ceil(2.0 * T), rng, wear=W.wear)
        W.refresh()
        ok.append(bool(done and not merged))
    return np.array(ok, float)


def main():
    out = OUT if K == 2 else os.path.join(OUT, f"k{K}")
    if TRACK != "L-elfar":
        out = os.path.join(out, TRACK)
    if os.environ.get("CAL"):
        out = os.path.join(out, "calibrated")
    os.makedirs(out, exist_ok=True)
    chips = get_track("L-elfar").chips
    jobs = [(r, c) for r in ROUTERS for c in chips]
    with Pool(4) as pool:
        res = pool.starmap(chip_run, jobs)
    R = {r: np.array([x for (r2, _), x in zip(jobs, res) if r2 == r]) for r in ROUTERS}
    np.savez(os.path.join(out, "success.npz"), **{r.replace("-", "_"): R[r] for r in ROUTERS})
    exp = os.environ.get("EXP") or (171 if os.environ.get("CAL") else (170 if TRACK != "L-elfar" else (167 if K == 2 else 168)))
    md = [f"# Experiment {exp}: {K} droplets per job over a chip's life ({TRACK} chips, {JOBS} jobs, 10 chips)", "",
          "| router | on-time jobs | jobs 1-100 | 101-200 | 201-300 | joint minus this (95 % CI over chips) | chips joint ahead |",
          "|---|---|---|---|---|---|---|"]
    J = R[ROUTERS[0]].mean(1)
    for r in ROUTERS:
        m = R[r].mean(1)
        cell = "" if r == ROUTERS[0] else "{:+.1f} [{:+.1f}, {:+.1f}] | {}/10".format(
            *[100 * x for x in ss.bootstrap_chips([(J, m)])], int((J > m).sum()))
        md.append(f"| {r} | {100 * m.mean():.1f} % | " + " | ".join(f"{100 * R[r][:, i:i + 100].mean():.1f} %" for i in (0, 100, 200))
                  + f" | {cell or ' |'} |")
    open(os.path.join(out, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
