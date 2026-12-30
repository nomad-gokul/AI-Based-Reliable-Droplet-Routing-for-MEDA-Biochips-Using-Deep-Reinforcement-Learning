# Experiment 62: What a wrong speed model costs

[<- Experiment 61](exp61.md) · [All experiments](README.md) · [Experiment 63 ->](exp63.md)

| | |
|---|---|
| **In one line** | What a wrong speed model costs |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp62_speed_model_mismatch.py`](../../experiments/exp62_speed_model_mismatch.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/speed_model_mismatch`](../../results/speed_model_mismatch) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (25): what a wrong speed model costs (Experiment 62)

New (not a reference router): `hv-reshaping-shiro-model`, our router always planning with Shiro et al.'s
shape-dependent speed. Headline on time against health-aware A* (paired, 95 % CI):
  | track | true speed | router | on time | vs health-aware A* |
  |---|---|---|---|---|
  | V-soft-unit | unit | ours (knows the speed) | 58.3 % | +0.4 [-0.1, +1.1] |
  | V-soft-unit | unit | ours, assuming shape-dependent speed | 49.7 % | -8.2 [-10.4, -6.1] |
  | V-hard-unit | unit | ours (knows the speed) | 44.6 % | +9.7 [+8.4, +11.1] |
  | V-hard-unit | unit | ours, assuming shape-dependent speed | 41.0 % | +6.1 [+4.6, +7.7] |
  | V-soft | shape-dependent | ours (knows the speed) | 47.1 % | +9.6 [+7.2, +11.9] |
  | V-soft | shape-dependent | ours, assuming unit speed | 37.6 % | -0.0 [-0.6, +0.6] |
  | V-hard | shape-dependent | ours (knows the speed) | 52.1 % | +13.9 [+12.2, +15.7] |
  | V-hard | shape-dependent | ours, assuming unit speed | 46.2 % | +8.1 [+6.7, +9.4] |

What this says
- The speed model has to match the chip. Assuming shape-dependent speed on a unit-speed chip without walls puts our
  router 8.2 points BELOW health-aware A*: it takes reshapes and orientations that only pay under that model.
  Assuming unit speed on a shape-dependent chip throws away the whole soft-chip gain (+9.6 -> 0.0).
- With walls, reshaping helps under either model (+6.1 to +13.9), because it opens routes; the speed model then
  decides how much of the gain is kept.
- For the paper: state this as a limitation and a requirement. A real MEDA controller should measure how long a
  move takes for each droplet shape (a few timed moves at start-up) and plan with those durations; the
  benchmark's ChipView already exposes the speed model, so a router can read it rather than assume it.

Files: `medabench/routers.py` (HVReshapingShiroModel), `experiments/exp62_speed_model_mismatch.py`,
`results/speed_model_mismatch/`, `results/benchmark/V-*-unit/hv-reshaping-shiro-model.*`.

## Protocol as documented in the script

`experiments/exp62_speed_model_mismatch.py`:

```text
Experiment 62: what a wrong speed model costs our router.

(1) Chips with unit speed (every step one time step; V-soft-unit, V-hard-unit, Exp 46): our router knowing it
    (hv-reshaping) against our router assuming Shiro et al.'s shape-dependent speed (hv-reshaping-shiro-model).
(2) Chips with shape-dependent speed (V-soft, V-hard, v1.0): our router against the same health-aware
    reshaping planner assuming unit speed (abl-health-reshape, Exp 35).
Tiers from each set's own results (Exp 46 for the unit tracks), paired bootstrap against health-aware A*.

    python experiments/exp62_speed_model_mismatch.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp62_speed_model_mismatch.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp62_speed_model_mismatch.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/speed_model_mismatch` (5 files): `SUMMARY.md`, `V-hard-unit_long.csv`, `V-hard_long.csv`, `V-soft-unit_long.csv`, `V-soft_long.csv`
