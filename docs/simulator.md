# Simulator and chip models

Every experiment runs in simulation. This page describes each chip model, droplet model, wear
law, sensing model and fault model used in the project, with every parameter and where it lives
in the code. The source of every published parameter, and how it was checked, is in
[`research/realism.md`](research/realism.md).

## 1. What a MEDA chip is in this code

A MEDA (micro-electrode-dot-array) biochip is a grid of H x W microelectrodes. A droplet covers a
rectangle of electrodes. Switching on the electrodes next to a droplet pulls it one electrode in
that direction (electrowetting on dielectric, EWOD). Electrodes **degrade with use** (charge
trapping in the dielectric), so a worn electrode may fail to move the droplet; a failed move leaves
the droplet in place and costs the time of the attempt.

All routers in a comparison run on **identical copies** of each chip, and, from Experiment 10 on,
with **common random numbers** (the same dice for move outcomes), so differences are paired.

## 2. Chip models

### 2.1 Gymnasium environment (`medaroute/env.py`, Experiments 1-4, 15, 16)

`MEDARoutingEnv(height=30, width=30, droplet_radius=1, frac_degradable=0.3, decay_range=(0.6, 1.0),
usage_threshold=50, pre_age_max=0, observe_health=True, max_steps=None, degrade_penalty=0.0,
task_mode="random")`

| Aspect | Model |
|---|---|
| Droplet | square of (2r+1)^2 electrodes, r = 1 gives 3x3; 8 move directions (N, E, S, W, NE, SE, SW, NW) |
| Health | continuous, 1.0 at start, per electrode |
| Degradable share | `frac_degradable` of electrodes can wear (Exp 2 sweeps 0-70 %; "10/30/50/70 %" in Exp 2 means this share, not blockage) |
| Wear law | each degradable electrode has a decay factor in `decay_range` (U(0.6, 1.0)); every `usage_threshold` (50) actuations its health is multiplied by it (Liang et al. model; we trigger at `>= 50`, Liang's `meda.py` at `> 50`) |
| Pre-ageing | `pre_age_max` random prior actuations per electrode, so a chip can start worn |
| Move success | probability = **mean health of the electrodes under the droplet**; failed moves are retried |
| Observation | 4 x H x W: droplet, goal, blocked cells, health map (`observe_health=False` drops the health channel) |
| Reward | +1 at the goal, -0.05 for a step that gets closer, -0.1 otherwise; optional `degrade_penalty` |
| Tasks | `task_mode="random"` (random start and goal) or `"ports"` (fixed reservoir/mixer sites, lifetime experiments) |
| Deadline | 1.5x the shortest path length |

### 2.2 Blockage chips (`medaroute/blockage.py`, Experiments 6-9, 15)

The supervisor's definition (September 2026): an electrode is **good** (health 1) or **blocked**
(health 0); chip health = good / all = 1 - blockage. Each electrode is blocked independently with
probability b (10-90 %).

| Mode | Meaning |
|---|---|
| `soft` | the droplet may cover blocked electrodes; a move succeeds with the share of good electrodes under it (same physics as 2.1) |
| `soft --worn` | as soft, and the good electrodes are also partly worn (50 % degradable, pre-aged) |
| `hard --worn` | blocked electrodes are walls a 1x1 droplet cannot cross; good ones partly worn. Above ~55 % blocked most goals are unreachable (percolation), so those levels are excluded from scoring |

Constants: `P_FLOOR = 1e-3` (lowest move probability used in costs), `COST_CAP = 1000`,
`EGO_R = 5` (droplet-centred 11x11 window for PPO), `TIME_NORM = 40`, `SHAPE_CAP = 50`.

Exp 9's reshaping chip (`medaroute/reshape9.py`): shapes 3x3, 2x4, 4x2 (respect a 2:1 ratio but
do not keep the volume, 9 vs 8 electrodes); a reshape takes one cycle and succeeds with the mean
health of the new footprint; the droplet returns to 3x3 at the goal.

### 2.3 Volume-preserving droplet with shape-dependent speed (`medaroute/shapes.py`, Experiments 10-14, 17-18, 26)

