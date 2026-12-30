"""Benchmark tracks: how each chip and task is generated, from fixed seeds.

The generators reproduce the repository's experiments exactly, so the built-in
routers' benchmark scores equal the published experiment results:

  blockage-*      Experiment 10 (single droplet, blockage sweep, seed offset 0)
  lifetime-*      Experiment 11 (one chip wears out over 1,000 back-to-back tasks)
  multi-droplet   Experiments 12 and 13 (2 or 3 droplets at once on a blockage chip)
  bioassay-*      Experiment 14 (published bioassays run again and again on one chip)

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


def shapes_and_base(aspect=3.0, volume=VOLUME):
    """The droplet's shape library and the index of its start shape (the squarest h <= w shape:
    3x4 for 12 electrodes). aspect 3 allows 2x6 and 6x2 (Experiments 10-14); aspect 2 is Elfar
    et al.'s 2:1 limit (v1.0). Other volumes: Experiment 54."""
    shapes = shape_library(volume, max_aspect=aspect)
    base = min((i for i, (h, w) in enumerate(shapes) if h <= w), key=lambda i: shapes[i][1] / shapes[i][0])
    return shapes, base


@dataclass(frozen=True)
class Track:
    name: str
    kind: str                     # "single", "lifetime", "multi" or "bioassay"
    description: str
    mode: str = "soft"            # single: soft (blocked electrodes have health 0) / hard (walls)
    model: str = "mean"           # move success: "mean" health under droplet / "elfar" frontier set
    levels: tuple = ()            # single: blocked fraction per level
    n: int = 300                  # single: tasks per level
    chips: tuple = ()             # lifetime: chip ids
    tasks: int = 1000             # lifetime: tasks per chip
    droplets: tuple = ()          # multi: droplets per task
    assay: str = ""               # bioassay: which bioassay
    runs: int = 0                 # bioassay: runs per chip
    aspect: float = 3.0           # largest droplet aspect ratio (3: Exps 10-14; 2: Elfar's limit, v1.0)
    bits: int = 3                 # frontier model: bits of the health sensor (0 = exact health)
    seed_offset: int = 0          # single droplet: 0 = the frozen test tasks; others give fresh task sets
    size: int = SIZE              # single droplet: chip width and height
    unit_speed: bool = False      # True: every move takes one time step (no shape-dependent speed)
    slack: float = SLACK          # bioassay: time limit of a run = slack x its ideal time
    volume: int = VOLUME          # single droplet: electrodes the droplet covers (Experiment 54)
    noise: float = 0.0            # frontier model: sensor noise, N(0, noise) per electrode and reading (Experiment 55)
    wear_scale: float = 1.0       # lifetime, frontier model: Elfar's c multiplied by this (smaller = faster wear, Exp 103)
    tau: tuple = (0.5, 0.7)       # lifetime, frontier model: range of Elfar's tau (smaller = deeper wear, Exp 104)
    bias: float = 0.0             # frontier model: sensor bias added to every reading (Experiment 146)
    bias_sd: float = 0.0          # lifetime, frontier model: plus a fixed per-electrode offset N(0, bias_sd) (Exp 150)
    bias_drift: float = 0.0       # lifetime, frontier model: the offset changes by this much after every job (Exp 152)
    width: int = 0                # single droplet, lifetime, walled multi, bioassay: chip width (0 = square, width = size; Experiment 182)
    reshape_anchor: bool = False  # single droplet, lifetime: a reshape keeps the centre within half a cell (Exp 192)
    reshape_one: bool = False     # single droplet, lifetime: a reshape takes one step (Shiro et al.'s text; Exp 191)
    reshape_mult: int = 1         # single droplet: a reshape takes reshape_mult x the new shape's longer side (Exp 290)
    move_overhead: int = 0        # single droplet: extra time steps on every move and reshape (Exp 291)
    diag_sum: bool = False        # single droplet, lifetime, bioassay: a diagonal move takes h + w steps (Shiro et al.; Exp 190)
    move_exp: float = 1.0         # both models: true step success is p ** move_exp (model mismatch, Exp 175)
    bias_step: tuple = ()         # lifetime, frontier model: (job, change): the offset jumps by change after that job (Exp 173)
    scale: float = 1.0            # lifetime, frontier model: sensor gain, every reading multiplied by this (Exp 156)
    cluster: int = 1              # single droplet and walled multi: dead electrodes in aligned c x c blocks, same density (Exps 210, 214)
    hidden_known: bool = False    # the same hidden defects, but the sensor reads them (an oracle board; Exp 218)
    hidden: float = 0.0           # single droplet, frontier model: share of electrodes with a defect the sensor misses (Exp 159)
    assay_size: int = 0           # bioassay: chip side (0 = ASSAY_SIZE, 24, for every frozen bioassay track; Exp 138)
    routable_only: bool = False   # multi, walls: redraw a task until every droplet's goal is reachable (Exp 115)
    quick: dict = field(default_factory=dict)

    @property
    def router_kind(self):
        """Which routers a track scores: multi-droplet tracks need multi-droplet routers."""
        return "multi" if self.kind == "multi" else "single"


_SOFT = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
_HARD = (0.02, 0.04, 0.06, 0.08, 0.1, 0.12, 0.15, 0.2)
_CHIPS = tuple(range(2, 12))
_MULTI = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8)
_ASSAY_CHIPS = (0, 1, 2, 3, 4)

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
    Track("multi-droplet", "multi", "2 or 3 droplets at once on a blockage chip (blocked electrodes have "
          "health 0); droplets must keep one free electrode between them. A task succeeds when every droplet "
          "is delivered.", "soft", "mean", _MULTI, n=200, droplets=(2, 3), quick={"n": 10}),
    Track("bioassay-invitro", "bioassay", "Multiplexed in-vitro diagnostics (4 samples x 4 reagents, UCR "
          "MFSimStatic) run 60 times on one 24x24 chip that wears with use (Elfar et al. model).",
          model="elfar", chips=_ASSAY_CHIPS, assay="invitro", runs=60, quick={"chips": (0,), "runs": 5}),
    Track("bioassay-protein", "bioassay", "Protein (Bradford) assay with serial dilution (UCR MFSimStatic) "
          "run 60 times on one 24x24 chip that wears with use (Elfar et al. model).",
          model="elfar", chips=_ASSAY_CHIPS, assay="protein", runs=60, quick={"chips": (0,), "runs": 3}),
    Track("bioassay-pcr", "bioassay", "PCR mixing tree (UCR MFSimStatic) run 150 times on one 24x24 chip "
          "that wears with use (Elfar et al. model).",
          model="elfar", chips=_ASSAY_CHIPS, assay="pcr", runs=150, quick={"chips": (0,), "runs": 20}),
]}


def _two_to_one(t, name):
    """The same tasks and chips as track t, with Elfar et al.'s 2:1 shape limit
    (droplet shapes 3x4 and 4x3 only); the deadline is recomputed with that library."""
    from dataclasses import replace
    return replace(t, name=name, aspect=2.0,
                   description=t.description + " Droplet shapes limited to 2:1 (3x4, 4x3), Elfar et al. TCAD 2022.")


