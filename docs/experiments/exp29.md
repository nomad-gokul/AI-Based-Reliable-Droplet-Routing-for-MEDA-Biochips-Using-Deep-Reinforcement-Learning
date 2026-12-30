# Experiment 29: Tracks LG and L through the runner

[<- Experiment 28](exp28.md) · [All experiments](README.md) · [Experiment 30 ->](exp30.md)

| | |
|---|---|
| **Question** | Do Liang meda-env games and lifetime runs reproduce, and what are the v1.0 scores? |
| **Result** | 90/90 chip runs (180,000 games) identical to Exp 21. Track L under 2:1: reshaping +10.1 pts (simple) / +3.2 (Elfar) over fixed-shape health-aware A*; wear anticipation worse everywhere (dropped). LG degrade 0.5: health awareness +1.1 pts. |
| **Type** | Benchmark method / reproduction step |
| **When** | 23 Dec 2026 (phase: Benchmark) |
| **Scripts** | [`experiments/exp29_lg_l_runner.py`](../../experiments/exp29_lg_l_runner.py) |
| **Library code** | [`medaroute/runner.py`](../../medaroute/runner.py), [`medaroute/lifetime_wear.py`](../../medaroute/lifetime_wear.py), [`medaroute/liang_env.py`](../../medaroute/liang_env.py) |
| **Results** | [`results/runner_lg_l/`](../../results/runner_lg_l/) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)); laptop paths are where files were written on the project laptop._

### Research log, 2026-12-23 (9): Experiment 29, tracks LG and L through the runner (reproduction and v1.0)

Backlog item: Q2b (LG and L done in the runner; R and ML remain) and R2 / R3 for these tracks.

What was done
- `medaroute/lifetime_wear.py`: Exp 11's wearing chip and four routers as package code (the runner
  must not import experiment scripts). `runner.run_LG`: Liang et al.'s meda-env, unchanged, over a
  chip's 2,000 frozen games. Both plug into `runner.run_sequence`.
- Exp 29 part 1: every Exp 21 planner game re-run through the runner, compared game by game (clean
  success and steps) with Exp 21's `games.csv` (read from the meda-liang worktree).
- Exp 29 part 2 (v1.0): LG degrade 0.5 (new setting; Exp 21 ran only 0.0 and 1.0), n = 2, 3, 4,
  5 chips x 3 routers x 2,000 games; L simple and elfar, chips 2-11, 4 routers, first 1,000 jobs,
  2:1 shapes, deadline T_r2, eventual budget 10 T. Tests: L against Exp 11 per job (both wear
  models), LG against Exp 21 per game.
- Fixed: router names with `*` cannot be Windows file names; the first part-2 run crashed when
  caching "Health-aware A* (fixed shape)". Cache names are now sanitised (135 cached files renamed);
  no finished run was lost.

Numbers
- **Part 1: 90 of 90 chip runs (180,000 games) identical game by game** to Exp 21 (n = 2, 3, 4 x
  degrade 0.0, 1.0 x 5 chips x 3 routers). Time 31-271 s per setting on 14 processes.
- L v1.0 (`results/runner_lg_l/L_v1_*_table.txt`; vs health- and velocity-aware reshaping):

| Router | simple: on-time | vs ref, pts | life | Elfar: on-time | vs ref, pts | life |
|---|---|---|---|---|---|---|
| Health- and velocity-aware reshaping | 48.3 % | - | 356 | 25.7 % | - | 270 |
| + wear anticipation | 47.3 % | -1.0 [-1.9, -0.2] | 327 | 16.8 % | -8.9 [-10.2, -7.5] | 170 |
| Health-aware A* (fixed shape) | 38.2 % | -10.1 [-10.9, -9.3] | 261 | 22.4 % | -3.2 [-3.9, -2.5] | 236 |
| Shiro 2022 | 35.6 % | -12.7 [-14.1, -11.3] | 250 | 19.5 % | -6.2 [-6.7, -5.6] | 210 |