| Element | Model | Source |
|---|---|---|
| Volume | 12 electrodes: 3x4, 4x3, 2x6, 6x2 (`shape_library(volume=12, max_aspect=3.0)`); `max_aspect=2.0` keeps only 3x4 and 4x3 | Keszocze 2017 shape library; Shiro volume conservation; Elfar TCAD 2022 2:1 limit |
| Step | every edge of the droplet moves by at most one electrode, so a reshape can also shift it | Keszocze 2017 constraint (1) |
| Duration | horizontal move w time steps, vertical h, diagonal max(w, h) | Shiro 2022 / Biosensors 2025 formula (10) |
| Reshape duration | max(w', h') of the new shape | ours (the papers' morph formula is ambiguous) |
| Move success | mean health under the droplet (`ShapeChip`) or of the **frontier set**, the electrodes that pull the droplet (`FrontierChip`, Elfar model; a diagonal needs both sets, product) | Elfar TCAD 2022 Sec. V.B |
| Failed attempt | costs its full duration | this project / Elfar |
| Step costs | `unit` = 1 (A\*, Keszocze), `time` = duration (Shiro), `health` = 1/p (HA\*), `health_time` = duration/p (ours) | `shapes.COSTS` |

### 2.4 Published (Elfar) degradation model (`shapes.FrontierChip`, `shapes.elfar_degradation`, Experiments 14, 17, 18, benchmark)

Health D = tau^(n / c) after n actuations, per electrode tau ~ U(0.5, 0.7) and c ~ U(500, 800)
(Elfar et al., TCAD 2023 Sec. V.A; fitted on PCB DMFB electrodes). Health is sensed through a
b-bit sensor H = floor(2^b D): b = 3 in `FrontierChip` (Exps 10-16), b = 2 in tracks S and D
(Elfar TCAD 2022 uses two bits). Alternative parameter set "sim": tau ~ U(0.5, 0.9),
c ~ U(200, 500) (Elfar TCAD 2022 Sec. VII.B).

### 2.5 Sensing-cost chip (`medaroute/sensing.py`, Experiment 17)

| Parameter | Value |
|---|---|
| Chip | 30x30, 12-electrode droplet, 6 fixed reservoir/module sites, 600 jobs per chip life |
| Wear | Elfar law; each actuation cycle adds 1 to n, **each health read adds omega** (omega = 1 default, swept 0, 0.1, 0.3, 1) |
| Sensor | 2-bit |
| Sudden faults | hazard 5e-5 per charge cycle on every electrode (ours); "6x faults" regime multiplies it |
| Regimes | `base` (pcb parameters), `sim_params`, `defects5` (5 % dead at start), `faults_high`, `mismatch_k2` / `mismatch_k05` (true wear curve shape differs from the assumed one), `init_health` (unknown initial health), `init_health_defects`, `size60` (60x60 chip), read-cost sweep `omega*`, period and eta sweeps |
| Belief | per electrode, 24 equal-probability wear-rate bins (lambda = -ln tau / c) plus a "failed" state; updated by accumulated cycles, by quantised reads and by every move's outcome |
| Deadline | 1.5x the least possible time on a fresh chip; usable life = jobs until the share of on-time jobs over the last 50 first drops below 50 % |

### 2.6 Hidden-defect chip (`medaroute/hidden_faults.py`, Experiment 18)

A hidden defect is an electrode that gives no force when actuated but reads as healthy (Elfar
TCAD 2023 Sec. VI.C: "around 5 % of electrodes", not sensed, not given to the router). Shares
0, 2, 5, 10 %; single electrodes (c1) or 2x2 clusters (c2); with or without sudden faults
(5e-5). 30x30 chip, 400 jobs per chip, Elfar wear. The controller's defect prior is 5 % (swept 1 %
and 20 %).

### 2.7 Multi-droplet chips (`medaroute/multi.py`, Experiments 8, 12, 13, 19, 20, 24, 31)

2, 3 or 4 droplets on a 20x20 (Exp 8), 30x30 or 40x40 (Exp 20) blockage chip. Droplets must keep
at least one free electrode between them (Keszocze's fluidic constraint; Exp 8: centres at least 4
apart). They run on a common clock; 4 moves + wait. A task succeeds only when **every** droplet has
arrived (and no two droplets came too close). Deadline 1.5x (Exps 12-13) or 2x (benchmark) the
longest single-droplet least time.

### 2.8 Liang et al.'s simulator, used unchanged (`medaroute/liang_env.py`, Experiments 21, 22, 29)

Their `meda.py` is downloaded at commit `e0ba12a5ae85ea98d5a4dee9d21bb9c51510a675` (Apache-2.0)
into `data/liang_meda_env/` and never edited. 30x60 chip, 7x7 droplets (radius 3), moves of 3
electrodes (2 diagonally), wear tau^floor(n/50) with tau ~ U[0.6, 1) on a fraction `per_degrade`
(0, 0.5, 1.0) of electrodes, step limit w + l = 90, contamination when two droplets are closer than
1.5 (r_i + r_j). One fresh chip per run, 2,000 games in a row on it. Our reshaping extension
(Exp 22) adds shapes 7x7, 6x8, 8x6, 5x10, 10x5 as extra actions without editing their file.

## 3. Time budgets used everywhere

| Budget | Value |
|---|---|
| Deadline (single droplet, sequences) | 1.5 x the least possible time on a fresh chip with the track's droplet model |
| Deadline (multi-droplet benchmark track) | 2 x the longest single-droplet least time (Exp 24) |
| Eventual | 10 x the least time |
| Liang track | their own step limit (90) |
| Deadline rule (v1.0) | on time = delivered and `t <= ceil(s T)` (Exp 25) |

## 4. Physical effects that are not modelled

No volume change on mixing, no evaporation, no electrode-level electrical model, no droplet
splitting, no measured MEDA wear data, no real-time limit on decisions (decision time is
reported, not limited).