def _sensor(t, name, bits):
    """Track t with a health sensor of `bits` bits (0 = the router sees the exact health)."""
    from dataclasses import replace
    what = "exact health" if bits == 0 else f"a {bits}-bit health sensor"
    return replace(t, name=name, bits=bits, description=t.description + f" Routers see {what} (Experiment 37).")


for _old, _new in [("blockage-soft", "V-soft"), ("blockage-hard", "V-hard"),
                   ("blockage-soft-elfar", "V-soft-elfar"), ("blockage-hard-elfar", "V-hard-elfar"),
                   ("bioassay-invitro", "A-invitro"), ("bioassay-protein", "A-protein"),
                   ("bioassay-pcr", "A-pcr"), ("lifetime", "L-simple"), ("lifetime-elfar", "L-elfar"),
                   ("multi-droplet", "M-2to1")]:
    TRACKS[_new] = _two_to_one(TRACKS[_old], _new)


def _fresh(t, name, offset):
    """Track t with a fresh task set drawn from the same generator (Experiment 41: is the ranking a
    property of the frozen tasks or of the routers?). Not part of the scored benchmark."""
    from dataclasses import replace
    return replace(t, name=name, seed_offset=offset, description=t.description + f" Fresh task set (seed offset {offset}).")


for _base in ("V-soft", "V-hard"):
    for _j in (1, 2):
        TRACKS[f"{_base}-alt{_j}"] = _fresh(TRACKS[_base], f"{_base}-alt{_j}", 1_000_000 * _j)

def _sized(t, name, size):
    """Track t on a size x size chip (Experiment 45: does the ranking depend on chip size?)."""
    from dataclasses import replace
    return replace(t, name=name, size=size, description=t.description + f" Chip {size} x {size}.")


for _base in ("V-soft", "V-hard"):
    for _n in (20, 45):
        TRACKS[f"{_base}-s{_n}"] = _sized(TRACKS[_base], f"{_base}-s{_n}", _n)
    for _n in (60, 90):                          # Experiment 127
        TRACKS[f"{_base}-s{_n}"] = _sized(TRACKS[_base], f"{_base}-s{_n}", _n)
for _base in ("V-soft-elfar", "V-hard-elfar"):    # Experiment 146: a biased health sensor
    for _b, _sfx in ((0.25, "bp25"), (-0.25, "bm25")):
        from dataclasses import replace as _rp
        TRACKS[f"{_base}-{_sfx}"] = _rp(TRACKS[_base], name=f"{_base}-{_sfx}", bias=_b,
                                             description=TRACKS[_base].description + f" The health sensor reads "
                                             f"{_b:+g} off (before rounding to 3 bits).")
for _base in ("V-soft-elfar", "V-hard-elfar"):    # Experiment 159: defects the sensor misses
    for _f, _sfx in ((0.01, "h01"), (0.03, "h03")):
        from dataclasses import replace as _rp
        TRACKS[f"{_base}-{_sfx}"] = _rp(TRACKS[_base], name=f"{_base}-{_sfx}", hidden=_f,
                                        description=TRACKS[_base].description + f" {_f:.0%} of the working electrodes "
                                        "are dead but still read as before (Experiment 159).")
for _base in ("V-soft-elfar", "V-hard-elfar"):    # Experiment 140
    TRACKS[f"{_base}-s60"] = _sized(TRACKS[_base], f"{_base}-s60", 60)
    TRACKS[f"{_base}-s60-bm25"] = _rp(TRACKS[f"{_base}-s60"], name=f"{_base}-s60-bm25", bias=-0.25,
                                           description=TRACKS[f"{_base}-s60"].description + " The health sensor "
                                           "reads 0.25 low (Experiment 165).")

def _unit(t, name):
    """Track t with unit speed: every move and reshape takes one time step (Experiment 46: does the
    reshaping gain depend on Shiro et al.'s shape-dependent speed model?)."""
    from dataclasses import replace
    return replace(t, name=name, unit_speed=True, description=t.description + " Unit speed (no shape-dependent speed).")


for _base in ("V-soft", "V-hard", "V-hard-elfar"):
    TRACKS[f"{_base}-unit"] = _unit(TRACKS[_base], f"{_base}-unit")

def _slack(t, name, slack):
    """Bioassay track t with another run deadline (Experiment 47: which deadline makes track A discriminate?)."""
    from dataclasses import replace
    return replace(t, name=name, slack=slack, description=t.description + f" Run deadline {slack:g} x the ideal time.")


def _volume(t, name, volume):
    """Track t with another droplet volume (Experiment 54: does the ranking depend on droplet size?)."""
    from dataclasses import replace
    return replace(t, name=name, volume=volume, description=t.description + f" Droplet of {volume} electrodes.")


for _base in ("V-soft", "V-hard"):
    for _v in (6, 20, 24):
        TRACKS[f"{_base}-v{_v}"] = _volume(TRACKS[_base], f"{_base}-v{_v}", _v)

for _base in ("A-pcr", "A-invitro", "A-protein"):
    for _s in (2.0, 3.0):
        TRACKS[f"{_base}-{_s:g}x"] = _slack(TRACKS[_base], f"{_base}-{_s:g}x", _s)

for _base in ("V-hard-elfar", "L-elfar"):
    for _b, _sfx in ((0, "exact"), (1, "b1"), (2, "b2")):
        TRACKS[f"{_base}-{_sfx}"] = _sensor(TRACKS[_base], f"{_base}-{_sfx}", _b)

def _noisy(t, name, noise):
    """Track t with a noisy health sensor (Experiment 55: is the ranking robust to sensing error?)."""
    from dataclasses import replace
    return replace(t, name=name, noise=noise, description=t.description + f" Sensor noise sigma {noise:g}.")


for _base in ("V-hard-elfar", "L-elfar"):
    for _sg in (0.05, 0.1, 0.2):
        TRACKS[f"{_base}-n{int(round(100 * _sg)):02d}"] = _noisy(TRACKS[_base], f"{_base}-n{int(round(100 * _sg)):02d}", _sg)

from dataclasses import replace as _replace
TRACKS["M-k4"] = _replace(TRACKS["multi-droplet"], name="M-k4", droplets=(4,), levels=(0.3, 0.4, 0.5), n=100,
                          description=TRACKS["multi-droplet"].description + " Four droplets (Experiment 63).")

for _base, _runs in (("A-pcr", 30), ("A-invitro", 10), ("A-protein", 10)):
    TRACKS[f"{_base}-c20"] = _replace(TRACKS[_base], name=f"{_base}-c20", chips=tuple(range(20)), runs=_runs,
                                      description=TRACKS[_base].description + f" 20 chips, {_runs} runs each (Experiment 66).")

for _base, _runs in (("A-invitro", 20), ("A-protein", 20)):
    TRACKS[f"{_base}-3x-c20"] = _replace(TRACKS[f"{_base}-3x"], name=f"{_base}-3x-c20", chips=tuple(range(20)), runs=_runs,
                                         description=TRACKS[f"{_base}-3x"].description + f" 20 chips, {_runs} runs each (Experiment 66).")

TRACKS["M-hard"] = _replace(TRACKS["M-2to1"], name="M-hard", mode="hard", levels=(0.02, 0.04, 0.06, 0.08), n=100,
                            description="2 or 3 droplets on chips with walls and graded health (as V-hard), 2:1 shapes "
                                        "(Experiment 81).")

