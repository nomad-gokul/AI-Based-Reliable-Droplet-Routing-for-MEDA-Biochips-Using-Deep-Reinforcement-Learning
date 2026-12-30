"""Several droplets on one chip: the common executor and the multi-droplet routers.

Droplets move on a common clock. Each time step the executor first finishes the
attempts that are due (in droplet order, drawing one random number each from the
task's stream), then asks the router which droplets start a step. A step takes
its shape-dependent duration and succeeds with the true success probability.

Two droplets must keep at least one free electrode between them (the fluidic
constraint of Keszocze et al., ASP-DAC 2017), or they merge. The executor checks
every step a router starts against the other droplets' footprints and the
footprints they are moving into; a step that would merge two droplets fails the
task on the spot. Waiting, re-planning and the order between droplets are the
router's job.
"""
from __future__ import annotations

import numpy as np

from medaroute import multi as _m
from medaroute.shapes import plan

from .api import ChipView, step_duration, legal_step
from .registry import register


def _rects_close(shapes, a, b, gap=1):
    (ay, ax, sa), (by, bx, sb) = a, b
    ah, aw = shapes[sa]
    bh, bw = shapes[sb]
    return not (ay + ah + gap <= by or by + bh + gap <= ay or ax + aw + gap <= bx or bx + bw + gap <= ax)


class MultiActuator:
    """Runs the droplets' steps on the real chip, the same for every router."""

    def __init__(self, true_chip, starts, budget, rng, wear=None):
        self._chip, self._rng, self._wear = true_chip, rng, wear      # wear(u, v, duration): Experiment 167
        self.k, self.budget, self.time = len(starts), budget, 0
        self.pos = list(starts)
        self._active = [None] * self.k          # (target, finish time, true probability)
        self.reshapes, self.attempts, self.merged = 0, 0, False

    def target(self, i):
        """The state droplet i is moving into, or None if it is idle."""
        return self._active[i][0] if self._active[i] else None

    def busy(self, i):
        return self._active[i] is not None

    def others(self, i):
        """Footprints droplet i must keep clear of: the other droplets' current
        states and the states they are moving into."""
        out = []
        for j in range(self.k):
            if j != i:
                out.append(self.pos[j])
                if self._active[j]:
                    out.append(self._active[j][0])
        return out

    def safe(self, i, v):
        return not any(_rects_close(self._chip.shapes, v, o) for o in self.others(i))

    def start(self, i, v):
        """Start droplet i's step to v now. Returns False if the droplet is busy.
        A step that would merge two droplets fails the task."""
        if self._active[i] is not None or self.merged:
            return False
        u, chip = self.pos[i], self._chip
        if not (legal_step(chip.shapes, u, v) and chip.valid(v)):
            raise ValueError(f"illegal step {u} -> {v} for droplet {i}")
        if not self.safe(i, v):
            self.merged = True
            return False
        dur = step_duration(chip.shapes, u, v, getattr(chip, "unit_speed", False), getattr(chip, "diag_sum", False),
                            getattr(chip, "reshape_one", False))
        self._active[i] = (v, self.time + dur, chip.step_prob(u, v), u, dur)
        self.attempts += 1
        return True

    def _finish_due(self):
        for i in range(self.k):
            a = self._active[i]
            if a is not None and a[1] <= self.time:
                self._active[i] = None
                if self._wear is not None:
                    self._wear(a[3], a[0], a[4])
                if self._rng.random() < a[2]:
                    self.reshapes += a[0][2] != self.pos[i][2]
                    self.pos[i] = a[0]


class MultiRouter:
    """Base class for a router that moves several droplets at once.

    `begin` is called once per run with the start and goal states; `step` is
    called every time step and starts droplets with `act.start(i, next_state)`.
    The router reads where the droplets are from `act.pos`, `act.busy(i)` and
    `act.target(i)`, and may check `act.safe(i, v)` before starting a step.
    """

    name: str = ""
    citation: str = ""
    uses_health: bool = False
    reshapes: bool = False
    kind = "multi"

    def reset(self, track: str, task_id: int) -> None:
        """Called once per task, before its runs (deadline and delivery budgets)."""

    def begin(self, chip: ChipView, starts, goals, budget: int) -> None:
        raise NotImplementedError

    def step(self, chip: ChipView, act: MultiActuator, t: int) -> None:
        raise NotImplementedError


