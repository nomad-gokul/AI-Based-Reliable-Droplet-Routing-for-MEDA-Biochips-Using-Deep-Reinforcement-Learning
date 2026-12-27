"""Built-in routers. Each is the exact optimum of its own step cost, found with
A* over (position, shape) states (medaroute/shapes.py)."""
from __future__ import annotations

import numpy as np

from medaroute.shapes import FrontierChip, plan

from .api import Router
from .registry import register


class _ShapePlanner(Router):
    cost = "unit"

    def plan(self, chip, start, goal, budget):
        return plan(chip, start, goal, self.cost, self.reshapes)


@register
class AStar(_ShapePlanner):
    name = "astar"
    citation = ""
    cost, uses_health, reshapes = "unit", False, False


@register
class HealthAStar(_ShapePlanner):
    name = "health-astar"
    citation = "health-aware A*: step cost 1/p, as in Elfar et al. (TCAD 2023) baselines"
    cost, uses_health, reshapes = "health", True, False


@register
class Keszocze2017(_ShapePlanner):
    name = "keszocze2017"
    citation = "Keszocze et al., Exact routing for MEDA biochips, ASP-DAC 2017"
    cost, uses_health, reshapes = "unit", False, True


@register
class Shiro2022(_ShapePlanner):
    name = "shiro2022"
    citation = "Shiro et al., shape-dependent velocity routing for MEDA, IEEE Access 2022"
    cost, uses_health, reshapes = "time", False, True


@register
class HealthVelocityReshaping(_ShapePlanner):
    name = "hv-reshaping"
    citation = "health- and velocity-aware reshaping (this repository, paper/draft.md)"
    cost, uses_health, reshapes = "health_time", True, True


# ---------------------------------------------------------------- ablations (Experiment 35)
# The three missing corners of the grid {step cost: unit, health, time, health_time} x
# {reshaping: no, yes}; the other five are the routers above. Not reference routers.
@register
class AblTimeFixed(_ShapePlanner):
    name = "abl-time"
    citation = "ablation: shape-dependent time as the step cost, fixed 3x4 shape, health ignored"
    cost, uses_health, reshapes = "time", False, False


@register
class AblHealthTimeFixed(_ShapePlanner):
    name = "abl-health-time"
    citation = "ablation: expected time (duration / p) as the step cost, fixed 3x4 shape"
    cost, uses_health, reshapes = "health_time", True, False


@register
class AblHealthReshape(_ShapePlanner):
    name = "abl-health-reshape"
    citation = "ablation: expected number of attempts (1 / p) as the step cost, reshaping allowed, durations ignored"
    cost, uses_health, reshapes = "health", True, True


# ---------------------------------------------------------------- sensor-aware planning (Experiment 49)
@register
class HVReshapingMidpoint(_ShapePlanner):
    """Our router, planning on the expected health within each sensor bin instead of its lower edge.

    A b-bit sensor reports health rounded down to a multiple of 1 / 2^b, so a reading r < 1 means the
    true health lies in [r, r + 1 / 2^b). Planning on r (as every other router does) treats a 1-bit
    reading of 0.5 as 0.5 even when the electrode is at 0.99. This router plans on r + 1 / 2^(b+1), the
    mean of the bin under a uniform prior; a reading of 1 stays 1. Not a published router."""
    name = "hv-reshaping-mid"
    citation = "ours with a bin-midpoint health estimate for b-bit sensors (Experiment 49)"
    cost, uses_health, reshapes = "health_time", True, True

    def plan(self, chip, start, goal, budget):
        b = chip.sensor_bits
        if not b:
            return plan(chip, start, goal, self.cost, self.reshapes)
        r = chip.health
        est = np.where(r < 1.0, r + 0.5 / 2 ** b, 1.0)
        proxy = FrontierChip(est, chip.shapes, walls=chip.walls, bits=0)
        proxy.unit_speed = chip.unit_speed
        return plan(proxy, start, goal, self.cost, self.reshapes)


