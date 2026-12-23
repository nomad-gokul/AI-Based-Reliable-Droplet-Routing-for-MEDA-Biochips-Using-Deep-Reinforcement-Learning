"""
Track R (reshaping under blockage) for the benchmark runner: Experiment 9's chip, planner and
executor (experiments/exp9_reshaping.py) as package code. A 3x3 droplet may reshape to 2x4 or 4x2
(one time step, success = mean health of the new footprint); moves succeed with the mean health
under the current footprint; no wear within a task. Tested against Exp 9's stored results.
"""
from __future__ import annotations

import heapq
import itertools

import numpy as np

from .env import ACTIONS

SHAPES = [(3, 3), (2, 4), (4, 2)]
METHODS = {"A*": (False, False), "Health-aware A*": (True, False),
           "Reshaping A*": (False, True), "Health-aware reshaping A*": (True, True)}


class Chip:
    def __init__(self, health, blocked, hard):
        self.h, self.blocked, self.hard = health, blocked, hard
        self.H, self.W = health.shape
        c = np.pad(health, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        cb = np.pad(blocked.astype(float), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        self.p, self.ok = {}, {}
        for s, (hh, ww) in enumerate(SHAPES):
            box = lambda a: a[hh:, ww:] - a[:-hh, ww:] - a[hh:, :-ww] + a[:-hh, :-ww]
            self.p[s] = box(c) / (hh * ww)
            self.ok[s] = box(cb) == 0 if hard else np.ones_like(self.p[s], bool)

    def valid(self, y, x, s):
        P = self.p[s]
        return 0 <= y < P.shape[0] and 0 <= x < P.shape[1] and self.ok[s][y, x]

    def prob(self, y, x, s):
        return float(self.p[s][y, x])

    def neighbours(self, st, reshape):
        y, x, s = st
        for a, (dy, dx) in enumerate(ACTIONS):
            if self.valid(y + dy, x + dx, s):
                yield a, (y + dy, x + dx, s)
        if reshape:
            h0, w0 = SHAPES[s]
            for s2, (h2, w2) in enumerate(SHAPES):
                if s2 == s:
                    continue
                for oy in range(min(0, h0 - h2), max(0, h0 - h2) + 1):
                    for ox in range(min(0, w0 - w2), max(0, w0 - w2) + 1):
                        if self.valid(y + oy, x + ox, s2):
                            yield ("m", s2), (y + oy, x + ox, s2)


def plan(chip, start, goal, health_aware, reshape):
    h = lambda st: max(abs(st[0] - goal[0]), abs(st[1] - goal[1]))
    tie = itertools.count()
    open_, g, parent, closed = [(h(start), next(tie), start)], {start: 0.0}, {start: None}, set()
    while open_:
        _, _, u = heapq.heappop(open_)
        if u == goal:
            break
        if u in closed:
            continue
        closed.add(u)
        for a, v in chip.neighbours(u, reshape):
            if v in closed:
                continue
            pp = chip.prob(*v) if isinstance(a, tuple) else chip.prob(*u)
            c = 1.0 / max(pp, 1e-3) if health_aware else 1.0
            nv = g[u] + c
            if nv < g.get(v, np.inf):
                g[v], parent[v] = nv, (u, a)
                heapq.heappush(open_, (nv + h(v), next(tie), v))
    if goal not in parent:
        return None
    steps, s = [], goal
    while parent[s] is not None:
        u, a = parent[s]; steps.append((a, s)); s = u
    return steps[::-1]


def execute(chip, start, path, budget, rng):
    """Returns (arrived, time). A failed move or reshape is retried; success iff done by `budget`."""
    if path is None:
        return False, 0
    st, t = start, 0
    for a, nxt in path:
        pp = chip.prob(*nxt) if isinstance(a, tuple) else chip.prob(*st)
        while True:
            if t >= budget:
                return False, t
            t += 1
            if rng.random() < pp:
                st = nxt
                break
    return True, t
