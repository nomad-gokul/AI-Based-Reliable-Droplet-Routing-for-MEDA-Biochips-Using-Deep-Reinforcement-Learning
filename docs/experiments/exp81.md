# Experiment 81: Several droplets on chips with walls

[<- Experiment 80](exp80.md) · [All experiments](README.md) · [Experiment 82 ->](exp82.md)

| | |
|---|---|
| **In one line** | Several droplets on chips with walls |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp81_m_hard.py`](../../experiments/exp81_m_hard.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/m_hard`](../../results/m_hard), [`results/benchmark/M-hard`](../../results/benchmark/M-hard) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (46): several droplets on chips with walls (Experiment 81)

New track variant M-hard: 2 or 3 droplets on chips with walls (2-8 %) and graded health as on V-hard, 2:1 shapes,
100 tasks per setting, deadline 2 x, frozen. Tiers from this set's own results (headline settings: 2 droplets at
8 %, 3 droplets at 6 and 8 %); paired bootstrap against joint planning:
  | router | headline on time | vs joint planning |
  |---|---|---|
  | joint, plan chosen for the deadline | 53.0 % | +2.7 [+1.0, +4.7] |
  | joint planning (ours) | 50.3 % | 0 |
  | sequential Shiro 2022 | 29.3 % | -21.0 [-25.7, -16.7] |
  | sequential reshaping (ours) | 28.0 % | -22.3 [-27.3, -17.7] |
  | sequential health-aware A* | 14.3 % | -36.0 [-41.3, -30.7] |

What this says
- With walls, coordinating the droplets matters even more than on soft chips: joint planning is 22 points ahead of
  sequential reshaping (10.4 on M, Exp 70), because droplets meet in the few gaps between walls.
- Reshaping keeps its walled-chip role with several droplets: every reshaping router is far ahead of sequential
  health-aware A* (fixed shape), by 13.7 points and more.
- The deadline-aware plan choice gains here too (+2.7), the fourth multi-droplet setting where it helps.

Files: `medabench/tracks.py` (make_multi hard mode, M-hard), `medabench/tasks/M-hard.json`,
`experiments/exp81_m_hard.py`, `results/m_hard/`, `results/benchmark/M-hard/`.

## Protocol as documented in the script

`experiments/exp81_m_hard.py`:

```text
Experiment 81: several droplets on chips with walls (track variant M-hard: 2 or 3 droplets, 2-8 % walls, graded
health as V-hard, 2:1 shapes, 100 tasks per setting, deadline 2 x). Tiers from this set's own results; paired
bootstrap against joint planning.

    python experiments/exp81_m_hard.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp81_m_hard.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp81_m_hard.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/m_hard` (68 files): `M-hard-r-30x60-alt1_fresh_long.csv`, `M-hard-r-30x60_fresh_long.csv`, `M-hard-r-30x60_rc_long.csv`, `M-hard-r-c2_c2_long.csv`, `M-hard-r-ds_ds_long.csv`, `M-hard-r-elfar-30x60-c2_parts_long.csv`, `M-hard-r-elfar-30x60-ds_parts_long.csv`, `M-hard-r-elfar-30x60_parts_long.csv`, `M-hard-r-elfar-30x60_rc_long.csv`, `M-hard-r-elfar-30x60_real_long.csv`, `M-hard-r-m07_mm_long.csv`, `M-hard-r-m15_mm_long.csv`, `M-hard-r-real-alt1_cycle_long.csv`, `M-hard-r-real-alt1_real_long.csv`, `M-hard-r-real-mh_real_long.csv`, `M-hard-r-real_cycle_long.csv`, `M-hard-r-real_parts_long.csv`, `M-hard-r-real_real_long.csv`, `M-hard-r-s60_long.csv`, `M-hard-r2-alt1_long.csv`, `M-hard-r2_long.csv`, `M-hard-r_c2_long.csv`, `M-hard-r_ds_long.csv`, `M-hard-r_long.csv`, `M-hard-r_mm_long.csv`, `M-hard-r_rc_long.csv`, `M-hard_long.csv`, `M-k4_otf_long.csv`, `M_fixed_shape.md`, `M_fixed_shape_long.csv`, `M_health_only_long.csv`, `M_nodes5_long.csv`, `M_time_only_long.csv`, `Mk4_nodes5_long.csv`, `SUMMARY.md`, `SUMMARY_M-hard-r-s60.md`, `SUMMARY_M-hard-r.md`, `SUMMARY_M-hard-r2-alt1.md`, `SUMMARY_M-hard-r2.md`, `SUMMARY_M-hard-r2_dice.md` ...
- `results/benchmark/M-hard` (20 files): `joint-fixed-shape.json`, `joint-fixed-shape.npz`, `joint-health-only.json`, `joint-health-only.npz`, `joint-hv-reshaping.json`, `joint-hv-reshaping.npz`, `joint-on-time-fast.json`, `joint-on-time-fast.npz`, `joint-on-time-replan.json`, `joint-on-time-replan.npz`, `joint-on-time.json`, `joint-on-time.npz`, `joint-time-only.json`, `joint-time-only.npz`, `seq-health-astar.json`, `seq-health-astar.npz`, `seq-hv-reshaping.json`, `seq-hv-reshaping.npz`, `seq-shiro2022.json`, `seq-shiro2022.npz`
