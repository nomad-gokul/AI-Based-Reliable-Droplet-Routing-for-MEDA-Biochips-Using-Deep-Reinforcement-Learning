"""Built-in routers. Each is the exact optimum of its own step cost, found with
A* over (position, shape) states (medaroute/shapes.py)."""
from __future__ import annotations

from medaroute.shapes import plan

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