@register
class HealthAStarMidpoint(HVReshapingMidpoint):
    """Health-aware A* (fixed shape, step cost 1 / p) with the same bin-midpoint estimate (Experiment 49)."""
    name = "health-astar-mid"
    citation = "health-aware A* with a bin-midpoint health estimate for b-bit sensors (Experiment 49)"
    cost, uses_health, reshapes = "health", True, False


# ---------------------------------------------------------------- deadline-aware optimum (Experiment 56)
@register
class DeadlineDP(Router):
    """The policy that maximises the probability of arriving on time, by dynamic programming over
    (state, time left) on the sensed move model. The router computes the deadline itself from the
    public v1.0 rule (ceil(slack x least time, health ignored)); after the deadline, or once no
    on-time route is left, it follows our expected-time route (hv-reshaping) to deliver eventually.
    On the mean-health tracks (exact sensor) its on-time rate is the best any router can reach in
    expectation, so it bounds the leaderboard from above."""
    name = "deadline-dp"
    citation = "optimal on-time policy (dynamic programming; this repository, Experiment 56)"
    uses_health, reshapes = True, True
    slack = 1.5

    def _tables(self, chip):
        idx, states = {}, []
        for s in range(len(chip.shapes)):
            for y in range(chip.H):
                for x in range(chip.W):
                    if chip.valid((y, x, s)):
                        idx[(y, x, s)] = len(states)
                        states.append((y, x, s))
        trans = [list(chip.transitions(st, True)) for st in states]
        A = max(len(t) for t in trans)
        N = len(states)
        nxt = np.tile(np.arange(N), (A, 1))
        dur = np.full((A, N), 10 ** 6, np.int64)
        p = np.zeros((A, N))
        for n, t in enumerate(trans):
            for a, (v, d, pr) in enumerate(t):
                nxt[a, n], dur[a, n], p[a, n] = idx[v], d, pr
        return idx, states, nxt, dur, p

    def route(self, chip, start, goal, act):
        ref = plan(chip, start, goal, "time", True)
        if ref is None:
            return
        T = sum(d for _, d, _ in ref)
        D = min(int(np.ceil(self.slack * T)), act.budget)
        idx, states, nxt, dur, p = self._tables(chip)
        N, g = len(states), idx[goal]
        V = np.zeros((D + 1, N))
        V[:, g] = 1.0
        best = np.full((D + 1, N), -1, np.int64)
        cols = np.arange(N)
        for tau in range(1, D + 1):
            ok = dur <= tau
            left = np.where(ok, tau - dur, 0)
            q = np.where(ok, p * V[left, nxt] + (1 - p) * V[left, cols], -1.0)
            a = q.argmax(0)
            V[tau] = np.maximum(q[a, cols], 0.0)
            best[tau] = np.where(q[a, cols] > 0, a, -1)
            V[tau, g] = 1.0
        st = start
        while st != goal:
            tau = D - act.time
            n = idx[st]
            if tau <= 0 or best[tau, n] < 0:
                break
            a = best[tau, n]
            r = act.attempt(states[nxt[a, n]])
            if r is None:
                return
            st = act.state
        if st == goal:
            return
        rest = plan(chip, st, goal, "health_time", True)      # deliver eventually
        if rest is None:
            return
        for v, _, _ in rest:
            while True:
                r = act.attempt(v)
                if r is None:
                    return
                if r:
                    break


# ---------------------------------------------------------------- speed-model mismatch (Experiment 62)
@register
class HVReshapingShiroModel(_ShapePlanner):
    """Our router planning with Shiro et al.'s shape-dependent speed whatever the chip's real speed is,
    to measure the cost of a wrong speed model (Experiment 62). On chips with that speed model it is
    the same as hv-reshaping. Mean-health chips only. Not a reference router."""
    name = "hv-reshaping-shiro-model"
    citation = "ours, always assuming shape-dependent speed (Experiment 62)"
    cost, uses_health, reshapes = "health_time", True, True

    def plan(self, chip, start, goal, budget):
        from medaroute.shapes import ShapeChip
        proxy = ShapeChip(chip.health, chip.shapes, walls=chip.walls)
        proxy.unit_speed = False
        return plan(proxy, start, goal, self.cost, self.reshapes)