- LG v1.0, degrade 0.5 (clean success; vs health-aware planner): pooled over n = 2, 3, 4 (15 chips):
  health-aware planner 67.9 %, health-blind planner 66.8 % (-1.1 [-1.6, -0.6]), Liang static router
  32.0 % (-35.8 [-36.4, -35.2]). n = 2: 89.4 / 88.7 / 64.7 %; n = 4: 45.6 / 44.4 / 6.2 %.

What this means
- **Our reshaping router keeps a clear lead on track L under the realistic 2:1 rule:** +10.1 pts
  (simple wear) and +3.2 pts (Elfar wear) over fixed-shape health-aware A*. That is close to Exp 26's
  ratio-2 numbers (+8.3 and +2.9 with the old deadline and budget), now with the v1.0 deadline and
  eventual budget.
- **Wear anticipation is dropped as a contribution:** worse than plain reshaping in all four
  measurements (P2b, Exp 26, here), and under Elfar wear even worse than fixed-shape A*.
- On LG, health awareness adds a small but significant 1.1 pts at degrade 0.5.

Files: `medaroute/lifetime_wear.py`, `medaroute/runner.py`, `tests/test_runner.py`,
`experiments/exp29_lg_l_runner.py`; `results/runner_lg_l/` (job and chip-end files, scored
tables, summaries, logs). Cache (laptop only): `C:\Users\Gokul\meda-research\results\runner_seq\cache\`.

Next step: runner for R (Exp 9) and ML (Exp 20 joint plans); then R1 (all routers behind one
interface) and a leaderboard page that collects every track's v1.0 table.

## Protocol as documented in the script

`experiments/exp29_lg_l_runner.py`:

```text
Experiment 29 - Tracks LG (Liang meda-env) and L (lifetime wear) through the benchmark runner
(backlog Q2b / R3).

Part 1, reproduction:
  LG  every Exp 21 planner game (n = 2, 3, 4 droplets x degrade 0.0, 1.0 x chips 0-4 x 3 routers
      x 2,000 games) against Exp 21's games.csv (read from the meda-liang worktree), game by game
      (clean success and steps).
Part 2, benchmark v1.0:
  LG  the new degrade 0.5 settings (n = 2, 3, 4), 5 chips x 3 routers x 2,000 games
  L   simple and elfar wear, chips 2-11, the 4 Exp 11 routers, the first 1,000 jobs (Exp 11's
      length), 2:1 shapes, deadline T_r2, eventual budget 10 T
  scored with medaroute.seq_scoring (bootstrap over chips).
Every chip run is cached in results/runner_seq/cache/ (laptop only).

  python experiments/exp29_lg_l_runner.py [--workers 14] [--part 1 2]
Outputs: results/runner_lg_l/
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp29_lg_l_runner.py [--workers 14] [--part 1 2]
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp29_lg_l_runner.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |
| `--part` | `[1, 2]` | int (nargs +) |  |

## Result files in the repository

- `results/runner_lg_l/` (28 files): `LG_v1_end.csv`, `LG_v1_jobs.csv`, `LG_v1_n2_d0.5_per_setting.csv`, `LG_v1_n2_d0.5_pooled.csv`, `LG_v1_n2_d0.5_table.txt`, `LG_v1_n3_d0.5_per_setting.csv`, `LG_v1_n3_d0.5_pooled.csv`, `LG_v1_n3_d0.5_table.txt`, `LG_v1_n4_d0.5_per_setting.csv`, `LG_v1_n4_d0.5_pooled.csv`, `LG_v1_n4_d0.5_table.txt`, `LG_v1_pooled_per_setting.csv`, `LG_v1_pooled_pooled.csv`, `LG_v1_pooled_table.txt`, `L_v1_elfar_per_setting.csv`, `L_v1_elfar_pooled.csv`, `L_v1_elfar_table.txt`, `L_v1_end.csv`, `L_v1_jobs.csv`, `L_v1_pooled_per_setting.csv`, `L_v1_pooled_pooled.csv`, `L_v1_pooled_table.txt`, `L_v1_simple_per_setting.csv`, `L_v1_simple_pooled.csv`, `L_v1_simple_table.txt`, `SUMMARY_part2.md`, `run_log.txt`, `run_log_part2.txt`
