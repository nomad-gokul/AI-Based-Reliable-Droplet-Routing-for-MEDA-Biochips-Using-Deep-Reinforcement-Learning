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
    unit_speed = False   # True: every move and reshape takes one time step (no shape-dependent speed)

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

    move_exp = 1.0       # true step success is p ** move_exp while planning assumes p (Exps 175, 178)
    reshape_anchor = False  # a reshape keeps the droplet's centre within half a cell (Exp 192)
    reshape_one = False  # a reshape takes one step instead of the new shape's longer side (Exp 191)
    reshape_mult = 1     # a reshape takes reshape_mult x the new shape's longer side (Exp 290)
    move_overhead = 0    # every step takes this many extra time steps, so shape matters relatively less (Exp 291)
    diag_sum = False     # a diagonal move takes h + w steps (Shiro et al.'s rule) instead of max(h, w) (Exp 190)

    def step_prob(self, u, v, true=True):
        """Success probability of the step u -> v: mean health under the droplet
        (a reshape: under the new footprint)."""
        p = self.prob(u) if u[2] == v[2] else self.prob(v)
        return max(p, 0.0) ** self.move_exp if true and self.move_exp != 1.0 else p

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
                    dur = 1 if self.unit_speed else ww if dy == 0 else hh if dx == 0 else \
                        (hh + ww if self.diag_sum else max(hh, ww))
                    dur += self.move_overhead
                    yield nxt, dur, self.step_prob(st, nxt, true=False)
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
                    if self.reshape_anchor and (abs((y2 + h2 / 2) - (y + hh / 2)) > 0.5
                                                or abs((x2 + w2 / 2) - (x + ww / 2)) > 0.5):
                        continue                     # anchored: the centre moves at most half a cell (Exp 192)
                    if self.valid(nxt):
                        yield nxt, (1 if (self.unit_speed or self.reshape_one) else self.reshape_mult * max(h2, w2)) + self.move_overhead, \
                            self.step_prob(st, nxt, true=False)


class FrontierChip(ShapeChip):
    """The MEDA model of Elfar et al. (DATE 2021, TCAD 2022; DATE 2022):
    * degradation D = tau ** (n / c) per electrode (n = actuations so far)
    * a step succeeds with probability = mean D over its *frontier set*, the
      electrodes that pull the droplet: for a move east, the column just east of
      the droplet; a diagonal move needs both its frontier sets (probabilities
      multiplied; a partial diagonal move is counted as a failure here);
      a reshape: the electrodes the new footprint adds
    * the controller senses health with a b-bit health sensor, so routers plan
      with D rounded down to multiples of 1 / 2**b; execution uses the true D."""

    def __init__(self, health, shapes, walls=None, bits=3, noise=0.0, noise_seed=0, bias=0.0, scale=1.0,
                 hidden=None, hidden_reads=None, move_exp=1.0):
        self.bits = bits
        self.move_exp = move_exp           # true step success is p ** move_exp, planning still assumes p (Exp 175)
        self.noise = noise                 # sensor noise: N(0, noise) per electrode and reading (Experiment 55)
        self.bias = bias                   # sensor bias: added to every reading before clipping (Experiment 146)
        self.scale = scale                 # sensor gain: every reading multiplied by this first (Experiment 156)
        self.hidden = hidden               # defects the sensor misses: these electrodes read hidden_reads (Exp 159)
        self.hidden_reads = hidden_reads
        self.noise_seed = noise_seed
        self._reads = 0
        super().__init__(health, shapes, walls)

    def _tables(self):
        super()._tables()
        q = 2 ** self.bits if self.bits else None
        seen = self.h
        if self.noise:
            rng = np.random.default_rng([int(self.noise_seed), self._reads])
            seen = np.clip(self.h + rng.normal(0.0, self.noise, self.h.shape), 0.0, 1.0)
            self._reads += 1
        if self.hidden is not None:
            seen = np.where(self.hidden, self.hidden_reads, seen)
        if self.scale != 1.0:
            seen = np.clip(seen * self.scale, 0.0, 1.0)
        if np.any(self.bias):
            seen = np.clip(seen + self.bias, 0.0, 1.0)
        self.obs = np.floor(seen * q) / q if q else seen.copy()
        self._cs = {}
        for name, D in (("true", self.h), ("obs", self.obs)):
            self._cs[name] = (np.pad(D, ((1, 0), (1, 0))).cumsum(0).cumsum(1),)

    def _box(self, name, y0, x0, y1, x1):
        c = self._cs[name][0]
        return c[y1, x1] - c[y0, x1] - c[y1, x0] + c[y0, x0]

    def step_prob(self, u, v, true=True):
        p = self._step_prob(u, v, true)
        return max(p, 0.0) ** self.move_exp if true and getattr(self, "move_exp", 1.0) != 1.0 else p

    def _step_prob(self, u, v, true=True):
        name = "true" if true else "obs"
        (y, x, s), (y2, x2, s2) = u, v
        h, w = self.shapes[s]
        if s == s2:
            dy, dx = y2 - y, x2 - x
            p = 1.0
            if dx:
                col = x + w if dx > 0 else x - 1
                p *= self._box(name, y2, col, y2 + h, col + 1) / h
            if dy:
                row = y + h if dy > 0 else y - 1
                p *= self._box(name, row, x2, row + 1, x2 + w) / w
            return float(p)
        h2, w2 = self.shapes[s2]
        new = self._box(name, y2, x2, y2 + h2, x2 + w2)
        iy0, ix0, iy1, ix1 = max(y, y2), max(x, x2), min(y + h, y2 + h2), min(x + w, x2 + w2)
        inter, n_int = 0.0, 0
        if iy1 > iy0 and ix1 > ix0:
            inter, n_int = self._box(name, iy0, ix0, iy1, ix1), (iy1 - iy0) * (ix1 - ix0)
        n_new = h2 * w2 - n_int
        return float((new - inter) / n_new) if n_new > 0 else 1.0