def run_multi(router, true_chip, starts, goals, budget, rng, wear=None):
    """Score one multi-droplet task. Returns (every droplet delivered, time,
    reshapes, merged). wear(u, v, duration), if given, is called after every attempt (Experiment 167)."""
    act = MultiActuator(true_chip, starts, budget, rng, wear)
    view = ChipView(true_chip)
    router.begin(view, list(starts), list(goals), budget)
    goals = list(goals)
    for t in range(budget):
        act.time = t
        act._finish_due()
        router.step(view, act, t)
        if act.merged:
            return False, t, act.reshapes, True
        if act.pos == goals:
            return True, t, act.reshapes, False
    return False, budget, act.reshapes, False


# ------------------------------------------------------------------ built-in routers
class _Sequential(MultiRouter):
    """Prioritised planning (Experiment 12): routes are planned one droplet after
    another, longest first; later droplets pay extra near earlier routes. A
    droplet whose next step would come too close waits, and after 6 time steps of
    waiting re-plans with the other droplets as obstacles."""

    cost, wait_replan, near = "unit", _m.WAIT_REPLAN, _m.NEAR

    def begin(self, chip, starts, goals, budget):
        k = len(starts)
        self.S, self.G = starts, goals
        self.order = sorted(range(k), key=lambda i: -max(abs(starts[i][0] - goals[i][0]),
                                                         abs(starts[i][1] - goals[i][1])))
        self.paths, reserved = [None] * k, np.zeros((chip.H, chip.W), bool)
        for i in self.order:
            tab = _m.overlap_table(chip, reserved)
            self.paths[i] = plan(chip, starts[i], goals[i], self.cost, self.reshapes,
                                 extra=lambda v, tab=tab: 1.0 + self.near * tab[v[2]][v[0], v[1]]) or []
            reserved |= _m.zone_mask(chip, [starts[i]] + [v for v, _, _ in self.paths[i]])
        self.idx, self.waited, self.at = [0] * k, [0] * k, list(starts)

    def _avoid(self, chip, i, others):
        tab = _m.overlap_table(chip, _m.zone_mask(chip, others))
        return plan(chip, self.at[i], self.G[i], self.cost, self.reshapes,
                    extra=lambda v, tab=tab: 1e6 if tab[v[2]][v[0], v[1]] else 1.0)

    def step(self, chip, act, t):
        for i in self.order:
            if act.busy(i):
                continue
            if act.pos[i] != self.at[i]:            # the last step succeeded
                self.at[i] = act.pos[i]
                self.idx[i] += 1
            if self.at[i] == self.G[i]:
                continue
            others = act.others(i)
            if self.idx[i] >= len(self.paths[i]):
                self.paths[i], self.idx[i] = self._avoid(chip, i, others) or [], 0
                continue
            v = self.paths[i][self.idx[i]][0]
            if not act.safe(i, v):
                self.waited[i] += 1
                if self.waited[i] >= self.wait_replan:
                    self.waited[i] = 0
                    new = self._avoid(chip, i, others)
                    if new:
                        self.paths[i], self.idx[i] = new, 0
                continue
            self.waited[i] = 0
            act.start(i, v)


@register
class SeqHealthAStar(_Sequential):
    name = "seq-health-astar"
    citation = "health-aware A* (fixed shape), prioritised planning as in Experiment 12"
    cost, uses_health, reshapes = "health", True, False


@register
class SeqShiro2022(_Sequential):
    name = "seq-shiro2022"
    citation = "Shiro et al., IEEE Access 2022 (velocity-aware), prioritised planning as in Experiment 12"
    cost, uses_health, reshapes = "time", False, True


@register
class SeqHVReshaping(_Sequential):
    name = "seq-hv-reshaping"
    citation = "health- and velocity-aware reshaping (this repository), prioritised planning (Experiment 12)"
    cost, uses_health, reshapes = "health_time", True, True


