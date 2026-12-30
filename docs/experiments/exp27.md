# Experiment 27: Benchmark runner reproduces Exps 6 and 24 (tracks B, M)

[<- Experiment 26](exp26.md) · [All experiments](README.md) · [Experiment 28 ->](exp28.md)

| | |
|---|---|
| **Question** | Does the new benchmark runner give exactly the stored results? |
| **Result** | Track B 54/54 rows and track M 12,800/12,800 task results identical. Found that Exp 6 already used t <= D. |
| **Type** | Benchmark method / reproduction step |
| **When** | 23 Dec 2026 (phase: Benchmark) |
| **Scripts** | [`experiments/exp27_runner_check.py`](../../experiments/exp27_runner_check.py) |
| **Library code** | [`medaroute/runner.py`](../../medaroute/runner.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/tasksets.py`](../../medaroute/tasksets.py) |
| **Results** | [`results/runner_check/`](../../results/runner_check/) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)); laptop paths are where files were written on the project laptop._

### Research log, 2026-12-23 (6): Q2, benchmark runner for tracks B and M; reproduces Exp 6 and Exp 24 exactly (Experiment 27)

Backlog item: Q2 (first part done: runner for B and M; the rest split off as Q2b). Also the first
part of R3.

What was done
- `medaroute/runner.py`: runs routers on the frozen task sets and writes the long results format
  of `medaroute/scoring.py` (track, setting, task, router, ok, t, T). Each task is run once with
  the eventual budget (10 T); the scorer computes on-time for any rule. Router interfaces v0:
  track B `planner(env, start, goal) -> actions` (the `routers.ROUTERS` style); track M
  `route(chip, S, G, budget, rng) -> (ok, t)` with the four Exp 24 reference routers. The runner
  loads each task set with its checksum and chip-fingerprint checks. Track M is split into chunks of
  10 tasks for the worker pool (the first run split per setting, and one setting, 3 droplets at
  80 %, kept the run going for most of its 47 min).
- `medaroute/scoring.py`: `on_time(..., rule="<=")` is now the v1.0 default; `rule="<"` reproduces
  the multi-droplet harness of Exps 12-24 (`--rule` on the command line). Tests updated.
- `experiments/exp27_runner_check.py`: all 27 B settings (2 routers) and all 16 M settings
  (4 routers) through the runner, compared with what Exp 6 and Exp 24 stored, then scored with
  the v1.0 rule. B 9 s, M 2,822 s on 14 processes (visible window).
- `tests/test_runner.py`: B reproduces Exp 6 on one setting; M reproduces Exp 24 per task (6 tasks
  x 4 routers). Full suite: 94 passed.

Numbers (`results/runner_check/SUMMARY.md`)
- **Track B: 54 of 54** setting x router rows equal Exp 6's stored on-time and eventual success,
  exactly, with the `<=` rule. With `<` they do not match (for example hard_worn 30 %, health-aware
  A*: 61.7 % instead of the stored 66.0 %).
- **Track M: 12,800 of 12,800** task x router results (ok, t and T) equal Exp 24's per-task file.
- Scored with the v1.0 rule. Track B (1.5x, medium + hard tiers): health-aware A* 45.4 %, A* 13.7 %
  (-31.6 [-33.0, -30.3] pts). Track M (2x): joint planning 45.1 %, sequential reshaping 34.2 %
  (-10.9 [-13.3, -8.5]), health-aware A* 25.9 % (-19.2 [-21.8, -16.5]), Shiro 2022 22.4 %
  (-22.7 [-25.3, -20.0]). The tier counts are the same as under the old rules (B: easy 3, medium 7,
  hard 5, stress 6, excluded 6; M at 2x: 6 / 3 / 3 / 4).

What did not work / corrections
- **Correction to P2 / P2c:** Exp 6 did not use `t < D`. Its env counts a droplet that arrives on the
  last allowed step, so Exp 6's rule was already `t <= D`. Only the multi-droplet harness (Exps
  12-24) used `<`. `benchmark_metrics.md` is corrected.
- S0 (read Kundu et al. TIST 2025) was tried while M ran: the open-access host answered HTTP 429
  (rate limit), nothing downloaded. Still open.

Where today's experiments are saved on the laptop (all under `C:\Users\Gokul\meda-research\`):
- Exp 25: `results\hidden_defects_jobs\` (396 per-job `.npz` in 10 setting folders, rerun.jsonl,
  run_log.txt; the `.npz` are laptop-only) and `results\benchmark_scoring\seq_D_*`
  (`seq_D_jobs.csv` laptop-only).
- Exp 26: `results\aspect_ratio\` (runs.jsonl, SUMMARY.md, summary.csv, run_log.txt,
  240 per-job curves in `curves\`).
- Task sets: `benchmark\tasks\v1.0\` (81 files + manifest.json), build log `results\tasksets_v1\`.
- Exp 27: `results\runner_check\` (B_results.csv, M_results.csv, scored tables, SUMMARY.md,
  run_log.txt).
Everything except the two laptop-only items is also in git.

Files: `medaroute/runner.py`, `tests/test_runner.py`, `experiments/exp27_runner_check.py` (new);
`medaroute/scoring.py`, `tests/test_scoring.py`, `docs/research/benchmark_metrics.md`;
`results/runner_check/`.

Next step: Q2b (runner for R, D, S, L, ML and LG; a Gymnasium environment over the frozen tasks;
a 20-line example router), then R1 (wrap every existing router behind the runner).

## Protocol as documented in the script

`experiments/exp27_runner_check.py`:

```text
Experiment 27 - The benchmark runner reproduces the stored results (backlog Q2 / R3, first part).

Runs medaroute.runner on every frozen task set of track B (27 settings x 300 tasks, A* and
health-aware A*, Exp 6) and track M (16 settings x 200 tasks, the four Exp 24 routers), then
compares with what the experiments stored:
  B: on-time (1.5x) and eventual success per setting and router against
     results/blockage_sweep/blockage_results_{soft_30, soft_30_worn, hard_30_worn}.csv
  M: ok and t of every task and router against results/multi_deadline/per_task.csv (Exp 24)
and scores both tracks with the v1.0 rule (t <= ceil(s T)).

  python experiments/exp27_runner_check.py [--workers 14]
Outputs: results/runner_check/ (long results files, comparison tables, scored leaderboards)
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp27_runner_check.py [--workers 14]
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp27_runner_check.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |

## Result files in the repository

- `results/runner_check/` (10 files): `B_results.csv`, `B_scored_leaderboard.csv`, `B_scored_per_setting.csv`, `B_scored_table.txt`, `M_results.csv`, `M_scored_leaderboard.csv`, `M_scored_per_setting.csv`, `M_scored_table.txt`, `SUMMARY.md`, `run_log.txt`
