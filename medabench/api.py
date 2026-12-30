"""The router interface every benchmark entry implements."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from medaroute.shapes import FrontierChip


@dataclass
class RouteResult:
    success: bool       # the droplet reached the goal within the budget
    time: int           # time steps used (the budget if it failed on time)
    reshapes: int = 0   # shape changes made on the way


class ChipView:
    """What a controller can know about the chip: the layout, the droplet
    shapes, which electrodes are walls, the *sensed* health and the move model
    on sensed health. True degradation parameters are hidden.

    With the mean-health model the sensor is exact (sensed = true health);
    with Elfar et al.'s frontier-set model it is a 3-bit health sensor.
    """

    def __init__(self, chip):
        self._chip = chip

    # layout ------------------------------------------------------------------
    @property
    def H(self):
        return self._chip.H

    @property
    def W(self):
        return self._chip.W

    @property
    def shapes(self):
        return self._chip.shapes

    @property
    def walls(self):
        return self._chip.walls

    @property
    def unit_speed(self):
        return getattr(self._chip, "unit_speed", False)

    @property
    def diag_sum(self):
        return getattr(self._chip, "diag_sum", False)

    @property
    def reshape_one(self):
        return getattr(self._chip, "reshape_one", False)

    @property
    def move_overhead(self):                     # Exps 290-291
        return getattr(self._chip, "move_overhead", 0)

    @property
    def reshape_mult(self):
        return getattr(self._chip, "reshape_mult", 1)

    @property
    def sensor_bits(self):
        """Bits of the health sensor (frontier model), or None where the router sees exact health."""
        return self._chip.bits if isinstance(self._chip, FrontierChip) and self._chip.bits else None

    @property
    def health(self):
        """Sensed health, H x W in [0, 1]."""
        c = self._chip
        return (c.obs if isinstance(c, FrontierChip) else c.h).copy()

    # move model on sensed health ---------------------------------------------
    def valid(self, st):
        return self._chip.valid(st)

    def footprint(self, st):
        return self._chip.footprint(st)

    def step_prob(self, u, v, true=False):
        return self._chip.step_prob(u, v, true=False)

    def transitions(self, st, reshape=True):
        return self._chip.transitions(st, reshape)


def step_duration(shapes, u, v, unit=False, diag_sum=False, reshape_one=False, overhead=0, reshape_mult=1):
    """Time steps a move or reshape takes (shape-dependent speed, Shiro et al. 2022; unit=True: 1). overhead and
    reshape_mult follow medaroute.shapes.ShapeChip (Exps 290-291); before Experiment 299 the executors ignored them."""
    (y, x, s), (y2, x2, s2) = u, v
    if s != s2:
        return (1 if (unit or reshape_one) else reshape_mult * max(shapes[s2])) + overhead
    if unit:
        return 1 + overhead
    h, w = shapes[s]
    dy, dx = y2 - y, x2 - x
    return (w if dy == 0 else h if dx == 0 else (h + w if diag_sum else max(h, w))) + overhead


def chip_step_duration(chip, u, v):
    """step_duration with every move rule of the chip (or ChipView) applied."""
    return step_duration(chip.shapes, u, v, getattr(chip, "unit_speed", False), getattr(chip, "diag_sum", False),
                         getattr(chip, "reshape_one", False), getattr(chip, "move_overhead", 0),
                         getattr(chip, "reshape_mult", 1))


def legal_step(shapes, u, v):
    """One step: every edge of the droplet's rectangle moves by at most one electrode."""
    (y, x, s), (y2, x2, s2) = u, v
    h, w = shapes[s]
    h2, w2 = shapes[s2]
    return (u != v and abs(y2 - y) <= 1 and abs(x2 - x) <= 1
            and abs((y2 + h2) - (y + h)) <= 1 and abs((x2 + w2) - (x + w)) <= 1)


class Actuator:
    """Runs moves on the real chip for a router. Each attempt costs its duration
    and succeeds with the *true* success probability; a failed attempt leaves the
    droplet where it was. The budget is enforced here, the same for every router."""

    def __init__(self, true_chip, start, budget, rng, wear=None):
        self._chip, self._rng, self._wear = true_chip, rng, wear
        self.state, self.time, self.budget, self.reshapes = start, 0, budget, 0

    @property
    def time_left(self):
        return self.budget - self.time

    def attempt(self, v):
        """Try one step to state v. Returns True (moved), False (failed, retry
        allowed) or None (the budget does not cover this step; the run is over)."""
        cur, chip = self.state, self._chip
        if not (legal_step(chip.shapes, cur, v) and chip.valid(v)):
            raise ValueError(f"illegal step {cur} -> {v}")
        if getattr(chip, "reshape_anchor", False) and cur[2] != v[2]:
            (h, w), (h2, w2) = chip.shapes[cur[2]], chip.shapes[v[2]]
            if abs((v[0] + h2 / 2) - (cur[0] + h / 2)) > 0.5 or abs((v[1] + w2 / 2) - (cur[1] + w / 2)) > 0.5:
                raise ValueError(f"reshape {cur} -> {v} moves the droplet (anchored reshapes, Exp 192)")
        dur = chip_step_duration(chip, cur, v)          # all move rules (Experiment 299)
        p = chip.step_prob(cur, v)
        if self.time + dur > self.budget:
            self.time = self.budget
            return None
        self.time += dur
        if self._wear is not None:
            self._wear(cur, v, dur)
        if self._rng.random() < p:
            self.reshapes += v[2] != cur[2]
            self.state = v
            return True
        return False


class Router:
    """Base class for a benchmark router.

    Offline routers override `plan`; the default `route` then executes the plan,
    retrying a failed move until it succeeds or the budget runs out. Online
    routers (for example a learned policy that reacts to failures) override
    `route` and drive the droplet with `act.attempt(next_state)`.

    Routers only see a ChipView (sensed health, never the true degradation).
    States are (y, x, s): the droplet's top-left electrode and an index into
    `chip.shapes` ((h, w) pairs of the same volume).
    """

    name: str = ""
    citation: str = ""          # who proposed it; "" for textbook methods
    uses_health: bool = False
    reshapes: bool = False
    kind = "single"             # moves one droplet; see medabench.multi for several

    def reset(self, track: str, chip_id: int) -> None:
        """Called once per chip (lifetime tracks: before its task sequence)."""

    def plan(self, chip: ChipView, start, goal, budget: int):
        """Return a list of (next_state, duration, sensed_probability) steps from
        start to goal, or None if no route is found."""
        raise NotImplementedError

    def route(self, chip: ChipView, start, goal, act: Actuator) -> None:
        path = self.plan(chip, start, goal, act.budget)
        if path is None:
            return
        for v, _, _ in path:
            while True:
                r = act.attempt(v)
                if r is None:
                    return
                if r:
                    break


def run_task(router, true_chip, start, goal, budget, rng, wear=None) -> RouteResult:
    """Score one routing task: the same executor and random numbers for every router."""
    act = Actuator(true_chip, start, budget, rng, wear)
    router.route(ChipView(true_chip), start, goal, act)
    ok = act.state == goal
    return RouteResult(bool(ok), int(act.time), int(act.reshapes))
