"""
Volume-preserving droplet reshaping with a shape-dependent speed, on a chip
whose electrodes have a health in [0, 1] (0 = blocked).

Models taken from the MEDA literature:
  * shapes: a droplet keeps its volume (number of electrodes covered),
    w * h = V, with the aspect ratio limited to 3 (Keszocze et al., ASP-DAC 2017,
    restrict shapes to a library because the volume does not change);
    V = 12 gives 3x4, 4x3, 2x6, 6x2
  * one step: every edge of the droplet's rectangle moves by at most one
    electrode (Keszocze et al. 2017, constraint (1)), so a step is a move in one
    of 8 directions or a reshape (which may also shift the droplet by one)
  * speed (Shiro et al., IEEE Access 2022; Biosensors 2025, formula 10): the speed
    is proportional to the number of electrodes on the droplet's leading edge and
    inversely proportional to its volume, so a horizontal move takes w time steps,
    a vertical move h, a diagonal move max(w, h). A reshape is charged max(w', h')
    of the new shape (a conservative choice: the papers' morph formula is ambiguous).
  * reliability (this repository / Elfar et al.): an attempted move succeeds with
    probability = mean health of the electrodes under the droplet (a reshape: under
    the new footprint); a failed attempt costs its full duration and is retried.

States are (y, x, s): top-left corner and shape index into chip.shapes (h, w).
"""
from __future__ import annotations

import heapq
import itertools
import numpy as np


def shape_library(volume=12, max_aspect=3.0):
    out = []
    for h in range(1, volume + 1):
        if volume % h == 0:
            w = volume // h
            if max(h, w) / min(h, w) <= max_aspect:
                out.append((h, w))
    return out


class ShapeChip:
    def __init__(self, health, shapes, walls=None):
        """health: H x W in [0, 1]; walls: optional bool mask of electrodes the
        droplet may never cover (hard blockage)."""
        self.h = np.asarray(health, float)
        self.H, self.W = self.h.shape
        self.shapes = list(shapes)
        self.walls = walls
        self._tables()

    def _tables(self):
        c = np.pad(self.h, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        cw = (np.pad(self.walls.astype(float), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
              if self.walls is not None else None)
        self.p, self.ok = [], []
        for hh, ww in self.shapes:
            box = lambda a: a[hh:, ww:] - a[:-hh, ww:] - a[hh:, :-ww] + a[:-hh, :-ww]
            self.p.append(box(c) / (hh * ww))
            self.ok.append(box(cw) == 0 if cw is not None else np.ones_like(self.p[-1], bool))

    def refresh(self):
        """Call after the health map changed (wear)."""
        self._tables()

    def valid(self, st):
        y, x, s = st
        P = self.p[s]
        return 0 <= y < P.shape[0] and 0 <= x < P.shape[1] and bool(self.ok[s][y, x])

    def prob(self, st):
        return float(self.p[st[2]][st[0], st[1]])

    def footprint(self, st):
        y, x, s = st
        hh, ww = self.shapes[s]
        return slice(y, y + hh), slice(x, x + ww)

    # ------------------------------------------------------------ transitions
    def transitions(self, st, reshape=True):
        """Yield (next_state, duration, prob) for every legal one-step change."""
        y, x, s = st
        hh, ww = self.shapes[s]
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == dx == 0:
                    continue
                nxt = (y + dy, x + dx, s)
                if self.valid(nxt):
                    dur = ww if dy == 0 else hh if dx == 0 else max(hh, ww)
                    yield nxt, dur, self.prob(st)
        if not reshape:
            return
        for s2, (h2, w2) in enumerate(self.shapes):
            if s2 == s:
                continue
            for y2 in (y - 1, y, y + 1):
                if abs((y2 + h2) - (y + hh)) > 1:
                    continue
                for x2 in (x - 1, x, x + 1):
                    if abs((x2 + w2) - (x + ww)) > 1:
                        continue
                    nxt = (y2, x2, s2)
                    if self.valid(nxt):
                        yield nxt, max(h2, w2), self.prob(nxt)


# How each router prices a step (dur = time steps, p = success probability):
COSTS = {
    "unit": lambda dur, p: 1.0,                 # fewest steps (A*, Keszocze et al. 2017)
    "time": lambda dur, p: float(dur),          # least time (Shiro et al. 2022)
    "health": lambda dur, p: 1.0 / max(p, 1e-3),            # health-aware A* (fixed speed)
    "health_time": lambda dur, p: dur / max(p, 1e-3),       # expected time (new)
}


def plan(chip, start, goal, cost="health_time", reshape=True, extra=None):
    """Least-cost route from start to goal state. extra(state) adds a per-step
    penalty multiplier (used for wear-aware routing). Returns a list of
    (next_state, duration, prob) or None."""
    f = COSTS[cost]
    min_dur = min(min(hw) for hw in chip.shapes) if cost in ("time", "health_time") else 1
    h = lambda st: max(abs(st[0] - goal[0]), abs(st[1] - goal[1])) * min_dur
    tie = itertools.count()
    g, parent, closed = {start: 0.0}, {start: None}, set()
    open_ = [(h(start), next(tie), start)]
    while open_:
        _, _, u = heapq.heappop(open_)
        if u == goal:
            break
        if u in closed:
            continue
        closed.add(u)
        for v, dur, p in chip.transitions(u, reshape):
            if v in closed:
                continue
            c = f(dur, p) * (extra(v) if extra else 1.0)
            nv = g[u] + c
            if nv < g.get(v, np.inf):
                g[v], parent[v] = nv, (u, dur)
                heapq.heappush(open_, (nv + h(v), next(tie), v))
    if goal not in parent:
        return None
    out, s = [], goal
    while parent[s] is not None:
        u, dur = parent[s]
        out.append((s, dur, u))
        s = u
    out.reverse()
    # success probability of each step on the current chip
    return [(v, dur, chip.prob(u) if v[2] == u[2] else chip.prob(v)) for v, dur, u in out]


def execute(chip, start, path, budget, rng, wear=None):
    """Run a plan; a failed attempt costs its duration and is retried.
    wear(state, dur) is called for every attempt (the footprint is actuated).
    Returns (success, time used, number of reshapes)."""
    if path is None:
        return False, 0, 0
    t, cur, reshapes = 0, start, 0
    for v, dur, _ in path:
        while True:
            p = chip.prob(cur) if v[2] == cur[2] else chip.prob(v)
            if t + dur > budget:
                return False, budget, reshapes
            t += dur
            if wear is not None:
                wear(v if v[2] != cur[2] else cur, dur)
            if rng.random() < p:
                reshapes += v[2] != cur[2]
                cur = v
                break
    return True, t, reshapes
