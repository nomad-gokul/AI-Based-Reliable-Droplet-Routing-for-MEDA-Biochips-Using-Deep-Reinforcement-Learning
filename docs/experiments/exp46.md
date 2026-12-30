# Experiment 46: Unit speed

[<- Experiment 45](exp45.md) · [All experiments](README.md) · [Experiment 47 ->](exp47.md)

| | |
|---|---|
| **In one line** | Unit speed |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp46_unit_speed.py`](../../experiments/exp46_unit_speed.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/unit_speed`](../../results/unit_speed) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (8): unit speed (Experiment 46): how much of the gain rests on the speed model

Same tasks with every move and reshape taking one time step (tracks V-soft-unit, V-hard-unit, V-hard-elfar-unit;
`ShapeChip.unit_speed`, the A* heuristic uses a step of 1 then). Lead over health-aware A*, headline pts:

  | track | shape-dependent speed | unit speed |
  |---|---|---|
  | V-soft | +9.6 [+7.2, +11.9] | +0.4 [-0.1, +1.1] |
  | V-hard (walls) | +13.9 [+12.2, +15.7] | +9.7 [+8.4, +11.1] |
  | V-hard-elfar | +8.9 [+7.1, +10.7] | +7.4 [+6.0, +8.9] |

- On soft chips (blocked electrodes can be crossed) the whole reshaping gain comes from the speed model: with unit
  speed, health + reshaping is level with health-aware A*. This matches Exp 35 (no gain from health + shape without
  the speed term).
- Where blocked electrodes are walls the gain stays (+9.7, +7.4) with unit speed: there it is reachability
  (Exp 44), which does not depend on how fast a shape moves.
- What a paper can claim: reshaping helps through two separate mechanisms, passing walls (robust to the speed model)
  and choosing a faster orientation (only if speed depends on shape, as Shiro et al. model it). Measuring droplet
  speed per shape on a real chip would settle the second.

Files: `medaroute/shapes.py`, `medabench/api.py`, `medabench/multi.py`, `medabench/tracks.py` (unit_speed),
`experiments/exp46_unit_speed.py`, `results/unit_speed/`.

## Protocol as documented in the script

`experiments/exp46_unit_speed.py`:

```text
Experiment 46: does the reshaping gain depend on the shape-dependent speed model?

Shiro et al.'s speed model (a horizontal move of a w x h droplet takes w time steps, a vertical one h)
is an assumption of the realistic-droplet tracks. Here the same tasks are run with unit speed (every
move and reshape takes one time step; deadlines recomputed): V-soft-unit, V-hard-unit,
V-hard-elfar-unit. With unit speed the time cost equals the step count, so Shiro 2022 = Keszocze 2017
and our router = health + shape; the question is what is left of the reshaping gain. Scored with each
track's own tiers (v1.0 protocol); compared with the shape-dependent-speed tracks of Exp 34.

    python experiments/exp46_unit_speed.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp46_unit_speed.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp46_unit_speed.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/unit_speed` (7 files): `SUMMARY.md`, `V-hard-elfar-unit_long.csv`, `V-hard-elfar_long.csv`, `V-hard-unit_long.csv`, `V-hard_long.csv`, `V-soft-unit_long.csv`, `V-soft_long.csv`
