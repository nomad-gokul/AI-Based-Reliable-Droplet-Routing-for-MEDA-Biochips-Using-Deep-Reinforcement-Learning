"""
Experiment 61: choosing the joint plan by its exact on-time probability (track M).

`joint-on-time` (medabench/multi.py) builds the CBS plan and prioritised space-time plans in every droplet
order, and keeps the one with the highest exact probability that all droplets arrive by the deadline
(Experiment 60's per-droplet values, multiplied). Measured with 5 dice per task on the headline settings of M,
paired with joint planning's 5-dice results from Experiment 60 (same tasks, same dice seeds).

    python experiments/exp61_joint_on_time.py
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
from medabench.multi import run_multi                             # noqa: E402
from medabench.tracks import TRACKS, make_multi                   # noqa: E402
from medaroute import scoring                                      # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402
import exp60_multi_headroom as e60                                # noqa: E402

OUT = os.path.join(ROOT, "results", "joint_on_time")


def job(arg):
    a, li = arg
    tr = TRACKS[e60.TRACK]
    k = tr.droplets[a]
    R = get_router("joint-on-time")
    out = np.zeros((3, tr.n))
    for i in range(tr.n):
        chip, S, G, (_, b_nd), seed, _ = make_multi(tr, k, li, i)
        T = max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(k))
        D = math.ceil(2.0 * T)
        R.reset(e60.TRACK, i)
        meas = []
        for d in range(e60.DICE):
            ok, t, _, _ = run_multi(R, chip, S, G, b_nd, np.random.default_rng(seed + 1 + d * 10_000_000))
            meas.append(ok and t <= D)
        ch = getattr(R, "last_choice", None) or [0.0]
        out[:, i] = np.mean(meas), max(ch), float(int(np.argmax(ch)) == 0)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    tr = TRACKS[e60.TRACK]
    base = np.load(os.path.join(e60.OUT, "exact.npy"))           # settings x (bound, solo, cbs, joint 5 dice) x tasks
    data = scoring.load(os.path.join(e60.OUT, "M_long.csv"))
    tiers = scoring.tiers_from_results(data, 2.0)
    jobs = [(a, li) for a, k in enumerate(tr.droplets) for li, b in enumerate(tr.levels)
            if tiers[f"k{k}_b{b:.2f}"] in scoring.HEADLINE_TIERS]
    with Pool(4) as pool:
        res = pool.map(job, jobs)
    np.save(os.path.join(OUT, "joint_on_time.npy"), np.stack(res))
    md = ["# Experiment 61: joint plan chosen by its exact on-time probability (track M, 5 dice)", "",
          "| setting | joint planning | joint, plan chosen for the deadline | gain (pts) | chosen plan's exact value | CBS plan kept |",
          "|---|---|---|---|---|---|"]
    pairs = []
    for s, ((a, li), r) in enumerate(zip(jobs, res)):
        k, b = tr.droplets[a], tr.levels[li]
        old, new = base[s, 3], r[0]
        pairs.append((new, old))
        md.append(f"| {k} droplets, {b:.0%} | {100 * old.mean():.1f} % | {100 * new.mean():.1f} % | {100 * (new.mean() - old.mean()):+.1f} | "
                  f"{100 * r[1].mean():.1f} % | {100 * r[2].mean():.0f} % |")
    d = scoring.bootstrap_diff(pairs, n_boot=5000)
    md.append(f"| headline | {100 * np.mean([o.mean() for _, o in pairs]):.1f} % | {100 * np.mean([n.mean() for n, _ in pairs]):.1f} % | "
              f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | | |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__" and "--board" not in sys.argv:
    main()


def board():
    """joint-on-time on the frozen M board (1 die, frozen Exp 34 tiers), paired with joint planning."""
    import exp34_published_routers as e34
    e34.NAMES["joint-on-time"] = "Joint planning, plan chosen for the deadline"
    ref = scoring.load(os.path.join(e34.OUT, "M_long.csv"))
    tiers = scoring.tiers_from_results(ref, 2.0)
    rows = e34.multi_long(e60.TRACK, routers=["joint-hv-reshaping", "joint-on-time"])
    p = os.path.join(OUT, "M_board_long.csv")
    e34.write_long(p, rows)
    data = scoring.load(p)
    S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
    a, b = e34.NAMES["joint-on-time"], e34.NAMES["joint-hv-reshaping"]
    d = scoring.bootstrap_diff([(scoring.on_time(data[s][a], 2.0), scoring.on_time(data[s][b], 2.0)) for s in S], n_boot=5000)
    h = {n: float(np.mean([scoring.on_time(data[s][n], 2.0).mean() for s in S])) for n in (a, b)}
    md = ["", "## Frozen board (1 die, Exp 34 tiers)", "",
          f"Headline on time: {a} {100 * h[a]:.1f} %, {b} {100 * h[b]:.1f} %; difference {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] pts."]
    with open(os.path.join(OUT, "SUMMARY.md"), "a") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__" and "--board" in sys.argv:
    board()
