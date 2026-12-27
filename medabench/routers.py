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