TRACKS["M-hard-elfar"] = _replace(TRACKS["M-hard"], name="M-hard-elfar", model="elfar", bits=3,
                                  description=TRACKS["M-hard"].description + " Elfar et al.'s frontier move model and a "
                                              "3-bit health sensor; same tasks as M-hard (Experiment 88).")

TRACKS["M-hard-elfar-b1"] = _replace(TRACKS["M-hard-elfar"], name="M-hard-elfar-b1", bits=1,
                                     description=TRACKS["M-hard-elfar"].description.replace("3-bit", "1-bit")
                                     + " (Experiment 107).")
TRACKS["M-hard-r"] = _replace(TRACKS["M-hard"], name="M-hard-r", routable_only=True,
                              description=TRACKS["M-hard"].description + " Only routable tasks: a task where some "
                                          "droplet's goal cannot be reached is redrawn (v1.1 proposal 9, Experiment 115).")
TRACKS["M-hard-r2"] = _replace(TRACKS["M-hard-r"], name="M-hard-r2", levels=(0.10, 0.12),
                               description=TRACKS["M-hard-r"].description + " Walls 10 and 12 % (at 15 % almost no task is routable; Experiment 116).")
TRACKS["M-hard-r-s60"] = _replace(TRACKS["M-hard-r"], name="M-hard-r-s60", size=60, n=50, levels=(0.06, 0.08),
                                   description=TRACKS["M-hard-r"].description + " Walls 6 and 8 %; chip 60 x 60, 50 tasks per "
                                   "setting (Experiment 141).")
TRACKS["M-hard-r2-alt1"] = _replace(TRACKS["M-hard-r2"], name="M-hard-r2-alt1", seed_offset=1_000_000_000,
                                    description=TRACKS["M-hard-r2"].description + " A fresh task set (Experiment 118).")
TRACKS["V-hard-r"] = _replace(TRACKS["V-hard"], name="V-hard-r", routable_only=True,
                              description=TRACKS["V-hard"].description + " Only routable tasks: a task whose goal "
                                          "cannot be reached is redrawn (Experiment 119).")
TRACKS["V-hard-elfar-r"] = _replace(TRACKS["V-hard-elfar"], name="V-hard-elfar-r", routable_only=True,
                                    description=TRACKS["V-hard-elfar"].description + " Only routable tasks "
                                                "(Experiment 120).")
for _b in ("A-invitro", "A-protein", "A-pcr"):
    TRACKS[f"{_b}-s48"] = _replace(TRACKS[_b], name=f"{_b}-s48", assay_size=48,
                                   description=TRACKS[_b].description.replace("24x24", "48x48") +
                                   " Chip 48 x 48 (Experiment 138).")
for _b, _runs in (("A-pcr", 40), ("A-invitro", 15), ("A-protein", 15)):
    TRACKS[f"{_b}-s48-c20"] = _replace(TRACKS[f"{_b}-s48"], name=f"{_b}-s48-c20", chips=tuple(range(20)), runs=_runs,
                                       description=TRACKS[f"{_b}-s48"].description + f" 20 chips, {_runs} runs each.")

for _b, _sfx in ((-0.1, "bm10"), (0.25, "bp25"), (-0.4, "bm40")):     # Experiment 149
    TRACKS[f"L-elfar-{_sfx}"] = _replace(TRACKS["L-elfar"], name=f"L-elfar-{_sfx}", bias=_b,
                                         description=TRACKS["L-elfar"].description + f" The health sensor reads "
                                         f"{_b:+g} off (before rounding; Experiment 149).")
for _b, _sd, _sfx in ((-0.25, 0.15, "bm25-sd15"), (0.0, 0.2, "sd20")):     # Experiment 150
    TRACKS[f"L-elfar-{_sfx}"] = _replace(TRACKS["L-elfar"], name=f"L-elfar-{_sfx}", bias=_b, bias_sd=_sd,
                                         description=TRACKS["L-elfar"].description + f" Each electrode's reading is "
                                         f"off by a fixed amount drawn from N({_b:g}, {_sd:g}) (Experiment 150).")
for _b in ("A-pcr-c20", "A-invitro-c20", "A-protein-c20"):     # Experiment 151
    TRACKS[f"{_b}-bm25"] = _replace(TRACKS[_b], name=f"{_b}-bm25", bias=-0.25,
                                    description=TRACKS[_b].description + " The health sensor reads 0.25 low "
                                    "(before rounding; Experiment 151).")
TRACKS["L-elfar-drift"] = _replace(TRACKS["L-elfar"], name="L-elfar-drift", bias_drift=-0.0004,
                                   description=TRACKS["L-elfar"].description + " The health sensor drifts: it reads "
                                   "0.0004 lower after every job (0.4 low by job 1,000; Experiment 152).")
for _g, _sfx in ((0.7, "x07"), (0.5, "x05")):     # Experiment 156
    TRACKS[f"L-elfar-{_sfx}"] = _replace(TRACKS["L-elfar"], name=f"L-elfar-{_sfx}", scale=_g,
                                         description=TRACKS["L-elfar"].description + f" The health sensor's gain is "
                                         f"{_g:g}: every reading is multiplied by it (Experiment 156).")
TRACKS["L-elfar-h03"] = _replace(TRACKS["L-elfar"], name="L-elfar-h03", hidden=0.03,
                                 description=TRACKS["L-elfar"].description + " 3 % of the electrodes (not the sites) "
                                 "are dead but read as their wear alone would make them (Experiment 161).")
for _m, _sfx in ((0.7, "m07"), (1.5, "m15")):          # Experiment 175: the move model itself is off
    TRACKS[f"L-elfar-{_sfx}"] = _replace(TRACKS["L-elfar"], name=f"L-elfar-{_sfx}", move_exp=_m,
                                         description=TRACKS["L-elfar"].description + f" A step succeeds with "
                                         f"probability p ** {_m:g}, p the frontier model's (Experiment 175).")
for _b in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar", "L-simple", "L-elfar"):   # Exps 182-183: real chip shape
    TRACKS[f"{_b}-30x60"] = _replace(TRACKS[_b], name=f"{_b}-30x60", size=30, width=60,
                                     description=TRACKS[_b].description + " Chip 30 x 60, the size of the fabricated "
                                     "MEDA biochip (Liang et al., TCAD 2020; Experiment 182).")
for _a in ("pcr", "invitro", "protein"):                # Experiment 187: bioassays on the fabricated chip's shape
    TRACKS[f"A-{_a}-30x60"] = _replace(TRACKS[f"A-{_a}-c20"], name=f"A-{_a}-30x60", assay_size=30, width=60,
                                       description=TRACKS[f"A-{_a}-c20"].description + " Chip 30 x 60, the size of "
                                       "the fabricated MEDA biochip (Liang et al., TCAD 2020; Experiment 187).")
for _a in ("pcr", "invitro", "protein"):                # Experiment 193
    TRACKS[f"A-{_a}-30x60-ds"] = _replace(TRACKS[f"A-{_a}-30x60"], name=f"A-{_a}-30x60-ds", diag_sum=True,
                                          description=TRACKS[f"A-{_a}-30x60"].description + " A diagonal move takes "
                                          "h + w steps, Shiro et al.'s rule (Experiment 193).")
