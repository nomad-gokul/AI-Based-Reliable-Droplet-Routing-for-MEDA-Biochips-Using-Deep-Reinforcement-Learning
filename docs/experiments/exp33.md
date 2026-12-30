# Experiment 33: Exp 7's PPO agents on the benchmark (track B soft12)

[<- Experiment 32](exp32.md) · [All experiments](README.md) · [Experiment 34 ->](exp34.md)

| | |
|---|---|
| **Question** | Do the learned PPO agents of Exp 7 reproduce on the frozen benchmark, and how do they score? |
| **Result** | 99/99 rows reproduce Exp 7. The best learned router (warm-started health-aware PPO) still loses to health-aware A* by about 2 pts; PPO with the health map is no better than without. |
| **Type** | Negative result |
| **When** | 23 Dec 2026 (phase: Benchmark) |
| **Scripts** | [`experiments/exp33_ppo_board.py`](../../experiments/exp33_ppo_board.py) |
| **Library code** | [`medaroute/runner.py`](../../medaroute/runner.py), [`medaroute/blockage.py`](../../medaroute/blockage.py) |
| **Results** | [`results/runner_ppo/`](../../results/runner_ppo/) |

## Notes added when the research was frozen (30 Dec 2026)

- The updated tests for this step (`tests/test_cli.py` for 90 task sets, the soft12 reachability case, `test_ppo_agents_reproduce_exp7_on_soft12`) are committed but were not run before research was frozen. Run `python -m pytest -q` first.

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)); laptop paths are where files were written on the project laptop._

### Research log, 2026-12-23 (15): R1 (part), Exp 7's PPO agents on the benchmark (Experiment 33); T1 submission guide

Backlog item: R1 (PPO agents done; Liang MARL and the Exp 20 plan critic still to wrap) and T1 (draft).

What was done
- Track B sub-track `soft12`: Exp 6's 12x12 soft-blockage tasks (b = 0.1-0.9, 300 each), the chip
  size Exp 7's PPO agents were trained on. Its 9 task-set files were built alone and added to the
  manifest (81 -> 90 files); the other 81 files and their checksums are unchanged.
- `runner.run_B_agents`: Stable-Baselines3 PPO agents on frozen B tasks (the chip is rebuilt as a
  HealthPPOEnv with the same seed). **Fixed during the work:** the warm-started "ego" agent sees the
  steps left before the deadline, so one run with the 10 T budget changed its behaviour (on-time 110
  instead of Exp 7's 117 on one setting). Agents with such observations are now also run with the
  real deadline; on time = that run succeeded.
- `experiments/exp33_ppo_board.py`: A*, health-aware A* and the 9 final Exp 7 agents (3 kinds x 3
  seeds) on all 9 soft12 settings (475 s, 9 processes, visible window). Models read in place from
  the main checkout's `results/health_ppo/models/` (not changed).
- `benchmark/SUBMITTING.md`: how an outside group runs, scores and reports a result (draft).

Numbers (`results/runner_ppo/SUMMARY.md`)
- **99 of 99** setting x router rows equal Exp 7's stored on-time and eventual counts.
- v1.0 score (1.5x, medium + hard tiers, vs health-aware A* 42.7 %): health-aware PPO with warm
  start 40.2-40.6 % (-2.1 to -2.5 pts, CIs exclude 0), PPO with the health map 29.9-34.2 %
  (-8.5 to -12.8), PPO without health 32.3-33.1 % (-9.6 to -10.3), A* 34.0 % (-8.7 [-10.1, -7.3]).
  Seed spread of the warm-started agent is small (b = 0.5: 36.3-39.0 % on time).

What this means
- The best learned router still loses to the planner it imitates (by about 2 pts), and plain PPO with
  the health map is no better than PPO without it. That matches Exp 7, now on the frozen benchmark.

Not done (stopped for the day on Gokul's instruction)
- The updated tests (`tests/test_cli.py` for 90 task sets, the soft12 reachability case,
  `test_ppo_agents_reproduce_exp7_on_soft12`) are committed but were not run today. Run
  `python -m pytest -q` first next time.
- `benchmark/LEADERBOARD.md` does not yet include soft12 / the PPO agents.

Files: `medaroute/tasksets.py`, `medaroute/runner.py`, `experiments/exp33_ppo_board.py`,
`benchmark/tasks/v1.0/B/soft12_*.npz` and `manifest.json`, `benchmark/SUBMITTING.md`,
`tests/test_cli.py`, `tests/test_tasksets.py`, `tests/test_runner.py`; `results/runner_ppo/`.

Next step: run the test suite; add soft12 and the PPO agents to the leaderboard; then the rest of R1
(Liang MARL on LG, the plan critic on ML under one executor) and the tier-rule decision (Q2c).

## Protocol as documented in the script

`experiments/exp33_ppo_board.py`:

```text
Experiment 33 - Learned routers on the benchmark (backlog R1): Exp 7's PPO agents on track B soft12.

Track B soft12 = Exp 6's 12x12 soft-blockage tasks (b = 0.1-0.9, 300 tasks each), the chip size the
PPO agents of Exp 7 were trained on. Routers: A*, health-aware A* and Exp 7's final agents (PPO
without health, PPO with the health map, health-aware PPO with A* warm start; 3 seeds each; models
read from the main checkout's results/health_ppo/models, unchanged). Compared with Exp 7's stored
results/health_ppo/runs_final.csv, then scored with the v1.0 rule.

  python experiments/exp33_ppo_board.py [--workers 9]
Outputs: results/runner_ppo/
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp33_ppo_board.py [--workers 9]
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp33_ppo_board.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `9` | int |  |

## Result files in the repository

- `results/runner_ppo/` (6 files): `B12_results.csv`, `B12_scored_leaderboard.csv`, `B12_scored_per_setting.csv`, `B12_scored_table.txt`, `SUMMARY.md`, `run_log.txt`