def elfar_degradation(rng, H, W, tau=(0.5, 0.7), c=(500, 800)):
    """Per-electrode degradation parameters measured by Elfar et al. (DATE 2022)."""
    return rng.uniform(*tau, (H, W)), rng.uniform(*c, (H, W))


# How each router prices a step (dur = time steps, p = success probability):
COSTS = {
    "unit": lambda dur, p: 1.0,                 # fewest steps (A*, Keszocze et al. 2017)
    "time": lambda dur, p: float(dur),          # least time (Shiro et al. 2022)
    "health": lambda dur, p: 1.0 / max(p, 1e-3),            # health-aware A* (fixed speed)
    "health_time": lambda dur, p: dur / max(p, 1e-3),       # expected time (new)
    "health_tb": lambda dur, p: 1.0 / max(p, 1e-3) + 1e-4 * dur,   # expected attempts, ties broken by time (Exp 247)
    "health_time_k15": lambda dur, p: dur / max(p, 1e-3) ** 1.5,   # risk-averse expected time (Exp 255)
    "health_time_k2": lambda dur, p: dur / max(p, 1e-3) ** 2,      # more risk-averse (Exp 255)
    "health_time_k05": lambda dur, p: dur / max(p, 1e-3) ** 0.5,   # less weight on failure (Exp 267)
    "health_time_k075": lambda dur, p: dur / max(p, 1e-3) ** 0.75,  # (Exp 267)
    "health_time_k125": lambda dur, p: dur / max(p, 1e-3) ** 1.25,  # (Exp 267)
    "health_lin_01": lambda dur, p: 1.0 / max(p, 1e-3) + 0.1 * dur,   # expected attempts plus 0.1 x time (Exp 266)
    "health_lin_03": lambda dur, p: 1.0 / max(p, 1e-3) + 0.3 * dur,   # expected attempts plus 0.3 x time (Exp 266)
    "health_lin_1": lambda dur, p: 1.0 / max(p, 1e-3) + 1.0 * dur,   # expected attempts plus 1.0 x time (Exp 266)
    "health_lin_3": lambda dur, p: 1.0 / max(p, 1e-3) + 3.0 * dur,   # expected attempts plus 3.0 x time (Exp 266)
    "health_lin_10": lambda dur, p: 1.0 / max(p, 1e-3) + 10.0 * dur,   # expected attempts plus 10.0 x time (Exp 266)
    "health_lin_30": lambda dur, p: 1.0 / max(p, 1e-3) + 30.0 * dur,   # expected attempts plus 30.0 x time (Exp 266)
}


def plan(chip, start, goal, cost="health_time", reshape=True, extra=None):
    """Least-cost route from start to goal state. extra(state) adds a per-step
    penalty multiplier (used for wear-aware routing). Returns a list of
    (next_state, duration, prob) or None."""
    f = COSTS[cost]
    min_dur = (min(min(hw) for hw in chip.shapes)
               if cost in ("time", "health_time") and not getattr(chip, "unit_speed", False)
               and not getattr(chip, "reshape_one", False) else 1)   # a one-step reshape can shift the droplet (Exp 191)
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
    return [(v, dur, chip.step_prob(u, v, true=False)) for v, dur, u in out]


def execute(chip, start, path, budget, rng, wear=None):
    """Run a plan; a failed attempt costs its duration and is retried.
    wear(current state, target state, dur) is called for every attempt.
    Returns (success, time used, number of reshapes)."""
    if path is None:
        return False, 0, 0
    t, cur, reshapes = 0, start, 0
    for v, dur, _ in path:
        while True:
            p = chip.step_prob(cur, v)
            if t + dur > budget:
                return False, budget, reshapes
            t += dur
            if wear is not None:
                wear(cur, v, dur)
            if rng.random() < p:
                reshapes += v[2] != cur[2]
                cur = v
                break
    return True, t, reshapes
