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


def _copy_rules(proxy, chip):
    """A planning proxy follows the chip's move rules (diagonal and reshape times; Exps 190-192)."""
    for a in ("diag_sum", "reshape_one", "reshape_anchor"):
        if getattr(chip, a, False):
            setattr(proxy, a, True)
    for a in ("reshape_mult", "move_overhead"):    # Exps 290-291 (no router used in those experiments plans on a proxy)
        if a in vars(chip):
            setattr(proxy, a, getattr(chip, a))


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


@register
class AblHealthReshapeTB(_ShapePlanner):
    name = "abl-health-reshape-tb"
    citation = ("stand-in for Elfar et al.'s min-expected-cycles objective with morphing, equal-cycle routes broken "
                "by least time (Experiment 247)")
    cost, uses_health, reshapes = "health_tb", True, True


@register
class AblHealthLin01(_ShapePlanner):
    name = "abl-health-lin-01"
    citation = "min expected cycles plus 0.1 x duration, reshaping allowed (Experiment 266)"
    cost, uses_health, reshapes = "health_lin_01", True, True


@register
class AblHealthLin03(_ShapePlanner):
    name = "abl-health-lin-03"
    citation = "min expected cycles plus 0.3 x duration, reshaping allowed (Experiment 266)"
    cost, uses_health, reshapes = "health_lin_03", True, True


@register
class AblHealthLin1(_ShapePlanner):
    name = "abl-health-lin-1"
    citation = "min expected cycles plus 1 x duration, reshaping allowed (Experiment 266)"
    cost, uses_health, reshapes = "health_lin_1", True, True


@register
class AblHealthLin3(_ShapePlanner):
    name = "abl-health-lin-3"
    citation = "min expected cycles plus 3 x duration, reshaping allowed (Experiment 266)"
    cost, uses_health, reshapes = "health_lin_3", True, True


@register
class AblHealthLin10(_ShapePlanner):
    name = "abl-health-lin-10"
    citation = "min expected cycles plus 10 x duration, reshaping allowed (Experiment 266)"
    cost, uses_health, reshapes = "health_lin_10", True, True


@register
class AblHealthLin30(_ShapePlanner):
    name = "abl-health-lin-30"
    citation = "min expected cycles plus 30 x duration, reshaping allowed (Experiment 266)"
    cost, uses_health, reshapes = "health_lin_30", True, True


@register
class AblTimeK05(_ShapePlanner):
    name = "abl-time-k05"
    citation = "duration / p ** 0.5, reshaping allowed (ours is exponent 1; Experiment 267)"
    cost, uses_health, reshapes = "health_time_k05", True, True


@register
class AblTimeK075(_ShapePlanner):
    name = "abl-time-k075"
    citation = "duration / p ** 0.75, reshaping allowed (ours is exponent 1; Experiment 267)"
    cost, uses_health, reshapes = "health_time_k075", True, True


@register
class AblTimeK125(_ShapePlanner):
    name = "abl-time-k125"
    citation = "duration / p ** 1.25, reshaping allowed (ours is exponent 1; Experiment 267)"
    cost, uses_health, reshapes = "health_time_k125", True, True


@register
class AblTimeK15(_ShapePlanner):
    name = "abl-time-k15"
    citation = "duration / p ** 1.5, reshaping allowed (ours is exponent 1; Experiment 267)"
    cost, uses_health, reshapes = "health_time_k15", True, True


@register
class AblTimeK2(_ShapePlanner):
    name = "abl-time-k2"
    citation = "duration / p ** 2, reshaping allowed (ours is exponent 1; Experiment 267)"
    cost, uses_health, reshapes = "health_time_k2", True, True


def _on_time_prob(chip, start, path, D):
    """P(a fixed route reaches its end within D time steps) on the router's own model, retrying each failed step."""
    dist = np.zeros(D + 1)
    dist[0] = 1.0
    cur = start
    for v, d, _ in path:
        p = chip.step_prob(cur, v)
        new = np.zeros(D + 1)
        k, w = 1, p
        while k * d <= D and w > 1e-12:
            new[k * d:] += w * dist[:D + 1 - k * d]
            k += 1
            w *= 1 - p
        dist = new
        cur = v
    return float(dist.sum())