@register
class JointHVReshaping(MultiRouter):
    """Joint planning (Experiment 13): Conflict-Based Search in space and time
    (Sharon et al., AIJ 2015) for all droplets with the health- and velocity-aware
    step cost, executed with an action dependency graph (Hoenig et al., RA-L 2019)
    so the planned order survives failed moves. All droplets are re-planned
    jointly from where they are when none could start a step for 12 time steps.
    If no joint plan is found, the droplets are routed sequentially."""

    name = "joint-hv-reshaping"
    citation = "joint CBS + action dependency graph with health- and velocity-aware reshaping (this repository, Experiment 13)"
    cost, uses_health, reshapes = "health_time", True, True
    stall, max_replans = 12, 8

    def reset(self, track, task_id):
        self._cache = None

    max_nodes = 120

    def _cbs(self, chip, S, G):
        return _m.cbs(chip, S, G, self.cost, self.reshapes, max_nodes=self.max_nodes,
                      fallback_exp=getattr(self, "fallback_exp", 100_000),
                      max_orders=getattr(self, "max_orders", None),
                      rotations=getattr(self, "rotations", False))[0]

    def begin(self, chip, starts, goals, budget):
        key = (tuple(starts), tuple(goals))
        if getattr(self, "_cache", None) is None or self._cache[0] != key:
            self._cache = (key, self._cbs(chip, starts, goals))     # same plan for both budgets of a task
        paths = self._cache[1]
        self.G, self.fallback = goals, None
        if paths is None:
            self.fallback = SeqHVReshaping()
            self.fallback.begin(chip, starts, goals, budget)
            return
        self.moves, self.deps = _m._build(chip, starts, paths)
        k = len(starts)
        self.done, self.cur, self.at = [0] * k, [None] * k, list(starts)
        self.idle, self.replans = 0, 0

    def _over(self, i, sid):
        kind, a = sid
        if kind == "m":
            return self.done[i] > a
        return self.done[i] > a + 1 or (self.cur[i] is not None and self.cur[i] == a + 1)

    def step(self, chip, act, t):
        if self.fallback is not None:
            return self.fallback.step(chip, act, t)
        k = len(self.G)
        for i in range(k):                            # attempts that just finished
            if self.cur[i] is not None and not act.busy(i):
                if act.pos[i] != self.at[i]:
                    self.at[i] = act.pos[i]
                    self.done[i] += 1
                self.cur[i] = None
        if (self.idle >= self.stall and self.replans < self.max_replans
                and not any(act.busy(i) for i in range(k))):
            new = self._cbs(chip, list(act.pos), self.G)
            self.replans += 1
            if new is not None:
                self.moves, self.deps = _m._build(chip, list(act.pos), new)
                self.done, self.idle, self.at = [0] * k, 0, list(act.pos)
        started = False
        for i in range(k):
            if act.busy(i) or self.done[i] >= len(self.moves[i]):
                continue
            b = self.done[i]
            v = self.moves[i][b][1]
            if not act.safe(i, v):
                continue
            release = self.idle >= 30 + self.stall
            if release or all(self._over(i2, sid) for i2, sid in self.deps[i][b]):
                if act.start(i, v):
                    self.cur[i] = b
                    started = True
        self.idle = 0 if (started or any(act.busy(i) for i in range(k))) else self.idle + 1


# ------------------------------------------------------------------ deadline-aware plan choice (Experiment 61)
def _plan_on_time(chip, S, paths, D):
    """Exact probability that every droplet's move sequence of a joint plan ends within D time steps
    (each failed step retried, planned waits added as fixed delay; droplets' dice independent)."""
    tot = 1.0
    for j, steps in enumerate(paths):
        wait = sum(t1 - t0 for u, v, t0, t1 in steps if u == v)
        dist = np.zeros(D + 1)
        dist[0] = 1.0
        for u, v, t0, t1 in steps:
            if u == v:
                continue
            d, p = step_duration(chip.shapes, u, v, getattr(chip, "unit_speed", False), getattr(chip, "diag_sum", False),
                                 getattr(chip, "reshape_one", False)), chip.step_prob(u, v)
            new, kk, w = np.zeros(D + 1), 1, p
            while kk * d <= D and w > 1e-12:
                new[kk * d:] += w * dist[:D + 1 - kk * d]
                kk += 1
                w *= 1 - p
            dist = new
        left = int(D - wait)
        tot *= float(dist[:left + 1].sum()) if left >= 0 else 0.0
    return tot


