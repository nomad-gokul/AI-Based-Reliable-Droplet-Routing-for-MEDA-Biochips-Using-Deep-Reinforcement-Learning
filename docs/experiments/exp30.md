# Experiment 30: Track R through the runner (reproduces Exp 9)

[<- Experiment 29](exp29.md) · [All experiments](README.md) · [Experiment 31 ->](exp31.md)

| | |
|---|---|
| **Question** | Does track R reproduce Exp 9, and what is its v1.0 score? |
| **Result** | 68/68 rows identical. v1.0: health-aware reshaping A* 49.5 % vs health-aware A* 20.4 % (+29.1 pts). |
| **Type** | Benchmark method / reproduction step |
| **When** | 23 Dec 2026 (phase: Benchmark) |
| **Scripts** | [`experiments/exp30_r_runner.py`](../../experiments/exp30_r_runner.py) |
| **Library code** | [`medaroute/reshape9.py`](../../medaroute/reshape9.py), [`medaroute/runner.py`](../../medaroute/runner.py) |
| **Results** | [`results/runner_r/`](../../results/runner_r/) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)); laptop paths are where files were written on the project laptop._

### Research log, 2026-12-23 (10): Experiment 30, track R through the runner (reproduces Exp 9)

Backlog item: Q2b (R done; only ML remains) and R2 / R3 for track R.

What was done
- `medaroute/reshape9.py`: Exp 9's chip, planner and executor as package code; `runner.run_R`.
- `experiments/exp30_r_runner.py`: all 17 frozen R settings x 300 tasks x 4 routers (15 s on 14
  processes), compared with Exp 9's stored counts and scored with the v1.0 rule. Test added.

Numbers (`results/runner_r/SUMMARY.md`)
- **68 of 68** setting x router rows equal Exp 9 (on-time with `<=`, eventual). Exp 9's executor,
  like Exp 6's env, counts arrival on the last allowed step, so `<=` was its rule too.
- v1.0 score (1.5x; tiers easy 8, medium 4, hard 2, stress 3; medium + hard on-time, vs health-aware
  A*): health-aware reshaping A* 49.5 % (+29.1 [+27.1, +31.1]), reshaping A* 27.6 % (+7.2
  [+5.2, +9.1]), health-aware A* 20.4 %, A* 11.2 % (-9.2 [-10.5, -7.9]). Paired time of health-aware
  reshaping: 0.863 [0.852, 0.873] of the reference's.

Caveat (realism): Exp 9's shapes are 3x3, 2x4 and 4x2. They respect Elfar's 2:1 rule but do not keep
the droplet's volume (9 against 8 electrodes). Tracks L, S, D use the volume-keeping library. The
paper should present R as a "shape flexibility" stress test, not as a physical droplet model, or a
v1.1 R track should use 3x4 / 4x3.

Files: `medaroute/reshape9.py`, `medaroute/runner.py`, `tests/test_runner.py`,
`experiments/exp30_r_runner.py`; `results/runner_r/`.

Next step: a v1.0 leaderboard page that collects every track's scored table (B, R, M, D, S, L, LG),
then the ML runner (Exp 20) and R1.

## Protocol as documented in the script

`experiments/exp30_r_runner.py`:

```text
Experiment 30 - Track R (reshaping under blockage, Exp 9) through the benchmark runner.

All 17 frozen R settings (soft b = 0.1-0.9, hard b = 0.02-0.20) x 300 tasks x Exp 9's four
routers, one run per task with the eventual budget; compared with Exp 9's stored counts
(results/reshaping/reshaping_results_{soft,hard}.csv) and scored with the v1.0 rule.

  python experiments/exp30_r_runner.py [--workers 14]
Outputs: results/runner_r/
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp30_r_runner.py [--workers 14]
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp30_r_runner.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |

## Result files in the repository

- `results/runner_r/` (6 files): `R_results.csv`, `R_scored_leaderboard.csv`, `R_scored_per_setting.csv`, `R_scored_table.txt`, `SUMMARY.md`, `run_log.txt`
