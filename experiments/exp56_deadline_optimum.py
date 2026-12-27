"""
Experiment 56: how far is each router from the best on-time rate any router can reach?

`deadline-dp` (medabench/routers.py) maximises the probability of arriving by the v1.0 deadline
ceil(1.5 T) by dynamic programming over (state, time left). On the mean-health tracks the sensor is
exact, so its value at the start state is the highest on-time probability any router can have on that
task. For every task of V-soft and V-hard we compute, without dice:
  * the optimum (the DP value at the start, deadline left),
  * the exact on-time probability of each planner's fixed route (time to the goal is a sum of
    duration x geometric number of tries per step; its distribution is convolved up to the deadline),
and report the expected headline (mean over the medium + hard settings of Exp 34) and the gap to the
optimum. Separately, `python -m medabench.score --router deadline-dp --track V-soft` puts the policy on
the dice-based leaderboard.

    python experiments/exp56_deadline_optimum.py           # exact values
    python experiments/exp56_deadline_optimum.py --dice    # after scoring deadline-dp on V-soft and V-hard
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
from medabench.tracks import TRACKS, make_single                  # noqa: E402
from medaroute import scoring                                      # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "deadline_optimum")
PLANNERS = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]


def on_time_prob(chip, start, path, D):
    """P(a fixed route reaches its end within D time steps), retrying each failed step."""
    dist = np.zeros(D + 1)
    dist[0] = 1.0
    cur = start
    for v, d, _ in path:
        p = chip.step_prob(cur, v)                # true probability
        new = np.zeros(D + 1)
        k, w = 1, p
        while k * d <= D and w > 1e-12:
            new[k * d:] += w * dist[:D + 1 - k * d]
            k += 1
            w *= 1 - p
        dist = new
        cur = v
    return float(dist.sum())


SLACK = 1.5


def job(arg):
    track, li = arg[:2]
    slack = arg[2] if len(arg) > 2 else SLACK
    tr = TRACKS[track]
    dp = get_router("deadline-dp")
    out = np.zeros((len(PLANNERS) + 1, tr.n))
    for i in range(tr.n):
        chip, s, g, (b_dl, _), seed, _ = make_single(tr, li, i)
        view = ChipView(chip)
        ref = plan(chip, s, g, "time", True)
        T = sum(d for _, d, _ in ref) if ref else 1
        D = math.ceil(slack * T)
        for a, r in enumerate(PLANNERS):
            path = get_router(r).plan(view, s, g, b_dl)
            out[a, i] = on_time_prob(chip, s, path, D) if path else 0.0
        idx, states, nxt, dur, p = dp._tables(view)
        N, gi = len(states), idx[g]
        V = np.zeros((D + 1, N))
        V[:, gi] = 1.0
        cols = np.arange(N)
        for tau in range(1, D + 1):
            ok = dur <= tau
            left = np.where(ok, tau - dur, 0)
            q = np.where(ok, p * V[left, nxt] + (1 - p) * V[left, cols], 0.0)
            V[tau] = q.max(0)
            V[tau, gi] = 1.0
        out[-1, i] = V[D, idx[s]]
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    names = [e34.NAMES[r] for r in PLANNERS] + ["optimum (deadline-aware DP)"]
    md = ["# Experiment 56: distance to the optimal on-time rate (exact, no dice)", ""]
    for track in ("V-soft", "V-hard"):
        tr = TRACKS[track]
        ref = scoring.load(os.path.join(e34.OUT, f"{track}_long.csv"))
        tiers = scoring.tiers_from_results(ref, 1.5)
        L = [li for li, b in enumerate(tr.levels) if tiers[f"b{b:.2f}"] in scoring.HEADLINE_TIERS]
        with Pool(4) as pool:
            res = pool.map(job, [(track, li) for li in range(len(tr.levels))])
        P = np.stack(res)                                  # levels x routers x tasks
        np.save(os.path.join(OUT, f"{track}_exact.npy"), P)
        head = P[L].mean(axis=(0, 2))
        md += [f"## {track} (headline settings: " + ", ".join(f"{tr.levels[li]:.0%}" for li in L) + ")", "",
               "| router | expected headline on time | gap to the optimum (pts) | share of the optimum |", "|---|---|---|---|"]
        for n, v in sorted(zip(names, head), key=lambda t: -t[1]):
            md.append(f"| {n} | {100 * v:.1f} % | {100 * (head[-1] - v):.1f} | {100 * v / head[-1]:.0f} % |")
        md += ["", "Per blocked fraction (expected on time, ours / optimum): " + "; ".join(
            f"{b:.0%} {100 * P[li, PLANNERS.index('hv-reshaping')].mean():.1f} / {100 * P[li, -1].mean():.1f}"
            for li, b in enumerate(tr.levels)), ""]
        print("\n".join(md[-12:]), flush=True)
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__" and "--dice" not in sys.argv:
    main()


def dice_board():
    """The deadline-aware policy on the dice-based v1.0 board (frozen tiers of Exp 34)."""
    e34.NAMES["deadline-dp"] = "optimum (deadline-aware DP)"
    md = ["", "## With the benchmark's dice (v1.0 scoring, frozen tiers)", "",
          "| track | optimum | ours | lead of the optimum over ours (pts, 95 % CI) |", "|---|---|---|---|"]
    for track in ("V-soft", "V-hard"):
        ref = scoring.load(os.path.join(e34.OUT, f"{track}_long.csv"))
        tiers = scoring.tiers_from_results(ref, 1.5)
        rows, _ = e34.single_long(track, routers=["hv-reshaping", "deadline-dp"])
        p = os.path.join(OUT, f"{track}_dice_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        a, b = e34.NAMES["deadline-dp"], e34.NAMES["hv-reshaping"]
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][a], 1.5), scoring.on_time(data[s][b], 1.5)) for s in S],
                                   n_boot=5000)
        h = {n: float(np.mean([scoring.on_time(data[s][n], 1.5).mean() for s in S])) for n in (a, b)}
        md.append(f"| {track} | {100 * h[a]:.1f} % | {100 * h[b]:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    with open(os.path.join(OUT, "SUMMARY.md"), "a") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__" and "--dice" in sys.argv:
    dice_board()
