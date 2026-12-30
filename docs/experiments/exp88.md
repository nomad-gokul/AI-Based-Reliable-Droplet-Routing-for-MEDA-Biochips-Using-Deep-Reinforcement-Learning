# Experiment 88: Several droplets with walls under Elfar's move model and a 3-bit sensor

[<- Experiment 87](exp87.md) · [All experiments](README.md) · [Experiment 89 ->](exp89.md)

| | |
|---|---|
| **In one line** | Several droplets with walls under Elfar's move model and a 3-bit sensor |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp88_m_hard_elfar.py`](../../experiments/exp88_m_hard_elfar.py) |
| **Library code** | [`medabench/multi.py`](../../medabench/multi.py), [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/m_hard`](../../results/m_hard) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (53): several droplets with walls under Elfar's move model and a 3-bit sensor (Experiment 88)

Track `M-hard-elfar` (`medabench/tracks.py`): the M-hard tasks with Elfar et al.'s frontier move model, routers
planning from a 3-bit health sensor (execution uses the true health). Headline settings, 3 dice per task, paired
task bootstrap against joint planning:
  | router | all tasks | routable tasks | vs joint planning, routable |
  |---|---|---|---|
  | sequential health-aware A* | 7.7 % | 12.7 % | -52.6 [-58.9, -46.2] |
  | sequential reshaping (ours) | 20.7 % | 37.0 % | -28.3 [-34.3, -22.1] |
  | joint planning, fixed shape | 24.2 % | 41.9 % | -23.4 [-29.8, -17.1] |
  | joint planning (ours) | 37.6 % | 65.3 % | +0.0 |

What this says
- The multi-droplet ordering of Exp 86 holds unchanged under the second move model and a coarse sensor: joint
  planning with reshaping first, every gap clear of zero. Frontier moves are harder (65 % vs 87 % on routable tasks).
- With the single-droplet frontier results (Exps 37, 55, 57), every claim now holds on both move models, with and
  without walls, one droplet or several.

Files: `medabench/tracks.py` (M-hard-elfar), `experiments/exp88_m_hard_elfar.py`, `results/m_hard/`.

## Protocol as documented in the script

`experiments/exp88_m_hard_elfar.py`:

```text
Experiment 88: M-hard under Elfar et al.'s frontier move model with a 3-bit health sensor (track M-hard-elfar, same tasks), 3 dice per task, routable tasks only (headline settings of M-hard:
2 droplets at 8 %, 3 droplets at 6 and 8 % walls), paired against joint planning over tasks.

    python experiments/exp88_m_hard_elfar.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp88_m_hard_elfar.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp88_m_hard_elfar.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/m_hard` (68 files): `M-hard-r-30x60-alt1_fresh_long.csv`, `M-hard-r-30x60_fresh_long.csv`, `M-hard-r-30x60_rc_long.csv`, `M-hard-r-c2_c2_long.csv`, `M-hard-r-ds_ds_long.csv`, `M-hard-r-elfar-30x60-c2_parts_long.csv`, `M-hard-r-elfar-30x60-ds_parts_long.csv`, `M-hard-r-elfar-30x60_parts_long.csv`, `M-hard-r-elfar-30x60_rc_long.csv`, `M-hard-r-elfar-30x60_real_long.csv`, `M-hard-r-m07_mm_long.csv`, `M-hard-r-m15_mm_long.csv`, `M-hard-r-real-alt1_cycle_long.csv`, `M-hard-r-real-alt1_real_long.csv`, `M-hard-r-real-mh_real_long.csv`, `M-hard-r-real_cycle_long.csv`, `M-hard-r-real_parts_long.csv`, `M-hard-r-real_real_long.csv`, `M-hard-r-s60_long.csv`, `M-hard-r2-alt1_long.csv`, `M-hard-r2_long.csv`, `M-hard-r_c2_long.csv`, `M-hard-r_ds_long.csv`, `M-hard-r_long.csv`, `M-hard-r_mm_long.csv`, `M-hard-r_rc_long.csv`, `M-hard_long.csv`, `M-k4_otf_long.csv`, `M_fixed_shape.md`, `M_fixed_shape_long.csv`, `M_health_only_long.csv`, `M_nodes5_long.csv`, `M_time_only_long.csv`, `Mk4_nodes5_long.csv`, `SUMMARY.md`, `SUMMARY_M-hard-r-s60.md`, `SUMMARY_M-hard-r.md`, `SUMMARY_M-hard-r2-alt1.md`, `SUMMARY_M-hard-r2.md`, `SUMMARY_M-hard-r2_dice.md` ...
