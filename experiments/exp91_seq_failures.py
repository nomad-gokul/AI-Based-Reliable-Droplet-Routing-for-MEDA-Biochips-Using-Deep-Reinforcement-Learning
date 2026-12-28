"""
Experiment 91: why sequential routing fails on routable M-hard tasks. For every routable headline task that a router
does not deliver (one die, the stored seed), re-run it and classify the end: stuck retrying (no droplet moved in the last
100 steps but steps were attempted), deadlock (nothing moved or was attempted; split by whether a parked droplet
sits next to an unfinished droplet's goal), or still moving (oscillation).

    python experiments/exp91_seq_failures.py
"""
import os
import sys
from collections import Counter

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medabench import get_router                                  # noqa: E402
from medabench.api import ChipView                                # noqa: E402
from medabench.multi import MultiActuator, _rects_close           # noqa: E402
from medabench.tracks import TRACKS, make_multi                   # noqa: E402
import exp86_m_hard_dice as e86                                   # noqa: E402
import exp87_m_hard_routable as e87                               # noqa: E402

ROUTERS = ["seq-hv-reshaping", "joint-fixed-shape", "joint-hv-reshaping"]


def run(R, chip, S, G, budget, rng):
    act = MultiActuator(chip, S, budget, rng)
    view = ChipView(chip)
    R.begin(view, list(S), list(G), budget)
    hist = []
    for t in range(budget):
        act.time = t
        act._finish_due()
        R.step(view, act, t)
        hist.append((tuple(act.pos), act.attempts))
        if act.merged or act.pos == list(G):
            break
    return act, hist


def classify(chip, S, G, act, hist):
    pos = list(act.pos)
    done = [pos[j] == G[j] for j in range(len(G))]
    moved = len(set(h[0] for h in hist[-100:])) > 1
    tried = hist[-1][1] > hist[-100][1]
    parked = [j for j in range(len(G)) if done[j]]
    near_goal = any(_rects_close(chip.shapes, G[i], pos[j]) for i in range(len(G)) if not done[i] for j in parked)
    if not moved and tried:
        return "stuck retrying a failing step"
    if not moved:
        return "deadlock, a goal blocked by a parked droplet" if near_goal else "deadlock, waiting en route"
    return "still moving"


def main():
    tr = TRACKS["M-hard"]
    md = ["# Experiment 91: how routers fail on routable M-hard tasks (headline settings, one die)", ""]
    for r in ROUTERS:
        z = np.load(os.path.join(ROOT, "results", "benchmark", "M-hard", r + ".npz"))
        c, n = Counter(), 0
        for a, li in e86.SETS:
            k = tr.droplets[a]
            m = e87.routable(tr, k, li)
            for i in np.flatnonzero(m & (z["delivered"][a, li] == 0)):
                chip, S, G, (_, b_nd), seed, _ = make_multi(tr, k, li, int(i))
                R = get_router(r)
                R.reset("M-hard", int(i))
                act, hist = run(R, chip, S, G, b_nd, np.random.default_rng(seed + 1))
                c[classify(chip, S, G, act, hist) if act.pos != list(G) else "delivered on re-run"] += 1
                n += 1
        md.append(f"- {r}: {n} undelivered routable tasks: " + ", ".join(f"{v} {k}" for k, v in c.most_common()))
    open(os.path.join(e86.OUT, "SUMMARY_failures.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