for _a in ("pcr", "invitro", "protein"):                # Experiment 188
    TRACKS[f"A-{_a}-30x60-bm25"] = _replace(TRACKS[f"A-{_a}-30x60"], name=f"A-{_a}-30x60-bm25", bias=-0.25,
                                            description=TRACKS[f"A-{_a}-30x60"].description + " The health sensor "
                                            "reads 0.25 low (Experiment 188).")
for _b in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar", "L-simple", "L-elfar"):   # Experiment 192
    TRACKS[f"{_b}-ra"] = _replace(TRACKS[_b], name=f"{_b}-ra", reshape_anchor=True,
                                  description=TRACKS[_b].description + " A reshape keeps the droplet's centre within "
                                  "half a cell, so it cannot also move the droplet (Experiment 192).")
for _b in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar", "L-simple", "L-elfar"):   # Experiment 191
    TRACKS[f"{_b}-r1"] = _replace(TRACKS[_b], name=f"{_b}-r1", reshape_one=True,
                                  description=TRACKS[_b].description + " A reshape takes one step, as Shiro et al.'s "
                                  "text says, instead of the new shape's longer side (Experiment 191).")
for _b in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar", "L-simple", "L-elfar"):   # Experiment 190
    TRACKS[f"{_b}-ds"] = _replace(TRACKS[_b], name=f"{_b}-ds", diag_sum=True,
                                  description=TRACKS[_b].description + " A diagonal move takes h + w steps, the "
                                  "rule Shiro et al. state, instead of max(h, w) (Experiment 190).")
TRACKS["L-elfar-ds-bm25"] = _replace(TRACKS["L-elfar-ds"], name="L-elfar-ds-bm25", bias=-0.25,
                                     description=TRACKS["L-elfar-ds"].description + " The health sensor reads 0.25 low "
                                     "(Experiment 198).")
TRACKS["L-elfar-30x60-bm25"] = _replace(TRACKS["L-elfar-30x60"], name="L-elfar-30x60-bm25", bias=-0.25,
                                        description=TRACKS["L-elfar-30x60"].description + " The health sensor reads "
                                        "0.25 low (Experiment 185).")
for _b in ("V-soft-elfar", "V-hard-elfar", "L-elfar"):   # Experiment 202: sensor-missed defects on 30 x 60
    TRACKS[f"{_b}-30x60-h03"] = _replace(TRACKS[f"{_b}-30x60"], name=f"{_b}-30x60-h03", hidden=0.03,
                                         description=TRACKS[f"{_b}-30x60"].description + " 3 % of the working "
                                         "electrodes are dead but still read as before (Experiment 202).")
for _b in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar"):   # Experiment 203: fresh task sets on 30 x 60
    TRACKS[f"{_b}-30x60-alt1"] = _fresh(TRACKS[f"{_b}-30x60"], f"{_b}-30x60-alt1", 1_000_000)
TRACKS["M-hard-r-30x60"] = _replace(TRACKS["M-hard-r"], name="M-hard-r-30x60", size=30, width=60, n=50,
                                   description=TRACKS["M-hard-r"].description + " Chip 30 x 60, the size of the "
                                   "fabricated MEDA biochip (Liang et al., TCAD 2020); 50 tasks per setting (Exp 184).")
TRACKS["M-hard-r-elfar-30x60"] = _replace(TRACKS["M-hard-r-30x60"], name="M-hard-r-elfar-30x60", model="elfar", bits=3,
                                         description=TRACKS["M-hard-r-30x60"].description + " Elfar et al.'s "
                                         "frontier move model and a 3-bit health sensor (Experiment 189).")
for _b in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar"):   # Experiment 210: 2 x 2 fault clusters
    TRACKS[f"{_b}-c2"] = _replace(TRACKS[_b], name=f"{_b}-c2", cluster=2,
                                  description=TRACKS[_b].description + " Dead electrodes come in aligned 2 x 2 "
                                  "blocks of the same density (Elfar et al., TCAD 2022 Sec. VII; Experiment 210).")
for _b in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar"):   # Experiment 212: 4 x 4 fault clusters
    TRACKS[f"{_b}-c4"] = _replace(TRACKS[_b], name=f"{_b}-c4", cluster=4,
                                  description=TRACKS[_b].description + " Dead electrodes come in aligned 4 x 4 "
                                  "blocks of the same density (Experiment 212).")
for _b in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar"):   # Experiment 211: clusters on 30 x 60
    TRACKS[f"{_b}-30x60-c2"] = _replace(TRACKS[f"{_b}-30x60"], name=f"{_b}-30x60-c2", cluster=2,
                                        description=TRACKS[f"{_b}-30x60"].description + " Dead electrodes come in "
                                        "aligned 2 x 2 blocks of the same density (Experiment 211).")
for _b in ("V-soft-elfar", "V-hard-elfar"):             # Experiment 218: the same missed defects, made visible
    TRACKS[f"{_b}-h03k"] = _replace(TRACKS[f"{_b}-h03"], name=f"{_b}-h03k", hidden_known=True,
                                    description=TRACKS[f"{_b}-h03"].description + " Oracle: the sensor reads the "
                                    "defects (Experiment 218).")
for _b in ("V-soft-elfar", "V-hard-elfar"):    # Experiment 220: every realism option at once
    TRACKS[f"{_b}-real"] = _replace(TRACKS[f"{_b}-30x60"], name=f"{_b}-real", diag_sum=True, cluster=2,
                                    description=TRACKS[f"{_b}-30x60"].description + " Shiro et al.'s diagonal rule "
                                    "and dead electrodes in 2 x 2 clusters as well (Experiment 220).")
    TRACKS[f"{_b}-real-b1"] = _sensor(TRACKS[f"{_b}-real"], f"{_b}-real-b1", 1)   # Experiment 243
    TRACKS[f"{_b}-real-v20"] = _volume(TRACKS[f"{_b}-real"], f"{_b}-real-v20", 20)   # Experiment 253
    TRACKS[f"{_b}-real-n20"] = _noisy(TRACKS[f"{_b}-real"], f"{_b}-real-n20", 0.2)   # Experiment 257
    TRACKS[f"{_b}-real-r1"] = _replace(TRACKS[f"{_b}-real"], name=f"{_b}-real-r1", reshape_one=True,   # Experiment 290
                                       description=TRACKS[f"{_b}-real"].description + " A reshape takes one step "
                                       "(Shiro et al.'s text; Experiment 290).")
    TRACKS[f"{_b}-real-r2x"] = _replace(TRACKS[f"{_b}-real"], name=f"{_b}-real-r2x", reshape_mult=2,   # Experiment 290
                                        description=TRACKS[f"{_b}-real"].description + " A reshape takes twice the new "
                                        "shape's longer side (Experiment 290).")
    TRACKS[f"{_b}-real-o2"] = _replace(TRACKS[f"{_b}-real"], name=f"{_b}-real-o2", move_overhead=2,   # Experiment 291
                                       description=TRACKS[f"{_b}-real"].description + " Every move and reshape takes "
                                       "2 extra time steps, so shape changes speed relatively less (Experiment 291).")
    TRACKS[f"{_b}-real-o6"] = _replace(TRACKS[f"{_b}-real"], name=f"{_b}-real-o6", move_overhead=6,   # Experiment 291
                                       description=TRACKS[f"{_b}-real"].description + " Every move and reshape takes "
                                       "6 extra time steps, so shape changes speed relatively less (Experiment 291).")
    TRACKS[f"{_b}-real-s1"] = _replace(TRACKS[f"{_b}-real"], name=f"{_b}-real-s1", move_overhead=-1,   # Experiment 297
                                       description=TRACKS[f"{_b}-real"].description + " Every move and reshape takes "
                                       "1 time step less, so shape changes speed relatively more (a 3 x 4 droplet "
                                       "moves at 3:2 in place of 4:3; Experiment 297).")
    TRACKS[f"{_b}-real-a3"] = _replace(TRACKS[f"{_b}-real"], name=f"{_b}-real-a3", aspect=3.0,   # Experiment 272
                                       description=TRACKS[f"{_b}-real"].description + " Shapes up to 3:1 (2 x 6, "
                                       "6 x 2) in place of Elfar et al.'s 2:1 limit (Experiment 272).")
