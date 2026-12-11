"""MEDA routing benchmark.

One place to compare droplet routers for MEDA biochips on the same chips,
tasks and metrics. A router is a class with a `plan` method (or a `route`
method for routers that act online); register it, then score it on any track.
Multi-droplet routers subclass MultiRouter (medabench/multi.py).

    python -m medabench.score --router my-router --track blockage-soft

See docs/benchmark.md.
"""
from .api import Router, RouteResult, ChipView, Actuator, run_task
from .registry import register, get_router, available_routers
from . import routers as _builtin_routers  # noqa: F401  (registers the built-in routers)
from .multi import MultiRouter, MultiActuator, run_multi
from . import learned as _learned_routers  # noqa: F401  (registers elfar2023 and liang2021)
from .tracks import TRACKS, get_track

__all__ = ["Router", "RouteResult", "ChipView", "Actuator", "run_task", "MultiRouter", "MultiActuator", "run_multi",
           "register", "get_router", "available_routers", "TRACKS", "get_track"]