@register
class JointOnTime(JointHVReshaping):
    """Joint planning that chooses its plan for the deadline: candidates are the CBS plan and prioritised
    space-time plans in every droplet order (all with the health- and velocity-aware step cost); it keeps the
    one with the highest exact probability that every droplet arrives by the deadline, which it computes
    from the public v1.0 rule (2 x the least time of the slowest droplet). Execution and re-planning as in
    joint-hv-reshaping."""

    name = "joint-on-time"
    citation = "joint planning with deadline-aware plan choice (this repository, Experiment 61)"
    slack = 2.0

    costs = ("health_time",)

    def _candidates(self, chip, S, G):
        import itertools
        k = len(S)
        cands = []
        for cost in self.costs:
            paths, _, _ = _m.cbs(chip, S, G, cost, self.reshapes, max_nodes=self.max_nodes)
            if paths is not None:
                cands.append(paths)
            ctgs = [_m.cost_to_go(chip, G[i], cost, self.reshapes) for i in range(k)]
            if k <= 3:
                orders = list(itertools.permutations(range(k)))
            else:                       # longest first, its rotations, and shortest first (k! is too many)
                first = sorted(range(k), key=lambda i: -ctgs[i][0].get(S[i], 0))
                orders = [first[r:] + first[:r] for r in range(k)] + [first[::-1]]
            for order in orders:
                ps, cons = [None] * k, []
                for i in order:
                    st, _ = _m.low_level(chip, S[i], G[i], cost, self.reshapes, cons, ctgs[i], max_exp=100_000)
                    if st is None:
                        break
                    ps[i] = st
                    cons = cons + _m._segments(chip, S[i], st)
                else:
                    cands.append(ps)
        return cands

    def _cbs(self, chip, S, G):
        import math
        k = len(S)
        T = max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True) or []) for j in range(k))
        D = math.ceil(self.slack * max(T, 1))
        cands = self._candidates(chip, S, G)
        if not cands:
            return None
        self.last_choice = [_plan_on_time(chip, S, c, D) for c in cands]
        return cands[int(np.argmax(self.last_choice))]


@register
class JointOnTimeRollout(JointOnTime):
    """joint-on-time, but the best few candidate plans (by exact value) are compared by simulating their
    execution on the sensed model with the router's own random numbers (Experiment 65), so the choice also
    sees delays from the planned order between droplets."""

    name = "joint-on-time-rollout"
    citation = "joint planning, plan chosen by simulated on-time execution (this repository, Experiment 65)"
    top, rollouts = 3, 8

    def begin(self, chip, starts, goals, budget):
        key = (tuple(starts), tuple(goals))
        if getattr(self, "_cache", None) is None or self._cache[0] != key:
            self._choose(chip, starts, goals, budget)
        super().begin(chip, starts, goals, budget)

    def _choose(self, chip, S, G, budget):
        import itertools
        import math
        k = len(S)
        T = max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True) or []) for j in range(k))
        D = math.ceil(self.slack * max(T, 1))
        cands = []
        paths, _, _ = _m.cbs(chip, S, G, self.cost, self.reshapes)
        if paths is not None:
            cands.append(paths)
        ctgs = [_m.cost_to_go(chip, G[i], self.cost, self.reshapes) for i in range(k)]
        orders = list(itertools.permutations(range(k))) if k <= 3 else []
        for order in orders:
            ps, cons = [None] * k, []
            for i in order:
                st, _ = _m.low_level(chip, S[i], G[i], self.cost, self.reshapes, cons, ctgs[i], max_exp=100_000)
                if st is None:
                    break
                ps[i] = st
                cons = cons + _m._segments(chip, S[i], st)
            else:
                cands.append(ps)
        key = (tuple(S), tuple(G))
        if not cands:
            self._cache = (key, None)
            return
        vals = [_plan_on_time(chip, S, c, D) for c in cands]
        best = sorted(range(len(cands)), key=lambda c: -vals[c])[: self.top]
        rng = np.random.default_rng(12345)
        sim = chip._chip if hasattr(chip, "_chip") else chip
        scores = []
        for c in best:
            self._cache = (key, cands[c])
            ok = 0
            for _ in range(self.rollouts):
                r = JointHVReshaping.__new__(JointHVReshaping)
                r._cache = (key, cands[c])
                done, t, _, _ = run_multi(r, sim, S, G, min(budget, D), rng)
                ok += done and t <= D
            scores.append(ok + vals[c])               # exact value breaks ties
        self._cache = (key, cands[best[int(np.argmax(scores))]])