for _b in ("V-soft", "V-hard"):    # Experiment 258: the same realism options under the mean-health move model
    TRACKS[f"{_b}-real"] = _replace(TRACKS[f"{_b}-30x60"], name=f"{_b}-real", diag_sum=True, cluster=2,
                                    description=TRACKS[f"{_b}-30x60"].description + " Shiro et al.'s diagonal rule "
                                    "and dead electrodes in 2 x 2 clusters as well (Experiment 258).")
TRACKS["L-simple-real"] = _replace(TRACKS["L-simple-30x60"], name="L-simple-real", diag_sum=True,
                                   description=TRACKS["L-simple-30x60"].description + " Shiro et al.'s diagonal rule "
                                   "as well (Experiment 259).")
TRACKS["L-elfar-real"] = _replace(TRACKS["L-elfar-30x60"], name="L-elfar-real", diag_sum=True,
                                  description=TRACKS["L-elfar-30x60"].description + " Shiro et al.'s diagonal rule "
                                  "as well (Experiment 221).")
TRACKS["L-elfar-real-s1"] = _replace(TRACKS["L-elfar-real"], name="L-elfar-real-s1", move_overhead=-1,
                                     description=TRACKS["L-elfar-real"].description + " Every move and reshape takes "
                                     "1 time step less (a stronger shape-speed link; Experiment 297).")
for _b in ("L-elfar-real", "L-simple-real"):     # Experiment 293: chip life with a weaker shape-speed link
    TRACKS[f"{_b}-o6"] = _replace(TRACKS[_b], name=f"{_b}-o6", move_overhead=6,
                                  description=TRACKS[_b].description + " Every move and reshape takes 6 extra time "
                                  "steps (a weaker shape-speed link; Experiment 293).")
for _w, _sfx in ((0.5, "w05"), (0.3, "w03")):   # Experiment 244: wear nearer MEDA's cited ~200-actuation limit
    TRACKS[f"L-elfar-real-{_sfx}"] = _replace(TRACKS["L-elfar-real"], name=f"L-elfar-real-{_sfx}", wear_scale=_w,
                                              description=TRACKS["L-elfar-real"].description + f" Elfar's c x {_w:g} "
                                              "(faster wear; Experiment 244).")
TRACKS["L-elfar-real-alt1"] = _replace(TRACKS["L-elfar-real"], name="L-elfar-real-alt1", chips=tuple(range(12, 22)),
                                       description=TRACKS["L-elfar-real"].description + " Ten fresh chips, 12-21, "
                                       "not used before (Experiment 241).")
TRACKS["M-hard-r-real"] = _replace(TRACKS["M-hard-r-elfar-30x60"], name="M-hard-r-real", diag_sum=True, cluster=2,
                                   description=TRACKS["M-hard-r-elfar-30x60"].description + " Shiro et al.'s diagonal "
                                   "rule and walls in 2 x 2 clusters as well (Experiment 222).")
TRACKS["M-hard-r-real-mh"] = _replace(TRACKS["M-hard-r-30x60"], name="M-hard-r-real-mh", diag_sum=True, cluster=2,
                                      description=TRACKS["M-hard-r-30x60"].description + " Shiro et al.'s diagonal "
                                      "rule and walls in 2 x 2 clusters as well, mean-health model (Experiment 260).")
TRACKS["M-hard-r-real-k4"] = _replace(TRACKS["M-hard-r-real"], name="M-hard-r-real-k4", droplets=(4,), n=30,
                                      description=TRACKS["M-hard-r-real"].description + " Four droplets, 30 tasks "
                                      "per level (Experiment 273).")
TRACKS["M-hard-r-real-k56"] = _replace(TRACKS["M-hard-r-real"], name="M-hard-r-real-k56", droplets=(5, 6), n=20,
                                       description=TRACKS["M-hard-r-real"].description + " Five and six droplets, "
                                       "20 tasks per level (Experiment 274).")
TRACKS["M-hard-r-real-mh-k456"] = _replace(TRACKS["M-hard-r-real-mh"], name="M-hard-r-real-mh-k456", droplets=(4, 5, 6),
                                           n=20, description=TRACKS["M-hard-r-real-mh"].description + " Four, five "
                                           "and six droplets, 20 tasks per level (Experiment 285).")
TRACKS["M-hard-r-real-k456-alt1"] = _replace(TRACKS["M-hard-r-real"], name="M-hard-r-real-k456-alt1", droplets=(4, 5, 6),
                                             n=20, seed_offset=1_000_000_000,
                                             description=TRACKS["M-hard-r-real"].description + " Four, five and six "
                                             "droplets, 20 tasks per level, a fresh task set (Experiment 286).")
TRACKS["M-hard-r-real-b1"] = _replace(TRACKS["M-hard-r-real"], name="M-hard-r-real-b1", bits=1, droplets=(2, 4, 6), n=20,
                                      description=TRACKS["M-hard-r-real"].description + " A 1-bit health sensor; two, "
                                      "four and six droplets, 20 tasks per level (Experiment 287).")
TRACKS["M-hard-r-real-o6"] = _replace(TRACKS["M-hard-r-real"], name="M-hard-r-real-o6", move_overhead=6, droplets=(2, 4, 6),
                                      n=20, description=TRACKS["M-hard-r-real"].description + " Every move and reshape "
                                      "takes 6 extra time steps; two, four and six droplets, 20 tasks per level (Experiment 292).")
TRACKS["M-hard-r-real-alt1"] = _replace(TRACKS["M-hard-r-real"], name="M-hard-r-real-alt1", seed_offset=1_000_000_000,
                                        description=TRACKS["M-hard-r-real"].description + " A fresh task set "
                                        "(Experiment 242).")
