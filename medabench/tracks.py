"""Benchmark tracks: how each chip and task is generated, from fixed seeds.

The generators reproduce the repository's experiments exactly, so the built-in
routers' benchmark scores equal the published experiment results:

  blockage-*  Experiment 10 (single droplet, blockage sweep, seed offset 0)
  lifetime-*  Experiment 11 (one chip wears out over 1,000 back-to-back tasks)

Every generated task is fingerprinted in medabench/tasks/<track>.json, and the
scorer refuses to run if a generator no longer reproduces those fingerprints.
"""
from __future__ import annotations

import hashlib
import math
from dataclasses import dataclass, field

import numpy as np

from medaroute.shapes import ShapeChip, FrontierChip, elfar_degradation, shape_library, plan

VOLUME = 12                       # droplet covers 12 electrodes: 3x4, 4x3, 2x6, 6x2
SIZE = 30                         # 30 x 30 chip
SLACK = 1.5                       # deadline = 1.5 x least possible time (health ignored)
NO_DEADLINE = 10.0                # "delivered eventually" budget


def shapes_and_base():
    shapes = shape_library(VOLUME)
    return shapes, shapes.index((3, 4))


@dataclass(frozen=True)
class Track:
    name: str
    kind: str                     # "single" or "lifetime"
    description: str
    mode: str = "soft"            # single: soft (blocked electrodes have health 0) / hard (walls)
    model: str = "mean"           # move success: "mean" health under droplet / "elfar" frontier set
    levels: tuple = ()            # single: blocked fraction per level
    n: int = 300                  # single: tasks per level
    chips: tuple = ()             # lifetime: chip ids
    tasks: int = 1000             # lifetime: tasks per chip
    quick: dict = field(default_factory=dict)


_SOFT = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
_HARD = (0.02, 0.04, 0.06, 0.08, 0.1, 0.12, 0.15, 0.2)
_CHIPS = tuple(range(2, 12))

TRACKS = {t.name: t for t in [
    Track("blockage-soft", "single", "Single droplet, blocked electrodes have health 0 but may be covered; "
          "move succeeds with the mean health under the droplet.", "soft", "mean", _SOFT,
          quick={"n": 30}),
    Track("blockage-hard", "single", "Single droplet, blocked electrodes are walls and good ones are partly "
          "worn; mean-health move model.", "hard", "mean", _HARD, quick={"n": 30}),
    Track("blockage-soft-elfar", "single", "As blockage-soft, with Elfar et al.'s frontier-set move model and "
          "a 3-bit health sensor.", "soft", "elfar", _SOFT, quick={"n": 30}),
    Track("blockage-hard-elfar", "single", "As blockage-hard, with Elfar et al.'s frontier-set move model and "
          "a 3-bit health sensor.", "hard", "elfar", _HARD, quick={"n": 30}),
    Track("lifetime", "lifetime", "One chip runs 1,000 back-to-back tasks between 6 fixed sites and wears "
          "with use (half the electrodes degradable, decay factor 0.6-1.0 per 50 actuations).",
          model="simple", chips=_CHIPS, tasks=1000, quick={"chips": (2, 3), "tasks": 200}),
    Track("lifetime-elfar", "lifetime", "As lifetime, with Elfar et al.'s degradation D = tau^(n/c), "
          "frontier-set moves and a 3-bit health sensor.", model="elfar", chips=_CHIPS, tasks=1000,
          quick={"chips": (2, 3), "tasks": 200}),
]}


def get_track(name):
    try:
        return TRACKS[name]
    except KeyError:
        raise KeyError(f"unknown track {name!r}; available: {', '.join(TRACKS)}") from None


def _digest(*parts):
    h = hashlib.sha256()
    for p in parts:
        h.update(np.ascontiguousarray(p).tobytes() if isinstance(p, np.ndarray) else repr(p).encode())
    return h.hexdigest()[:16]


# ------------------------------------------------------------------ single droplet
def single_seed(level_index, i):
    return 3_000_000 + 10_000 * level_index + i


def make_single(track: Track, level_index: int, i: int):
    """One task of a blockage track: (chip, start, goal, deadline budget, delivery budget, seed, fingerprint)."""
    shapes, base = shapes_and_base()
    b = track.levels[level_index]
    seed = single_seed(level_index, i)
    size = SIZE
    rng = np.random.default_rng(seed)
    blocked = rng.random((size, size)) < b
    if track.mode == "hard":
        degr = rng.random((size, size)) < 0.5
        decay = np.where(degr, rng.uniform(0.6, 1.0, (size, size)), 1.0)
        health = np.where(blocked, 0.0, decay ** rng.integers(0, 16, (size, size)))
    else:
        health = np.where(blocked, 0.0, 1.0)
    hh, ww = shapes[base]
    while True:
        s = tuple(int(v) for v in rng.integers(0, size - max(hh, ww), 2))
        g = tuple(int(v) for v in rng.integers(0, size - max(hh, ww), 2))
        if max(abs(s[0] - g[0]), abs(s[1] - g[1])) >= 6:
            break
    if track.mode == "hard":                     # start and goal electrodes are usable
        for (y, x) in (s, g):
            blocked[y:y + hh, x:x + ww] = False
            health[y:y + hh, x:x + ww] = np.maximum(health[y:y + hh, x:x + ww], 0.5)
    Chip = FrontierChip if track.model == "elfar" else ShapeChip
    chip = Chip(health, shapes, walls=blocked if track.mode == "hard" else None)
    start, goal = (*s, base), (*g, base)
    ref = plan(chip, start, goal, "time", True)  # least possible time, health ignored
    T = sum(d for _, d, _ in ref) if ref else 1
    budgets = (math.ceil(SLACK * T), math.ceil(NO_DEADLINE * T))
    fp = _digest(health, blocked if track.mode == "hard" else 0, start, goal, budgets)
    return chip, start, goal, budgets, seed, fp


# ------------------------------------------------------------------ lifetime
THRESH = 50                                       # actuations per decay event (simple model)


class WearingChip:
    """A chip that wears with use (Experiment 11)."""

    def __init__(self, seed, size, shapes, model):
        rng = np.random.default_rng(seed)
        self.model = model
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

    def fingerprint(self):
        parts = [self.decay] + ([self.tau, self.c] if self.model == "elfar" else [])
        return _digest(*parts)


def make_ports(rng, size, hh, ww, n=6, sep=8):
    ports = []
    while len(ports) < n:
        q = (int(rng.integers(0, size - hh + 1)), int(rng.integers(0, size - ww + 1)))
        if all(max(abs(q[0] - r[0]), abs(q[1] - r[1])) >= sep for r in ports):
            ports.append(q)
    return ports


def make_lifetime(track: Track, chip_id: int, tasks: int | None = None):
    """A wearing chip, its 6 sites, the task order and the executor's random numbers."""
    shapes, base = shapes_and_base()
    tasks = tasks or track.tasks
    rng = np.random.default_rng(10_000 + chip_id)
    W = WearingChip(20_000 + chip_id, SIZE, shapes, track.model)
    ports = make_ports(rng, SIZE, *shapes[base])
    order = [tuple(int(k) for k in rng.choice(len(ports), 2, replace=False)) for _ in range(track.tasks)]
    exec_rng = np.random.default_rng(30_000 + chip_id)
    fp = _digest(W.fingerprint(), ports, order)
    return W, ports, order[:tasks], base, exec_rng, fp