@register
class HVPickOnTime(_ShapePlanner):
    """Ours plus a deadline-aware choice among candidate routes: plans under several step costs (expected time, two
    risk-averse versions that weight unreliable steps more, least time, expected attempts) and keeps the one with
    the highest on-time probability for the deadline (computed by the public v1.0 rule, as deadline-dp does) on the
    router's own model; another cost's route replaces the
    expected-time route only if it is at least 1 point more likely to arrive on time. Not a
    published router (Experiment 255)."""
    name = "hv-pick-on-time"
    citation = "ours with the route chosen for the deadline among five step costs (Experiment 255)"
    cost, uses_health, reshapes = "health_time", True, True
    costs = ("health_time", "health_time_k15", "health_time_k2", "time", "health_tb")
    margin = 0.01                                # 1 point of on-time probability; tiny tail differences decide nothing

    slack = 1.5

    def plan(self, chip, start, goal, budget):
        ref = plan(chip, start, goal, "time", True)        # the public v1.0 deadline rule, as deadline-dp uses it
        if ref is None:
            return None
        D = min(int(np.ceil(self.slack * sum(d for _, d, _ in ref))), int(budget))
        best, best_p = None, -1.0
        for c in self.costs:                     # expected time first: another route must beat it by `margin`
            path = plan(chip, start, goal, c, True)
            if not path:
                continue
            q = _on_time_prob(chip, start, path, D)
            if best is None or q > best_p + self.margin:
                best, best_p = path, q
        return best


@register
class HVAdaptive(HVPickOnTime):
    """Ours, re-choosing the route after every failed step for the time left: at the start and after each failure,
    the five candidate routes from the droplet's current state are compared by their on-time probability for the
    remaining time (deadline from the public v1.0 rule), and ours' expected-time route is replaced only when another
    is at least 1 point more likely. After the deadline it follows ours' route. Not a published router (Experiment 256)."""
    name = "hv-adaptive"
    citation = "ours, route re-chosen for the time left after every failed step (Experiment 256)"

    def _choose(self, chip, start, goal, D):
        best, best_p = None, -1.0
        for c in self.costs:
            path = plan(chip, start, goal, c, True)
            if not path:
                continue
            q = _on_time_prob(chip, start, path, D) if D > 0 else 0.0
            if best is None or q > best_p + self.margin:
                best, best_p = path, q
        return best

    def route(self, chip, start, goal, act):
        ref = plan(chip, start, goal, "time", True)
        if ref is None:
            return
        D = min(int(np.ceil(self.slack * sum(d for _, d, _ in ref))), act.budget)
        path = self._choose(chip, start, goal, D)
        while path:
            for v, _, _ in path:
                r = act.attempt(v)
                if r is None:
                    return
                if not r:                                   # failed: re-choose for the time left
                    left = D - act.time
                    path = (self._choose(chip, act.state, goal, left) if left > 0
                            else plan(chip, act.state, goal, "health_time", True))
                    break
            else:
                return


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
        _copy_rules(proxy, chip)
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


class _KnownExpShape:
    """Factory for a mean-health planning proxy whose planned step success is p ** k (Experiment 219)."""
    @staticmethod
    def make(chip, k):
        from medaroute.shapes import ShapeChip

        class _P(ShapeChip):
            def step_prob(self, u, v, true=True):
                return max(ShapeChip.step_prob(self, u, v, False), 0.0) ** k
        proxy = _P(chip.health, chip.shapes, walls=chip.walls)
        proxy.unit_speed = chip.unit_speed
        _copy_rules(proxy, chip)
        return proxy


for _k, _sfx in ((0.7, "07"), (1.5, "15")):
    def _plan(self, chip, start, goal, budget, _k=_k):
        return plan(_KnownExpShape.make(chip, _k), start, goal, self.cost, self.reshapes)
    register(type(f"HVKnownMeanK{_sfx}", (_ShapePlanner,),
                  {"name": f"hv-known-mean-k{_sfx}", "cost": "health_time", "uses_health": True, "reshapes": True,
                   "plan": _plan,
                   "citation": f"ours planning with p ** {_k:g} on mean-health chips, the true move model of "
                               f"V-*-m{_sfx} (Experiment 219)"}))