for _sfx, _kw in (("ds", dict(diag_sum=True)), ("c2", dict(cluster=2))):   # Experiment 223: one option at a time
    TRACKS[f"M-hard-r-elfar-30x60-{_sfx}"] = _replace(TRACKS["M-hard-r-elfar-30x60"], name=f"M-hard-r-elfar-30x60-{_sfx}",
                                                      description=TRACKS["M-hard-r-elfar-30x60"].description +
                                                      f" Only the {'diagonal rule' if _sfx == 'ds' else '2 x 2 walls'} "
                                                      "of M-hard-r-real (Experiment 223).", **_kw)
for _a in ("pcr", "invitro", "protein"):  # Experiment 262: the realistic bioassays under the mean-health model
    TRACKS[f"A-{_a}-real-mh"] = _replace(TRACKS[f"A-{_a}-30x60-ds"], name=f"A-{_a}-real-mh", model="simple",
                                         description=TRACKS[f"A-{_a}-30x60-ds"].description + " Mean-health move "
                                         "model in place of Elfar et al.'s (Experiment 262).")
TRACKS["L-elfar-real-bm25"] = _replace(TRACKS["L-elfar-real"], name="L-elfar-real-bm25", bias=-0.25,
                                       description=TRACKS["L-elfar-real"].description + " The health sensor reads 0.25 "
                                       "low (Experiment 224).")
for _a in ("pcr", "invitro", "protein"):                   # Experiment 228: calibration on the realistic bioassays
    TRACKS[f"A-{_a}-real-o6"] = _replace(TRACKS[f"A-{_a}-30x60-ds"], name=f"A-{_a}-real-o6", move_overhead=6,
                                         description=TRACKS[f"A-{_a}-30x60-ds"].description + " Every move and reshape "
                                         "takes 6 extra time steps (a weaker shape-speed link; Experiment 296).")
    TRACKS[f"A-{_a}-real-bm25"] = _replace(TRACKS[f"A-{_a}-30x60-ds"], name=f"A-{_a}-real-bm25", bias=-0.25,
                                           description=TRACKS[f"A-{_a}-30x60-ds"].description + " The health sensor "
                                           "reads 0.25 low (Experiment 228).")
TRACKS["L-elfar-real-step"] = _replace(TRACKS["L-elfar-real"], name="L-elfar-real-step", bias_step=(150, -0.25),
                                       description=TRACKS["L-elfar-real"].description + " The health sensor is correct "
                                       "for the first 150 jobs, then reads 0.25 low (Experiment 229).")
for _b in ("V-soft-elfar", "V-hard-elfar"):    # Experiment 230: fresh task sets on the realistic boards
    TRACKS[f"{_b}-real-alt1"] = _fresh(TRACKS[f"{_b}-real"], f"{_b}-real-alt1", 1_000_000)
TRACKS["M-hard-r-c2"] = _replace(TRACKS["M-hard-r"], name="M-hard-r-c2", cluster=2,
                                 description=TRACKS["M-hard-r"].description + " Walls come in aligned 2 x 2 blocks of "
                                 "the same density (Experiment 214).")
TRACKS["M-hard-r-ds"] = _replace(TRACKS["M-hard-r"], name="M-hard-r-ds", diag_sum=True,
                                 description=TRACKS["M-hard-r"].description + " A diagonal move takes h + w steps "
                                 "(Shiro et al.'s rule; Experiment 209).")
TRACKS["M-hard-r-30x60-alt1"] = _replace(TRACKS["M-hard-r-30x60"], name="M-hard-r-30x60-alt1", seed_offset=1_000_000_000,
                                         description=TRACKS["M-hard-r-30x60"].description + " A fresh task set "
                                         "(Experiment 204).")
for _b in ("V-soft", "V-hard", "L-simple", "M-hard-r"):  # Experiments 178, 180: mean-health model
    for _m, _sfx in ((0.7, "m07"), (1.5, "m15")):
        TRACKS[f"{_b}-{_sfx}"] = _replace(TRACKS[_b], name=f"{_b}-{_sfx}", move_exp=_m,
                                          description=TRACKS[_b].description + f" A step succeeds with "
                                          f"probability p ** {_m:g}, p the mean-health model's (Experiment 178).")
for _b in ("V-soft-elfar", "V-hard-elfar"):             # Experiment 176
    for _m, _sfx in ((0.7, "m07"), (1.5, "m15")):
        TRACKS[f"{_b}-{_sfx}"] = _replace(TRACKS[_b], name=f"{_b}-{_sfx}", move_exp=_m,
                                          description=TRACKS[_b].description + f" A step succeeds with "
                                          f"probability p ** {_m:g}, p the frontier model's (Experiment 176).")
TRACKS["L-elfar-step"] = _replace(TRACKS["L-elfar"], name="L-elfar-step", bias_step=(150, -0.25),
                                  description=TRACKS["L-elfar"].description + " The health sensor is correct for "
                                  "the first 150 jobs, then reads 0.25 low (Experiment 173).")
TRACKS["L-elfar-30x60-step"] = _replace(TRACKS["L-elfar-30x60"], name="L-elfar-30x60-step", bias_step=(150, -0.25),
                                        description=TRACKS["L-elfar-30x60"].description + " The health sensor is "
                                        "correct for the first 150 jobs, then reads 0.25 low (Experiment 199).")
TRACKS["L-elfar-bm25"] = _replace(TRACKS["L-elfar"], name="L-elfar-bm25", bias=-0.25,
                                  description=TRACKS["L-elfar"].description + " The health sensor reads 0.25 low "
                                  "(before rounding; Experiment 148).")

for _b in ("L-simple", "L-elfar"):
    TRACKS[f"{_b}-3k"] = _replace(TRACKS[_b], name=f"{_b}-3k", tasks=3000,
                                  description=TRACKS[_b].description + " 3,000 jobs per chip; the first 1,000 are "
                                  "the base track's (Experiment 134).")
    TRACKS[f"{_b}-s60"] = _replace(TRACKS[_b], name=f"{_b}-s60", size=60,
                                   description=TRACKS[_b].description + " Chip 60 x 60 (Experiment 128).")

for _w, _sfx in ((0.5, "w05"), (2.0, "w2")):
    TRACKS[f"L-elfar-{_sfx}"] = _replace(TRACKS["L-elfar"], name=f"L-elfar-{_sfx}", wear_scale=_w,
                                         description=TRACKS["L-elfar"].description + f" Elfar's c x {_w:g}: wear "
                                         f"{'twice as fast' if _w < 1 else 'half as fast'} (Experiment 103).")


for _t, _sfx in (((0.3, 0.5), "t35"), ((0.7, 0.9), "t79")):
    TRACKS[f"L-elfar-{_sfx}"] = _replace(TRACKS["L-elfar"], name=f"L-elfar-{_sfx}", tau=_t,
                                         description=TRACKS["L-elfar"].description + f" Elfar's tau drawn from "
                                         f"{_t[0]:g}-{_t[1]:g} instead of 0.5-0.7 (Experiment 104).")

for _b in ("L-elfar-w05", "L-elfar-w2", "L-elfar-t35", "L-elfar-t79"):     # Experiment 172
    TRACKS[f"{_b}-bm25"] = _replace(TRACKS[_b], name=f"{_b}-bm25", bias=-0.25,
                                    description=TRACKS[_b].description + " The health sensor reads 0.25 low "
                                    "(Experiment 172).")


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


