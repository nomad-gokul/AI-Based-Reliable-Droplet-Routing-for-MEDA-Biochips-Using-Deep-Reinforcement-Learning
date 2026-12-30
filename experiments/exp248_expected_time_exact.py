"""
Experiment 248: is our router's plan the exact minimum expected time? On the benchmark's executor a failed step costs
its duration and leaves the droplet in place, so the expected time of a step retried until it succeeds is duration / p,
and the stochastic shortest path problem (choose the next step in every state to minimise expected time to the goal)
should reduce to a shortest path with that cost. Check: for 20 tasks on each of V-soft-elfar, V-hard-elfar and
V-hard-elfar-real at the middle setting, solve the full stochastic shortest path by value iteration over every
(position, shape) state, using the router's own model (sensor readings), and compare its optimal expected time from the
start with the Dijkstra cost of our router's plan. Also the same for Exp 245's cycle objective (p only, cost 1 / p).

    python experiments/exp248_expected_time_exact.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench import get_router                                  # noqa: E402
from medabench.api import ChipView                                # noqa: E402
from medabench.tracks import TRACKS, make_single                  # noqa: E402

OUT = os.path.join(ROOT, "results", "deadline_optimum")
N = 20


def ssp(view, start, goal, cost):
    """Value iteration for min expected cost to goal: V(u) = min_v [c(u, v) + p V(v) + (1 - p) V(u)] over steps u -> v,
    i.e. V(u) = min_v [c / p + V(v)] when a failure leaves the droplet in place. Solved directly by Bellman sweeps
    with the general form (no reduction assumed)."""
    states, edges, seen = [start], {}, {start}
    i = 0
    while i < len(states):
        u = states[i]
        i += 1
        edges[u] = [(v, d, p) for v, d, p in view.transitions(u, True) if p > 0]
        for v, _, _ in edges[u]:
            if v not in seen:
                seen.add(v)
                states.append(v)
    V = {u: np.inf for u in states}
    V[goal] = 0.0
    for _ in range(10_000):
        delta = 0.0
        for u in states:
            if u == goal:
                continue
            best = V[u]
            for v, d, p in edges[u]:
                c = cost(d, p)
                # q = c + p V(v) + (1 - p) q  ->  q = (c + p V(v)) / p, the general fixed point of retrying
                q = (c + p * V[v]) / p
                if q < best:
                    best = q
            if best < V[u] - 1e-12:
                delta = max(delta, V[u] - best if np.isfinite(V[u]) else np.inf)
                V[u] = best
        if delta < 1e-9:
            break
    return V[start]


def main():
    md = ["# Experiment 248: our plan against the exact minimum expected time (router's own model)", "",
          "| board | objective | tasks | largest relative gap, plan cost vs exact optimum |", "|---|---|---|---|"]
    for tr in ("V-soft-elfar", "V-hard-elfar", "V-hard-elfar-real"):
        T = TRACKS[tr]
        li = len(T.levels) // 2
        for r, cost, lab in (("hv-reshaping", lambda d, p: d, "expected time (ours)"),
                             ("abl-health-reshape", lambda d, p: 1.0, "expected cycles (Exp 245 stand-in)")):
            gaps, n = [], 0
            for i in range(N):
                chip, s, g, (b, _), _, _ = make_single(T, li, i)
                view = ChipView(chip)
                path = get_router(r).plan(view, s, g, b)
                if not path:
                    continue
                plan_cost = sum(cost(d, p) / p for _, d, p in path)
                exact = ssp(view, s, g, cost)
                gaps.append(abs(plan_cost - exact) / exact)
                n += 1
            md.append(f"| {tr} | {lab} | {n} | {max(gaps):.2e} |")
        print(tr, "done", flush=True)
    open(os.path.join(OUT, "SUMMARY_expected_time_exact.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