# ---------------------------------------------------------------- usage-spreading (Experiment 67)
class _HVWear(Router):
    """Our router plus a penalty on electrodes it has already actuated often on this chip: step cost
    x (1 + lam x mean usage under the footprint / scale), scale = 50 actuation steps ("abs") or the most-used
    electrode's usage so far ("rel", penalty at most lam). The router counts its own actuation time per
    electrode (the executor does not tell it); usage resets with each chip. Not a reference router."""
    cost, uses_health, reshapes = "health_time", True, True
    lam, norm = 1.0, "abs"

    def reset(self, track, chip_id):
        self._use = None

    def route(self, chip, start, goal, act):
        from medabench.api import step_duration as _sd
        if getattr(self, "_use", None) is None or self._use.shape != (chip.H, chip.W):
            self._use = np.zeros((chip.H, chip.W))
        scale = 50.0 if self.norm == "abs" else max(float(self._use.max()), 1.0)
        c = np.pad(self._use / scale, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        tabs = [(c[h:, w:] - c[:-h, w:] - c[h:, :-w] + c[:-h, :-w]) / (h * w) for h, w in chip.shapes]
        path = plan(chip, start, goal, self.cost, self.reshapes,
                    extra=lambda v: 1.0 + self.lam * tabs[v[2]][v[0], v[1]])
        if path is None:
            return
        for v, _, _ in path:
            while True:
                u = act.state
                r = act.attempt(v)
                if r is None:
                    return
                ys, xs = chip.footprint(v if v[2] != u[2] else u)
                self._use[ys, xs] += _sd(chip.shapes, u, v, chip.unit_speed)
                if r:
                    break


for _lam in (0.25, 1.0, 4.0):
    register(type(f"HVWear{str(_lam).replace('.', '_')}", (_HVWear,),
                  {"name": f"hv-wear-{_lam:g}", "lam": _lam,
                   "citation": f"ours with a usage-spreading penalty, lambda {_lam:g} (Experiment 67)"}))
    register(type(f"HVWearRel{str(_lam).replace('.', '_')}", (_HVWear,),
                  {"name": f"hv-wear-rel-{_lam:g}", "lam": _lam, "norm": "rel",
                   "citation": f"ours with a relative usage-spreading penalty, lambda {_lam:g} (Experiment 67)"}))


# ---------------------------------------------------------------- catch-up rule (Experiment 79)
@register
class HVCatchUp(Router):
    """Our router with one deadline rule: before each step, if the expected time of the rest of the current route
    exceeds the time left to the deadline (the public v1.0 rule), re-plan the rest with the time-only cost
    (fastest route, ignoring retries) once. A cheap stand-in for the deadline-aware DP. Not a reference router."""
    name = "hv-catchup"
    citation = "ours with a catch-up rule near the deadline (Experiment 79)"
    uses_health, reshapes = True, True
    slack = 1.5

    def route(self, chip, start, goal, act):
        ref = plan(chip, start, goal, "time", True)
        if ref is None:
            return
        D = int(np.ceil(self.slack * sum(d for _, d, _ in ref)))
        path = plan(chip, start, goal, "health_time", True)
        if path is None:
            return
        switched, k = False, 0
        while k < len(path):
            if not switched:
                rest = sum(d / max(p, 1e-3) for _, d, p in path[k:])
                if rest > D - act.time:
                    fast = plan(chip, act.state, goal, "time", True)
                    if fast:
                        path, k, switched = fast, 0, True
                        continue
            v = path[k][0]
            r = act.attempt(v)
            if r is None:
                return
            if r:
                k += 1


@register
class DeadlineDPMidpoint(DeadlineDP):
    """deadline-dp planning on the bin-midpoint health estimate of a b-bit sensor (Experiment 80, after Exp 49)."""
    name = "deadline-dp-mid"
    citation = "deadline-aware DP on a bin-midpoint health estimate (Experiment 80)"

    def route(self, chip, start, goal, act):
        b = chip.sensor_bits
        if b:
            from .api import ChipView as _CV
            r = chip.health
            est = np.where(r < 1.0, r + 0.5 / 2 ** b, 1.0)
            proxy = FrontierChip(est, chip.shapes, walls=chip.walls, bits=0)
            proxy.unit_speed = chip.unit_speed
            _copy_rules(proxy, chip)
            chip = _CV(proxy)
        return super().route(chip, start, goal, act)


# ---------------------------------------------------------------- self-calibrating sensing (Experiments 147-148)
@register
class HVCalibrated(Router):
    """Our router with an online correction of a constant sensor offset. It plans on the reading r shifted by d
    (clipped to [0, 1]; d = 0 at the start of every task) and, every `every` move attempts, re-estimates d as the
    value on a grid in [-0.5, 0.5] that makes the attempts seen so far in this task most likely (Bernoulli
    likelihood of each outcome under the step probability the shifted map predicted when the move was tried), then
    re-plans from where the droplet is if d changed. Not a published router."""
    name = "hv-calibrated"
    citation = "ours with an online sensor-offset estimate from move outcomes (Experiment 147)"
    uses_health, reshapes = True, True
    grid = np.round(np.arange(-0.5, 0.501, 0.05), 2)
    every = 8
    per_chip = False             # True: keep the attempts (and d) across the tasks of a chip (Experiment 148)
    plan_cost = "health_time"    # the planner's step cost; "health" with reshapes False is health-aware A* (Exp 157)
    window = 2000                # per chip: only the most recent attempts count (health drifts as the chip wears)

    def reset(self, track, chip_id):
        self._ll = None
        self._d = 0.0
        self._n = 0

    def _proxy(self, chip, d):
        est = np.clip(chip.health + d, 0.0, 1.0)
        px = FrontierChip(est, chip.shapes, walls=chip.walls, bits=0)
        px.unit_speed = chip.unit_speed
        _copy_rules(px, chip)
        return px

    def route(self, chip, start, goal, act):
        proxies = {d: self._proxy(chip, d) for d in self.grid}
        if not self.per_chip or getattr(self, "_ll", None) is None:
            self._ll, self._d, self._n = [], 0.0, 0
        d = self._d
        while act.state != goal:
            path = plan(proxies[d], act.state, goal, self.plan_cost, self.reshapes)
            if path is None:
                break
            changed = False
            for v, _, _ in path:
                while True:
                    u = act.state
                    p = np.clip([proxies[g].step_prob(u, v) for g in self.grid], 1e-3, 1 - 1e-3)
                    r = act.attempt(v)
                    if r is None:
                        self._d = d
                        return
                    self._ll.append(np.log(p) if r else np.log(1 - p))
                    if self.per_chip and len(self._ll) > self.window:
                        self._ll = self._ll[-self.window:]
                    self._n += 1
                    if self._n % self.every == 0:
                        nd = float(self.grid[int(np.argmax(np.sum(self._ll, axis=0)))])
                        if nd != d:
                            d, changed = nd, True
                    if r:
                        break
                if changed:
                    break
        self._d = d


@register
class HVCalibratedChip(HVCalibrated):
    """hv-calibrated with the offset estimate carried across the tasks of a chip (Experiment 148)."""
    name = "hv-calibrated-chip"
    citation = "ours with a per-chip online sensor-offset estimate (Experiment 148)"
    per_chip = True


@register
class HealthAStarCalibratedChip(HVCalibratedChip):
    """Health-aware A* (fixed shape, step cost 1 / p) with the same per-chip sensor-offset estimate (Experiment 157)."""
    name = "health-astar-calibrated-chip"
    citation = "health-aware A* with a per-chip online sensor-offset estimate (Experiment 157)"
    reshapes = False
    plan_cost = "health"


@register
class HVKnownOffset(_ShapePlanner):
    """Ours told the sensor's true offset: plans on the reading + 0.25, the bias of the -bm25 tracks. An upper bound
    for self-calibration there, not a usable router (Experiment 225)."""
    name = "hv-known-offset-p25"
    citation = "ours planning on the reading + 0.25, the true sensor offset of the -bm25 tracks (Experiment 225)"
    cost, uses_health, reshapes = "health_time", True, True

    def plan(self, chip, start, goal, budget):
        proxy = FrontierChip(np.clip(chip.health + 0.25, 0.0, 1.0), chip.shapes, walls=chip.walls, bits=0)
        proxy.unit_speed = chip.unit_speed
        _copy_rules(proxy, chip)
        return plan(proxy, start, goal, self.cost, self.reshapes)


class _PowProxy(FrontierChip):
    """A planning proxy whose step probability is the frontier model's raised to k (Experiment 179)."""
    k = 1.0

    def step_prob(self, u, v, true=True):
        p = max(self._step_prob(u, v, True), 0.0)
        return p ** self.k if self.k != 1.0 else p


@register
class HVCalibrated2(HVCalibratedChip):
    """hv-calibrated-chip with a second parameter: the move model's exponent k. Planning and the likelihood use
    p(d) ** k, p(d) the frontier probability on the reading shifted by d; (d, k) is the grid point that makes the
    recent attempts most likely (per chip, window 500, every 8 attempts). Not a published router (Experiment 179)."""
    name = "hv-calibrated2"
    citation = "ours with a per-chip online estimate of a sensor offset and a move-model exponent (Experiment 179)"
    window = 500
    kgrid = np.array([0.5, 0.7, 1.0, 1.4, 2.0])

    def reset(self, track, chip_id):
        super().reset(track, chip_id)
        self._k = 1.0

    def _pow(self, chip, d, k):
        est = np.clip(chip.health + d, 0.0, 1.0)
        px = _PowProxy(est, chip.shapes, walls=chip.walls, bits=0)
        px.k = k
        px.unit_speed = chip.unit_speed
        _copy_rules(px, chip)
        return px

    def route(self, chip, start, goal, act):
        proxies = {d: self._proxy(chip, d) for d in self.grid}
        if getattr(self, "_ll", None) is None:
            self._ll, self._d, self._n, self._k = [], 0.0, 0, 1.0
        d, k = self._d, getattr(self, "_k", 1.0)
        nk = len(self.kgrid)
        while act.state != goal:
            path = plan(self._pow(chip, d, k), act.state, goal, self.plan_cost, self.reshapes)
            if path is None:
                break
            changed = False
            for v, _, _ in path:
                while True:
                    u = act.state
                    p = np.clip([proxies[g].step_prob(u, v) for g in self.grid], 0.0, 1.0)
                    P = np.clip(p[:, None] ** self.kgrid[None, :], 1e-3, 1 - 1e-3).ravel()
                    r = act.attempt(v)
                    if r is None:
                        self._d, self._k = d, k
                        return
                    self._ll.append(np.log(P) if r else np.log(1 - P))
                    if len(self._ll) > self.window:
                        self._ll = self._ll[-self.window:]
                    self._n += 1
                    if self._n % self.every == 0:
                        j = int(np.argmax(np.sum(self._ll, axis=0)))
                        nd, nkv = float(self.grid[j // nk]), float(self.kgrid[j % nk])
                        if (nd, nkv) != (d, k):
                            d, k, changed = nd, nkv, True
                    if r:
                        break
                if changed:
                    break
        self._d, self._k = d, k


for _k, _sfx in ((0.7, "07"), (1.5, "15")):                     # Experiment 179: told the true exponent
    register(type(f"HVKnownK{_sfx}", (HVCalibrated2,),
                  {"name": f"hv-known-k{_sfx}", "grid": np.array([0.0]), "kgrid": np.array([_k]),
                   "citation": f"ours planning with p ** {_k:g}, the true move model of L-elfar-m{_sfx} (Exp 179)"}))


for _w, _e in ((500, 8), (8000, 8), (2000, 32), (2000, 2)):     # Experiment 158: sensitivity to the settings
    register(type(f"HVCalibratedChipW{_w}E{_e}", (HVCalibratedChip,),
                  {"name": f"hv-calibrated-chip-w{_w}-e{_e}", "window": _w, "every": _e,
                   "citation": f"hv-calibrated-chip with window {_w} and update every {_e} attempts (Experiment 158)"}))


# ---------------------------------------------------------------- failure-aware routing (Experiment 159)
@register
class HVFailAware(Router):
    """Our router that stops trusting the sensor where moves keep failing. When the same move has failed n times
    in a row and the planned success probability p makes that unlikely ((1 - p)^n < 0.01, n >= 3), the electrodes the
    move would add are marked dead in its own copy of the health map and it re-plans from where the droplet is.
    The marks last for the task. Not a published router."""
    name = "hv-failaware"
    citation = "ours with failure-driven marking of electrodes the sensor misses (Experiment 159)"
    uses_health, reshapes = True, True
    alpha, min_fails = 0.01, 3

    def route(self, chip, start, goal, act):
        est = chip.health.astype(float)
        while act.state != goal:
            px = FrontierChip(est, chip.shapes, walls=chip.walls, bits=0)
            px.unit_speed = chip.unit_speed
            _copy_rules(px, chip)
            path = plan(px, act.state, goal, "health_time", True)
            if path is None:
                return
            marked = False
            for v, _, p in path:
                fails = 0
                while True:
                    u = act.state
                    r = act.attempt(v)
                    if r is None:
                        return
                    if r:
                        break
                    fails += 1
                    if fails >= self.min_fails and (1 - max(p, 1e-6)) ** fails < self.alpha:
                        new = np.zeros(est.shape, bool)
                        new[chip.footprint(v)] = True
                        new[chip.footprint(u)] = False
                        est[new] = 0.0
                        marked = True
                        break
                if marked:
                    break


@register
class HVDefectPosterior(Router):
    """Our router with a per-electrode belief that an electrode is a defect the sensor misses (Experiment 160).
    Each electrode starts with prior probability `prior` of being dead whatever it reads. After every attempt, the
    electrodes the move adds (its frontier F, readings r) are updated by Bayes' rule, one electrode at a time with
    the others assumed as read: success has probability mean(r over F), or that mean without e if e is dead. The
    planner uses r x P(alive), and re-plans from where the droplet is once an electrode of a failing move is more
    likely dead than alive. Not a published router."""
    name = "hv-defect-posterior"
    citation = "ours with a per-electrode Bayesian belief in sensor-missed defects (Experiment 160)"
    uses_health, reshapes = True, True
    prior = 0.02

    per_chip = False             # True: keep the belief across the tasks of a chip (Experiment 161)

    def reset(self, track, chip_id):
        self._lo = None

    def route(self, chip, start, goal, act):
        r = chip.health.astype(float)
        if self.per_chip and getattr(self, "_lo", None) is not None and self._lo.shape == r.shape:
            lo = self._lo
        else:
            lo = np.full(r.shape, np.log(self.prior / (1 - self.prior)))      # log-odds of "dead"
            self._lo = lo
        while act.state != goal:
            alive = 1.0 / (1.0 + np.exp(lo))
            px = FrontierChip(r * alive, chip.shapes, walls=chip.walls, bits=0)
            px.unit_speed = chip.unit_speed
            _copy_rules(px, chip)
            path = plan(px, act.state, goal, "health_time", True)
            if path is None:
                return
            failed = False
            for v, _, _ in path:
                while True:
                    u = act.state
                    res = act.attempt(v)
                    if res is None:
                        return
                    F = np.zeros(r.shape, bool)
                    F[chip.footprint(v)] = True
                    F[chip.footprint(u)] = False
                    if F.any():
                        rf = r[F]
                        n, tot = len(rf), rf.sum()
                        p_alive = np.clip(tot / n, 1e-4, 1 - 1e-4)
                        p_dead = np.clip((tot - rf) / n, 1e-4, 1 - 1e-4)
                        if res:
                            lo[F] += np.log(p_dead / p_alive)
                        else:
                            lo[F] += np.log((1 - p_dead) / (1 - p_alive))
                        lo[F] = np.clip(lo[F], -20, 20)
                    if res:
                        break
                    if F.any() and (1.0 / (1.0 + np.exp(lo[F]))).min() < 0.5:   # re-plan once a suspect is likely dead
                        failed = True
                        break
                if failed:
                    break


@register
class HVDefectPosteriorChip(HVDefectPosterior):
    """hv-defect-posterior with the belief kept across the tasks of a chip (Experiment 161)."""
    name = "hv-defect-posterior-chip"
    citation = "ours with a per-chip Bayesian belief in sensor-missed defects (Experiment 161)"
    per_chip = True


# ---------------------------------------------------------------- a wrong speed model (Experiment 298)
def _true_duration(chip, u, v):
    for nxt, dur, _ in chip.transitions(u, reshape=True):
        if nxt == v:
            return dur
    raise ValueError(f"no move from {u} to {v}")


class _AssumedSpeed(_ShapePlanner):
    """Plans with Shiro et al.'s v1.0 speed rule (no extra steps per move, reshape at 1 x) whatever the chip's real
    rule is; the executor is told each step's real duration."""

    def plan(self, chip, start, goal, budget):
        real = getattr(chip, "_chip", chip)          # a ChipView plans on the chip's own transitions
        keep = {a: vars(real)[a] for a in ("move_overhead", "reshape_mult") if a in vars(real)}
        real.move_overhead, real.reshape_mult = 0, 1
        try:
            path = plan(chip, start, goal, self.cost, self.reshapes)
        finally:
            for a in ("move_overhead", "reshape_mult"):
                if a in keep:
                    setattr(real, a, keep[a])
                else:
                    delattr(real, a)
        if not path:
            return path
        out, u = [], start
        for v, _, p in path:
            out.append((v, _true_duration(chip, u, v), p))
            u = v
        return out


@register
class HVReshapingV1Speed(_AssumedSpeed):
    name = "hv-reshaping-v1speed"
    citation = "ours planning with the v1.0 speed rule on a chip whose real rule differs (Experiment 298)"
    cost, uses_health, reshapes = "health_time", True, True


@register
class Shiro2022V1Speed(_AssumedSpeed):
    name = "shiro2022-v1speed"
    citation = "Shiro 2022 planning with the v1.0 speed rule on a chip whose real rule differs (Experiment 298)"
    cost, uses_health, reshapes = "time", False, True


# ---------------------------------------------------------------- learning the speed rule on the chip (Experiment 300)
@register
class HVReshapingSpeedCal(_ShapePlanner):
    """Ours, starting from Shiro et al.'s v1.0 speed rule and correcting it from the time each attempt takes: the
    extra steps per move from a move's measured time, the reshape multiplier from a reshape's. It reads only the
    actuator's clock (act.time), never the chip's rule; estimates are kept per chip across tasks."""
    name = "hv-reshaping-speedcal"
    citation = "ours with the speed rule learnt from measured move times (Experiment 300)"
    cost, uses_health, reshapes = "health_time", True, True

    def reset(self, track, chip_id):
        self.est = {"move_overhead": 0, "reshape_mult": 1}

    def _plan(self, chip, start, goal):
        real = getattr(chip, "_chip", chip)
        keep = {a: vars(real)[a] for a in self.est if a in vars(real)}
        for a, v in self.est.items():
            setattr(real, a, v)
        try:
            return plan(chip, start, goal, self.cost, self.reshapes)
        finally:
            for a in self.est:
                if a in keep:
                    setattr(real, a, keep[a])
                else:
                    delattr(real, a)

    def plan(self, chip, start, goal, budget):
        if not hasattr(self, "est"):
            self.reset("", 0)
        return self._plan(chip, start, goal)

    def route(self, chip, start, goal, act):
        from .api import step_duration
        if not hasattr(self, "est"):
            self.reset("", 0)
        cur, path, i = start, self._plan(chip, start, goal), 0
        while path and cur != goal:
            v = path[i][0]
            t0 = act.time
            r = act.attempt(v)
            if r is None:
                return
            seen = act.time - t0
            base = step_duration(chip.shapes, cur, v, chip.unit_speed, chip.diag_sum, chip.reshape_one)
            changed = False
            if cur[2] == v[2] or chip.reshape_one or chip.unit_speed:
                if seen - base != self.est["move_overhead"]:
                    self.est["move_overhead"], changed = seen - base, True
            else:
                o = self.est["move_overhead"]
                m = max(1, round((seen - o) / max(chip.shapes[v[2]])))
                if m != self.est["reshape_mult"]:
                    self.est["reshape_mult"], changed = m, True
            if r:
                cur, i = v, i + 1
            if changed or i >= len(path):
                path, i = (self._plan(chip, cur, goal) if cur != goal else None), 0