def make_single(track: Track, level_index: int, i: int, _attempt: int = 0):
    """One task of a blockage track: (chip, start, goal, deadline budget, delivery budget, seed, fingerprint)."""
    shapes, base = shapes_and_base(track.aspect, track.volume)
    b = track.levels[level_index]
    seed = single_seed(level_index, i) + track.seed_offset + 10_000_000 * _attempt
    size = track.size
    H, W = size, (track.width or size)           # rectangular chips (Experiment 182); square unless width is set
    rng = np.random.default_rng(seed)
    blocked = rng.random((H, W)) < b
    if track.cluster > 1:                        # clustered faults (Elfar et al., TCAD 2022 Sec. VII; Experiment 210);
        c = track.cluster                        # own random numbers, so starts, goals and wear match the base track
        coarse = np.random.default_rng(seed + 73).random((-(-H // c), -(-W // c))) < b
        blocked = np.kron(coarse, np.ones((c, c), bool))[:H, :W]
    if track.mode == "hard":
        degr = rng.random((H, W)) < 0.5
        decay = np.where(degr, rng.uniform(0.6, 1.0, (H, W)), 1.0)
        health = np.where(blocked, 0.0, decay ** rng.integers(0, 16, (H, W)))
    else:
        health = np.where(blocked, 0.0, 1.0)
    hh, ww = shapes[base]
    while True:
        if track.width:
            s = (int(rng.integers(0, H - max(hh, ww))), int(rng.integers(0, W - max(hh, ww))))
            g = (int(rng.integers(0, H - max(hh, ww))), int(rng.integers(0, W - max(hh, ww))))
        else:
            s = tuple(int(v) for v in rng.integers(0, size - max(hh, ww), 2))
            g = tuple(int(v) for v in rng.integers(0, size - max(hh, ww), 2))
        if max(abs(s[0] - g[0]), abs(s[1] - g[1])) >= 6:
            break
    if track.mode == "hard":                     # start and goal electrodes are usable
        for (y, x) in (s, g):
            blocked[y:y + hh, x:x + ww] = False
            health[y:y + hh, x:x + ww] = np.maximum(health[y:y + hh, x:x + ww], 0.5)
    walls = blocked if track.mode == "hard" else None
    hidden = None
    if track.hidden:                             # dead electrodes that still read as they did (Experiment 159)
        hidden = np.random.default_rng(seed + 41).random((H, W)) < track.hidden
        for (y, x) in (s, g):
            hidden[y:y + hh, x:x + ww] = False
        hidden &= health > 0
    if track.model == "elfar":
        true = np.where(hidden, 0.0, health) if hidden is not None else health
        known = track.hidden_known               # oracle: the sensor sees the defects (Experiment 218)
        chip = FrontierChip(true, shapes, walls=walls, bits=track.bits, noise=track.noise, noise_seed=seed + 17,
                            bias=track.bias, hidden=None if known else hidden, hidden_reads=None if known else health,
                            move_exp=track.move_exp)
    else:
        chip = ShapeChip(health, shapes, walls=walls)
        chip.move_exp = track.move_exp
    chip.unit_speed = track.unit_speed
    if track.diag_sum:
        chip.diag_sum = True
    if track.reshape_one:
        chip.reshape_one = True
    if track.reshape_mult != 1:
        chip.reshape_mult = track.reshape_mult
    if track.move_overhead:
        chip.move_overhead = track.move_overhead
    if track.reshape_anchor:
        chip.reshape_anchor = True
    start, goal = (*s, base), (*g, base)
    ref = plan(chip, start, goal, "time", True)  # least possible time, health ignored
    if track.routable_only and not ref:          # redraw an unroutable task (Experiment 119)
        if _attempt >= 1000:
            raise RuntimeError("no routable task found")
        return make_single(track, level_index, i, _attempt + 1)
    T = sum(d for _, d, _ in ref) if ref else 1
    budgets = (math.ceil(SLACK * T), math.ceil(NO_DEADLINE * T))
    fp = _digest(health, blocked if track.mode == "hard" else 0, start, goal, budgets,
                 *((hidden,) if hidden is not None else ()))
    return chip, start, goal, budgets, seed, fp


# ------------------------------------------------------------------ lifetime
THRESH = 50                                       # actuations per decay event (simple model)


class WearingChip:
    """A chip that wears with use (Experiment 11)."""

    def __init__(self, seed, size, shapes, model, bits=3, noise=0.0, wear_scale=1.0, tau=(0.5, 0.7), bias=0.0,
                 bias_sd=0.0, bias_drift=0.0, scale=1.0, bias_step=(), move_exp=1.0, width=0):
        self.bias_drift, self._jobs, self.bias_step = bias_drift, 0, tuple(bias_step)
        rng = np.random.default_rng(seed)
        self.model = model
        H, W = size, (width or size)              # rectangular chips (Experiment 183)
        self.decay = np.where(rng.random((H, W)) < 0.5, rng.uniform(0.6, 1.0, (H, W)), 1.0)
        self.health = np.ones((H, W))
        self.usage = np.zeros((H, W), np.int64)
        self.events = np.zeros((H, W), np.int64)
        if model == "elfar":
            self.tau, self.c = elfar_degradation(rng, H, W, tau=tau)
            if wear_scale != 1.0:
                self.c = self.c * wear_scale
            self.n = np.zeros((H, W))
            if bias_sd:
                bias = bias + np.random.default_rng(seed + 29).normal(0.0, bias_sd, (H, W))
            self.chip = FrontierChip(self.health, shapes, bits=bits, noise=noise, noise_seed=seed + 17, bias=bias,
                                     scale=scale, move_exp=move_exp)
        else:
            self.chip = ShapeChip(self.health, shapes)
            self.chip.move_exp = move_exp

    def set_hidden(self, mask):
        """Electrodes that are dead but read as their wear alone would make them (Experiment 161)."""
        self.hidden = mask
        self.reads = self.health.copy()
        self.health[mask] = 0.0
        self.chip.hidden, self.chip.hidden_reads = mask, self.reads
        self.chip.refresh()

    def wear(self, cur, v, dur):
        if self.model == "elfar":
            ys, xs = self.chip.footprint(v)
            self.n[ys, xs] += dur
            self.health[ys, xs] = self.tau[ys, xs] ** (self.n[ys, xs] / self.c[ys, xs])
            if getattr(self, "hidden", None) is not None:
                self.reads[ys, xs] = self.health[ys, xs]
                self.health[ys, xs] = np.where(self.hidden[ys, xs], 0.0, self.health[ys, xs])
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
        if self.bias_drift or self.bias_step:    # called once after every job (score.py)
            self._jobs += 1
            self.chip.bias = self.chip.bias + self.bias_drift
            if self.bias_step and self._jobs == self.bias_step[0]:
                self.chip.bias = self.chip.bias + self.bias_step[1]
        self.chip.refresh()

    def fingerprint(self):
        parts = [self.decay] + ([self.tau, self.c] if self.model == "elfar" else [])
        return _digest(*parts)


def make_ports(rng, size, hh, ww, n=6, sep=8, width=0):
    ports = []
    while len(ports) < n:
        q = (int(rng.integers(0, size - hh + 1)), int(rng.integers(0, (width or size) - ww + 1)))
        if all(max(abs(q[0] - r[0]), abs(q[1] - r[1])) >= sep for r in ports):
            ports.append(q)
    return ports


def make_lifetime(track: Track, chip_id: int, tasks: int | None = None):
    """A wearing chip, its 6 sites, the task order and the executor's random numbers."""
    shapes, base = shapes_and_base(track.aspect)
    tasks = tasks or track.tasks
    rng = np.random.default_rng(10_000 + chip_id)
    W = WearingChip(20_000 + chip_id, track.size, shapes, track.model, track.bits, track.noise, track.wear_scale,
                    track.tau, track.bias, track.bias_sd, track.bias_drift, track.scale,
                    track.bias_step, track.move_exp, track.width)      # size 30 for every frozen lifetime track
    if track.diag_sum:
        W.chip.diag_sum = True
    if track.reshape_one:
        W.chip.reshape_one = True
    if track.reshape_anchor:
        W.chip.reshape_anchor = True
    if track.move_overhead:                      # a weaker shape-speed link (Experiment 293)
        W.chip.move_overhead = track.move_overhead
    ports = make_ports(rng, track.size, *shapes[base], width=track.width)
    order = [tuple(int(k) for k in rng.choice(len(ports), 2, replace=False)) for _ in range(track.tasks)]
    exec_rng = np.random.default_rng(30_000 + chip_id)
    extra = ()
    if track.hidden:                             # sensor-missed defects, sites spared (Experiment 161)
        hh, ww = shapes[base]
        mask = np.random.default_rng(40_000 + chip_id).random((track.size, track.width or track.size)) < track.hidden
        for y, x in ports:
            mask[y:y + hh, x:x + ww] = False
        W.set_hidden(mask)
        extra = (mask,)
    fp = _digest(W.fingerprint(), ports, order, *extra)
    return W, ports, order[:tasks], base, exec_rng, fp


# ------------------------------------------------------------------ several droplets
def multi_seed(k, b, i):
    return 7_000_000 + 100_000 * k + 1000 * int(round(100 * b)) + i


def make_multi(track: Track, k: int, level_index: int, i: int):
    """One task of the multi-droplet track: (chip, starts, goals, deadline budget,
    delivery budget, seed, fingerprint). Same tasks as Experiments 12 and 13."""
    from medaroute.multi import sample_task
    shapes, base = shapes_and_base(track.aspect)
    b = track.levels[level_index]
    seed = multi_seed(k, b, i) + track.seed_offset    # seed_offset 0 for every frozen multi-droplet track
    N = track.size                               # chip side (30 for every frozen multi-droplet track)
    if track.mode == "hard":                     # walls and graded health, as V-hard (Experiment 81)
        seed += 500_000
    rng = np.random.default_rng(seed)
    if track.mode != "hard":
        health = np.where(rng.random((N, N)) < b, 0.0, 1.0)
        chip = ShapeChip(health, shapes)
        S, G = sample_task(rng, k, N, chip, base)
        T = max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(k))
        budgets = (math.ceil(SLACK * T), math.ceil(NO_DEADLINE * T))
        fp = _digest(health, S, G, budgets)
        return chip, S, G, budgets, seed, fp
    for attempt in range(1000):                  # attempt 0 is the M-hard task; later ones only if routable_only
        if attempt:
            seed = multi_seed(k, b, i) + track.seed_offset + 500_000 + 10_000_000 * attempt
            rng = np.random.default_rng(seed)
        out = _hard_multi_task(track, rng, seed, k, b, N, shapes, base)
        if out is not None:
            return out
    raise RuntimeError("no routable task found")


def _hard_multi_task(track, rng, seed, k, b, N, shapes, base):
    from medaroute.multi import sample_task
    W = track.width or N                         # rectangular chips (Experiment 184)
    blocked = rng.random((N, W)) < b
    if track.cluster > 1:                        # clustered faults, own random numbers (Experiment 214)
        c = track.cluster
        coarse = np.random.default_rng(seed + 73).random((-(-N // c), -(-W // c))) < b
        blocked = np.kron(coarse, np.ones((c, c), bool))[:N, :W]
    degr = rng.random((N, W)) < 0.5
    decay = np.where(degr, rng.uniform(0.6, 1.0, (N, W)), 1.0)
    health = np.where(blocked, 0.0, decay ** rng.integers(0, 16, (N, W)))
    S, G = sample_task(rng, k, N, ShapeChip(np.ones((N, W)), shapes), base, width=track.width or None)
    hh, ww = shapes[base]
    for (y, x, _) in list(S) + list(G):           # start and goal electrodes are usable
        blocked[y:y + hh, x:x + ww] = False
        health[y:y + hh, x:x + ww] = np.maximum(health[y:y + hh, x:x + ww], 0.5)
    if track.model == "elfar":                   # frontier moves and a b-bit health sensor (Experiment 88)
        chip = FrontierChip(health, shapes, walls=blocked, bits=track.bits, noise=track.noise, noise_seed=seed + 17,
                            bias=track.bias, move_exp=track.move_exp)
    else:
        chip = ShapeChip(health, shapes, walls=blocked)
        chip.move_exp = track.move_exp
    if track.diag_sum:                           # Shiro et al.'s diagonal rule (Experiment 209)
        chip.diag_sum = True
    if track.move_overhead:                      # a weaker shape-speed link (Experiment 292)
        chip.move_overhead = track.move_overhead
    Ts = [plan(chip, S[j], G[j], "time", True) for j in range(k)]
    if track.routable_only and not all(Ts):
        return None
    T = max(sum(d for _, d, _ in t) if t else 1 for t in Ts)
    budgets = (math.ceil(SLACK * T), math.ceil(NO_DEADLINE * T))
    fp = _digest(health, blocked, S, G, budgets)
    return chip, S, G, budgets, seed, fp


# ------------------------------------------------------------------ bioassays
def make_bioassay(track: Track, chip_id: int):
    """A fresh wearing chip for a bioassay track, the executor's random numbers,
    the assay graph, the time limit of a run and the fingerprint."""
    from .bioassay import ASSAY_SIZE, ElfarChip, SimpleAssayChip, assay_file, ideal_time, load_dag
    shapes, base = shapes_and_base(track.aspect)
    dag = load_dag(track.assay)
    size = track.assay_size or ASSAY_SIZE
    simple = track.model == "simple"             # mean-health bioassays (Experiment 262)
    ideal = ideal_time(dag, shapes, base, size, track.width, track.diag_sum, "simple" if simple else "elfar",
                       track.move_overhead)
    limit = math.ceil(track.slack * ideal)
    E = (SimpleAssayChip(50_000 + chip_id, size, shapes, track.width) if simple
         else ElfarChip(50_000 + chip_id, size, shapes, track.bias, track.width))
    if track.diag_sum:
        E.chip.diag_sum = True
    if track.move_overhead:                      # a weaker shape-speed link (Experiment 296)
        E.chip.move_overhead = track.move_overhead
    rng = np.random.default_rng(60_000 + chip_id)
    with open(assay_file(track.assay), "rb") as f:
        graph = f.read()
    fp = _digest(E.decay, graph, ideal) if simple else _digest(E.tau, E.c, graph, ideal)
    return E, rng, dag, base, ideal, limit, fp