@register
class JointOnTimeWide(JointOnTime):
    """joint-on-time with candidates built under three step costs (expected time, time, health) (Experiment 71)."""

    name = "joint-on-time-wide"
    citation = "joint planning, plan chosen for the deadline from plans under three step costs (Experiment 71)"
    costs = ("health_time", "time", "health")


@register
class JointOnTimeReplan(JointOnTime):
    """joint-on-time that also re-plans (with the same deadline-aware choice, for the time left) once a droplet
    has waited `wait` time steps for the planned order while no droplet is moving (Experiment 76)."""

    name = "joint-on-time-replan"
    citation = "joint planning, plan chosen for the deadline, re-planned after waits (Experiment 76)"
    wait = 3

    def begin(self, chip, starts, goals, budget):
        import math
        k = len(starts)
        T = max(sum(d for _, d, _ in plan(chip, starts[j], goals[j], "time", True) or []) for j in range(k))
        self.D0 = math.ceil(self.slack * max(T, 1))
        self.t_now, self.waits = 0, [0] * k
        super().begin(chip, starts, goals, budget)

    def _cbs(self, chip, S, G):
        import math
        if getattr(self, "t_now", 0) == 0:
            return super()._cbs(chip, S, G)
        D = max(self.D0 - self.t_now, 1)
        cands = self._candidates(chip, S, G)
        if not cands:
            return None
        vals = [_plan_on_time(chip, S, c, D) for c in cands]
        return cands[int(np.argmax(vals))]

    def step(self, chip, act, t):
        self.t_now = t
        if self.fallback is None:
            k = len(self.G)
            for i in range(k):
                waiting = (not act.busy(i) and self.done[i] < len(self.moves[i]) and act.pos[i] != self.G[i])
                self.waits[i] = self.waits[i] + 1 if waiting else 0
            if (max(self.waits) >= self.wait and self.replans < self.max_replans
                    and not any(act.busy(i) for i in range(k))):
                new = self._cbs(chip, list(act.pos), self.G)
                self.replans += 1
                self.waits = [0] * k
                if new is not None:
                    self.moves, self.deps = _m._build(chip, list(act.pos), new)
                    self.done, self.idle, self.at = [0] * k, 0, list(act.pos)
        return super().step(chip, act, t)


@register
class JointFixedShape(JointHVReshaping):
    """Joint planning with the droplets' shape fixed (CBS + ADG, health- and velocity-aware cost, no reshapes):
    the ablation that isolates reshaping inside joint planning (Experiment 82). Not a reference router."""

    name = "joint-fixed-shape"
    citation = "joint planning without reshaping (ablation, Experiment 82)"
    reshapes = False


@register
class JointTimeOnly(JointHVReshaping):
    """Joint planning with reshaping but the time-only step cost (health ignored when planning): the ablation that
    isolates health inside joint planning (Experiment 83). Not a reference router."""

    name = "joint-time-only"
    citation = "joint planning, health ignored (ablation, Experiment 83)"
    cost, uses_health = "time", False


@register
class JointHealthOnly(JointHVReshaping):
    """Joint planning with reshaping and the health-only step cost 1 / p (speed ignored): the ablation that isolates
    shape-dependent speed inside joint planning (Experiment 84). Not a reference router."""

    name = "joint-health-only"
    citation = "joint planning, speed ignored (ablation, Experiment 84)"
    cost = "health"


def _parked(chip, states):
    """The chip with the electrodes next to the parked droplets added to its walls (one free electrode between
    droplets, as the actuator's safety rule)."""
    from medaroute.shapes import ShapeChip
    c = chip._chip if isinstance(chip, ChipView) else chip
    walls = _m.zone_mask(c, states) | (c.walls if c.walls is not None else False)
    return ShapeChip(chip.health if isinstance(chip, ChipView) else c.h, c.shapes, walls=walls)


