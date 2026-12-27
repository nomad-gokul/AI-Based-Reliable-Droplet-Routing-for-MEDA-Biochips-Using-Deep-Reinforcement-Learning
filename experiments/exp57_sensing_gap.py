"""
Experiment 57: how much on-time rate does the imperfect sensor cost? (Elfar et al.'s move model)

On the frontier-set tracks the router sees health through a 3-bit sensor, so the deadline-aware DP of
Experiment 56 is optimal only for the sensed model. For every task of V-hard-elfar and V-soft-elfar we
compute exactly, under the TRUE move probabilities:
  * the oracle optimum: DP on the true probabilities (a perfect sensor and a deadline-aware policy),
  * the sensed optimum: the DP policy computed on the sensed probabilities, evaluated on the true ones
    (counted 0 from any state where it sees no on-time route left, a slight under-estimate),
  * each planner's fixed route planned on sensed health (as on the benchmark), and our router planned
    on true health (perfect sensor),
and report the expected headline (Exp 34 headline settings).

    python experiments/exp57_sensing_gap.py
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
from medaroute.shapes import FrontierChip, plan                    # noqa: E402
import exp34_published_routers as e34                             # noqa: E402
from exp56_deadline_optimum import on_time_prob                   # noqa: E402

OUT = os.path.join(ROOT, "results", "sensing_gap")
PLANNERS = ["health-astar", "shiro2022", "hv-reshaping", "hv-reshaping-mid"]
COLS = PLANNERS + ["ours, perfect sensor", "DP on sensed health", "oracle optimum (perfect sensor + DP)"]


def tables(chip):
    idx, states = {}, []
    for s in range(len(chip.shapes)):
        for y in range(chip.H):
            for x in range(chip.W):
                if chip.valid((y, x, s)):
                    idx[(y, x, s)] = len(states)
                    states.append((y, x, s))
    trans = [list(chip.transitions(st, True)) for st in states]
    A, N = max(len(t) for t in trans), len(states)
    nxt = np.tile(np.arange(N), (A, 1))
    dur = np.full((A, N), 10 ** 6, np.int64)
    ps, pt = np.zeros((A, N)), np.zeros((A, N))
    for n, t in enumerate(trans):
        for a, (v, d, pr) in enumerate(t):
            nxt[a, n], dur[a, n], ps[a, n] = idx[v], d, pr
            pt[a, n] = chip.step_prob(states[n], v, true=True)
    return idx, states, nxt, dur, ps, pt


def dp(nxt, dur, P, D, g, policy=None, Peval=None):
    """Backward DP. With policy=None: maximise with P, return (V, argmax). Else evaluate `policy` with Peval."""
    A, N = nxt.shape
    cols = np.arange(N)
    V = np.zeros((D + 1, N))
    V[:, g] = 1.0
    best = np.full((D + 1, N), -1, np.int64)
    for tau in range(1, D + 1):
        ok = dur <= tau
        left = np.where(ok, tau - dur, 0)
        if policy is None:
            q = np.where(ok, P * V[left, nxt] + (1 - P) * V[left, cols], -1.0)
            a = q.argmax(0)
            best[tau] = np.where(q[a, cols] > 0, a, -1)
            V[tau] = np.maximum(q[a, cols], 0.0)
        else:
            a = policy[tau]
            aa = np.maximum(a, 0)
            l = left[aa, cols]
            v = Peval[aa, cols] * V[l, nxt[aa, cols]] + (1 - Peval[aa, cols]) * V[l, cols]
            V[tau] = np.where((a >= 0) & ok[aa, cols], v, 0.0)
        V[tau, g] = 1.0
    return V, best


def job(arg):
    track, li = arg
    tr = TRACKS[track]
    out = np.zeros((len(COLS), tr.n))
    for i in range(tr.n):
        chip, s, g, (b_dl, _), seed, _ = make_single(tr, li, i)
        view = ChipView(chip)
        ref = plan(chip, s, g, "time", True)
        D = math.ceil(1.5 * (sum(d for _, d, _ in ref) if ref else 1))
        for a, r in enumerate(PLANNERS):
            path = get_router(r).plan(view, s, g, b_dl)
            out[a, i] = on_time_prob(chip, s, path, D) if path else 0.0
        exact = FrontierChip(chip.h, chip.shapes, walls=chip.walls, bits=0)
        path = get_router("hv-reshaping").plan(ChipView(exact), s, g, b_dl)
        out[len(PLANNERS), i] = on_time_prob(chip, s, path, D) if path else 0.0
        idx, states, nxt, dur, ps, pt = tables(chip)
        _, pol = dp(nxt, dur, ps, D, idx[g])
        Vs, _ = dp(nxt, dur, None, D, idx[g], policy=pol, Peval=pt)
        Vt, _ = dp(nxt, dur, pt, D, idx[g])
        out[-2, i], out[-1, i] = Vs[D, idx[s]], Vt[D, idx[s]]
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    names = [e34.NAMES.get(r, r) for r in PLANNERS[:3]] + ["ours + bin-midpoint estimate"] + COLS[len(PLANNERS):]
    md = ["# Experiment 57: what the 3-bit sensor costs (exact, true move probabilities)", ""]
    for track in ("V-hard-elfar", "V-soft-elfar"):
        tr = TRACKS[track]
        ref = scoring.load(os.path.join(e34.OUT, f"{track}_long.csv"))
        tiers = scoring.tiers_from_results(ref, 1.5)
        L = [li for li, b in enumerate(tr.levels) if tiers[f"b{b:.2f}"] in scoring.HEADLINE_TIERS]
        with Pool(4) as pool:
            res = pool.map(job, [(track, li) for li in L])
        P = np.stack(res)
        np.save(os.path.join(OUT, f"{track}_exact.npy"), P)
        head = P.mean(axis=(0, 2))
        md += [f"## {track} (headline settings: " + ", ".join(f"{tr.levels[li]:.0%}" for li in L) + ")", "",
               "| router | expected headline on time | share of the oracle optimum |", "|---|---|---|"]
        for n, v in sorted(zip(names, head), key=lambda t: -t[1]):
            md.append(f"| {n} | {100 * v:.1f} % | {100 * v / head[-1]:.0f} % |")
        md.append("")
        print("\n".join(md[-12:]), flush=True)
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
