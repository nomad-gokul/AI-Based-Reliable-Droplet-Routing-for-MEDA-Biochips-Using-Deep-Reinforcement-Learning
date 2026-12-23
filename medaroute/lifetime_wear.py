"""
Track L (lifetime wear) for the benchmark runner: the wearing chip and the four routers of
Experiment 11 (experiments/exp11_lifetime_wear.py), as package code so the runner does not
import an experiment script. Behaviour is identical to Exp 11 (tested against its stored per-job
results in tests/test_runner.py).

  simple wear: half of the electrodes decay, factor U(0.6, 1.0) every 50 actuations
  elfar wear:  D = tau ** (n / c), Elfar et al.'s measured tau, c; frontier-set moves; 3-bit sensor
"""
from __future__ import annotations

import math

import numpy as np

from .shapes import ShapeChip, FrontierChip, elfar_degradation, plan, execute

THRESH, PRIOR_D, LAM = 50, 0.9, 5.0
METHODS = ["Health-aware A* (fixed shape)", "Velocity-aware routing [Shiro 2022]",
           "Health- and velocity-aware reshaping", "+ wear anticipation (new)"]


class WearingChip:
    """Exp 11's WearingChip, with the wear model as an argument."""

    def __init__(self, seed, size, shapes, model="simple"):
        self.model = model
        rng = np.random.default_rng(seed)
        self.decay = np.where(rng.random((size, size)) < 0.5, rng.uniform(0.6, 1.0, (size, size)), 1.0)
        self.health = np.ones((size, size))
        self.usage = np.zeros((size, size), np.int64)
        self.events = np.zeros((size, size), np.int64)
        if model == "elfar":
            self.tau, self.c = elfar_degradation(rng, size, size)
            self.n = np.zeros((size, size))
            self.chip = FrontierChip(self.health, shapes, bits=3)
        else:
            self.chip = ShapeChip(self.health, shapes)

    def wear(self, cur, v, dur):
        if self.model == "elfar":
            ys, xs = self.chip.footprint(v)
            self.n[ys, xs] += dur
            self.health[ys, xs] = self.tau[ys, xs] ** (self.n[ys, xs] / self.c[ys, xs])
            return
        ys, xs = self.chip.footprint(v if v[2] != cur[2] else cur)
        self.usage[ys, xs] += dur
        hit = self.usage >= THRESH
        if hit.any():
            k = self.usage[hit] // THRESH
            self.health[hit] *= self.decay[hit] ** k
            self.events[hit] += k
            self.usage[hit] -= k * THRESH

    def used(self):
        return self.n > 0 if self.model == "elfar" else self.events + self.usage > 0

    def refresh(self):
        self.chip.h = self.health
        self.chip.refresh()

    def fragility(self):
        if self.model == "elfar":
            obs = np.clip(self.chip.obs, 1e-3, 1.0)
            rate = np.where(self.n > 0, -np.log(obs) / np.maximum(self.n, 1), -np.log(0.6) / 650)
            return 1.0 - np.exp(-50 * rate)
        d = np.full(self.health.shape, PRIOR_D)
        seen = self.events > 0
        d[seen] = np.clip(self.health[seen], 1e-6, 1) ** (1.0 / self.events[seen])
        return 1.0 - d


def route(W, method, s, g, shapes):
    """The plan of one of the four Exp 11 routers on the current chip."""
    if method == METHODS[0]:
        return plan(W.chip, s, g, "health", False)
    if method == METHODS[1]:
        return plan(W.chip, s, g, "time", True)
    if method == METHODS[2]:
        return plan(W.chip, s, g, "health_time", True)
    fr = W.fragility()
    c_ = np.pad(fr, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    tabs = [(c_[hh:, ww:] - c_[:-hh, ww:] - c_[hh:, :-ww] + c_[:-hh, :-ww]) / (hh * ww) for hh, ww in shapes]
    return plan(W.chip, s, g, "health_time", True, extra=lambda v: 1.0 + LAM * tabs[v[2]][v[0], v[1]])


def run_chip(chip, model, method, sites, jobs, shapes, T=None, slack=1.5, n_jobs=None, eventual=None):
    """One chip's job sequence.
    T=None: Exp 11's deadline, recomputed before every job as the least time of a reshaping droplet
    on the current (worn) chip with `shapes`; else the given per-job T (v1.0: T_r2, fresh chip).
    eventual=None: Exp 11's budget, the deadline itself (a late job is abandoned at the deadline);
    eventual=10: the droplet keeps going up to 10 T, as in tracks D and S (v1.0).
    Returns per-job ok (delivered and t <= ceil(slack T)), got, t, and the final health map."""
    base = shapes.index((3, 4))
    W = WearingChip(20_000 + chip, 30, shapes, model)
    ex = np.random.default_rng(30_000 + chip)
    n = len(jobs) if n_jobs is None else n_jobs
    ok, got, tt = np.zeros(n, bool), np.zeros(n, bool), np.zeros(n)
    for k in range(n):
        i, j = jobs[k]
        s, g = (int(sites[i][0]), int(sites[i][1]), base), (int(sites[j][0]), int(sites[j][1]), base)
        Tk = sum(d for _, d, _ in plan(W.chip, s, g, "time", True)) if T is None else T[k]
        D = math.ceil(slack * Tk)
        budget = D if eventual is None else eventual * Tk
        path = route(W, method, s, g, shapes)
        got[k], tt[k], _ = execute(W.chip, s, path, budget, ex, wear=W.wear)
        ok[k] = got[k] and tt[k] <= D
        W.refresh()
    return {"ok": ok, "got": got, "t": tt, "final_D": W.health.copy()}