def _serial_plan(chip, S, G):
    """Droplets one at a time, the others parked at their starts or goals (Experiment 93): timed paths in the format
    of CBS, or None when no order works. Tried longest droplet first."""
    import itertools
    k = len(S)
    first = sorted(range(k), key=lambda i: -max(abs(S[i][0] - G[i][0]), abs(S[i][1] - G[i][1])))
    for order in [tuple(first)] + [o for o in itertools.permutations(range(k)) if o != tuple(first)]:
        paths, t, ok = [[] for _ in range(k)], 0, True
        for n, j in enumerate(order):
            others = [G[o] for o in order[:n]] + [S[o] for o in order[n + 1:]]
            c2 = _parked(chip, others)
            p = plan(c2, S[j], G[j], "health_time", True) if c2.valid(S[j]) and c2.valid(G[j]) else None
            if not p:
                ok = False
                break
            u = S[j]
            for v, d, _ in p:
                paths[j].append((u, v, t, t + d))
                u, t = v, t + d
        if ok:
            return paths, order
    return None


@register
class JointOnTimeSerial(JointOnTime):
    """joint-on-time that, when CBS finds no joint plan, moves the droplets one at a time with the others parked
    (Experiment 93) instead of falling back to sequential routing. Not a reference router."""

    name = "joint-on-time-serial"
    citation = "joint-on-time with a one-at-a-time fallback (Experiment 93)"

    def _cbs(self, chip, S, G):
        self._order = None
        paths = super()._cbs(chip, S, G)
        if paths is not None:
            return paths
        res = _serial_plan(chip, S, G)
        if res is None:
            return None
        self._order = res[1]
        return res[0]

    def begin(self, chip, starts, goals, budget):
        key = (tuple(starts), tuple(goals))
        if getattr(self, "_cache", None) is None or self._cache[0] != key:
            self._cache = (key, self._cbs(chip, starts, goals))
            self._cache_order = self._order
        super().begin(chip, starts, goals, budget)
        order = self._cache_order
        if self.fallback is None and order is not None:     # each droplet waits until the one before has arrived
            for prev, j in zip(order, order[1:]):
                last = len(self.moves[prev]) - 1
                for b in range(len(self.moves[j])):
                    self.deps[j][b].append((prev, ("m", last)))

    def step(self, chip, act, t):
        if self.fallback is None and self._cache_order is not None:
            self.idle = 0                                    # the plan is serial: never re-plan it jointly
        return super().step(chip, act, t)


register(type("JointPrioritisedST", (JointHVReshaping,), dict(          # Experiment 280
    name="joint-prioritised-st", max_nodes=0,
    citation="prioritised planning in space and time over droplet orders, executed with the action dependency graph "
             "(joint planning with no CBS nodes; Experiment 280)")))
for _c, _lab in (("time", "least time (Shiro et al.'s cost)"), ("health", "min expected cycles")):   # Experiment 283
    register(type(f"JointPrioritisedST_{_c}", (JointHVReshaping,), dict(
        name=f"joint-prioritised-st-{_c}", max_nodes=0, cost=_c,
        citation=f"prioritised planning in space and time over droplet orders with the {_lab} step cost, reshaping "
                 "allowed (Experiment 283)")))
register(type("JointPrioritisedSTRot", (JointHVReshaping,), dict(       # Experiment 288
    name="joint-prioritised-st-rot", max_nodes=0, rotations=True,
    citation="prioritised planning in space and time over k + 1 droplet orders (rotations and the reverse), executed "
             "with the action dependency graph (Experiment 288)")))
register(type("JointPrioritisedST1", (JointHVReshaping,), dict(         # Experiment 282
    name="joint-prioritised-st-1order", max_nodes=0, max_orders=1,
    citation="prioritised planning in space and time, longest task first only (no order search), "
             "executed with the action dependency graph (Experiment 282)")))
for _e in (5_000, 20_000):          # Experiment 278: a cheaper prioritised fallback
    register(type(f"JointNodes5Fb{_e // 1000}k", (JointHVReshaping,), dict(
        name=f"joint-hv-nodes-5-fb{_e // 1000}k", max_nodes=5, fallback_exp=_e,
        citation=f"joint planning, CBS limit 5, fallback searches capped at {_e:,} expansions (Experiment 278)")))
for _n in (5, 20):
    register(type(f"JointNodes{_n}", (JointHVReshaping,), dict(
        name=f"joint-hv-nodes-{_n}", max_nodes=_n,
        citation=f"joint planning with a CBS limit of {_n} nodes (Experiment 94; not a reference router)")))


@register
class JointOnTimeFast(JointOnTime):
    """joint-on-time with a CBS limit of 5 nodes (Experiments 94-98): the fast setting of the deadline-aware
    joint planner. Not a reference router."""

    name = "joint-on-time-fast"
    citation = "joint planning with deadline-aware plan choice, CBS limit 5 (Experiment 98)"
    max_nodes = 5


def _midpoint_proxy(chip):
    """A planning copy of the chip with each b-bit reading r < 1 replaced by r + 1 / 2^(b+1), the mean of its
    sensor bin (as hv-reshaping-mid, Experiment 49); None when the sensor is exact."""
    from medaroute.shapes import FrontierChip
    b = getattr(chip, "sensor_bits", None)
    if not b:
        return None
    r = chip.health
    proxy = FrontierChip(np.where(r < 1.0, r + 0.5 / 2 ** b, 1.0), chip.shapes, walls=chip.walls, bits=0)
    proxy.unit_speed = getattr(chip, "unit_speed", False)
    return proxy


@register
class JointNodes5Midpoint(JointHVReshaping):
    """Joint planning with a 5-node CBS limit, planning on the bin-midpoint health estimate of a b-bit sensor
    (Experiment 108). Not a reference router."""

    name = "joint-hv-nodes-5-mid"
    citation = "joint planning, CBS limit 5, bin-midpoint health estimate (Experiment 108)"
    max_nodes = 5

    def _cbs(self, chip, S, G):
        proxy = _midpoint_proxy(chip)
        return super()._cbs(proxy if proxy is not None else chip, S, G)


@register
class JointOnTimeFastMidpoint(JointOnTimeFast):
    """joint-on-time-fast planning (and computing on-time values) on the bin-midpoint estimate of a b-bit sensor
    (Experiment 113). Not a reference router."""

    name = "joint-on-time-fast-mid"
    citation = "joint-on-time-fast on a bin-midpoint health estimate (Experiment 113)"

    def _cbs(self, chip, S, G):
        proxy = _midpoint_proxy(chip)
        return super()._cbs(proxy if proxy is not None else chip, S, G)


@register
class JointOnTimeFastCalibrated(JointOnTimeFast):
    """joint-on-time-fast planning on the sensed health shifted by one chip-wide offset d, estimated from the
    outcomes of every droplet's move attempts as hv-calibrated-chip does (Experiment 171): each attempt's outcome
    log-likelihood is stored for every offset on the grid as predicted when it started, and every 8 attempts d is
    set to the most likely offset over the last 2,000. The estimate is kept across reset() (one router object per
    chip); create a new router for a new chip. Not a reference router."""

    name = "joint-on-time-fast-calibrated"
    citation = "joint-on-time-fast with a per-chip sensor-offset estimate from move outcomes (Experiment 171)"
    grid = np.round(np.arange(-0.5, 0.501, 0.05), 2)
    every, window = 8, 2000

    def _proxy(self, chip, d):
        from medaroute.shapes import FrontierChip
        px = FrontierChip(np.clip(chip.health + d, 0.0, 1.0), chip.shapes, walls=chip.walls, bits=0)
        px.unit_speed = getattr(chip, "unit_speed", False)
        return px

    def _cbs(self, chip, S, G):
        return super()._cbs(self._proxy(chip, getattr(self, "_d", 0.0)), S, G)

    def begin(self, chip, starts, goals, budget):
        if not hasattr(self, "_ll"):
            self._ll, self._d, self._n = [], 0.0, 0
        self._px = {g: self._proxy(chip, g) for g in self.grid}
        self._pend = [None] * len(starts)
        super().begin(chip, starts, goals, budget)

    def step(self, chip, act, t):
        for i, pd in enumerate(self._pend):                 # attempts that finished since the last step
            if pd is not None and not act.busy(i):
                v, lp, lq = pd
                self._ll.append(lp if act.pos[i] == v else lq)
                self._ll = self._ll[-self.window:]
                self._pend[i] = None
                self._n += 1
                if self._n % self.every == 0:
                    self._d = float(self.grid[int(np.argmax(np.sum(self._ll, axis=0)))])
        before = list(act.pos)
        super().step(chip, act, t)
        for i in range(len(self._pend)):                     # attempts that started in this step
            if self._pend[i] is None and act.busy(i):
                u, v = before[i], act.target(i)
                p = np.clip([self._px[g].step_prob(u, v) for g in self.grid], 1e-3, 1 - 1e-3)
                self._pend[i] = (v, np.log(p), np.log(1 - p))
