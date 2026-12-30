# Experiment 31: Track ML through the runner (4 droplets, 40x40)

[<- Experiment 30](exp30.md) · [All experiments](README.md) · [Experiment 32 ->](exp32.md)

| | |
|---|---|
| **Question** | Do the large multi-droplet tasks reproduce Exp 20's joint-plan baseline, and how big is the coordination gain? |
| **Result** | 600/600 tasks identical. With 4 droplets joint planning leads sequential routers by 25-38 pts (k4, 40 % blocked: 74 % vs 36 %). |
| **Type** | Benchmark method / reproduction step |
| **When** | 23 Dec 2026 (phase: Benchmark) |
| **Scripts** | [`experiments/exp31_ml_runner.py`](../../experiments/exp31_ml_runner.py) |
| **Library code** | [`medaroute/runner.py`](../../medaroute/runner.py), [`medaroute/rl_multi.py`](../../medaroute/rl_multi.py), [`medaroute/multi.py`](../../medaroute/multi.py) |
| **Results** | [`results/runner_ml/`](../../results/runner_ml/) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)); laptop paths are where files were written on the project laptop._

### Research log, 2026-12-23 (12): Experiment 31, track ML through the runner (reproduces Exp 20's joint-plan baseline)

Backlog item: Q2b (done: every frozen per-task and sequence track except A now runs through the
runner) and R2 / R3 for ML.

What was done
- `runner.run_ML` (the four Exp 24 reference routers on the large multi-droplet tasks) and
  `runner.exp20_joint_baseline` (Exp 20's "Joint plan (Exp 13)" test value: 8 test dice,
  `rl_multi` executor, 1.5x budget). `experiments/exp31_ml_runner.py`, 702 s on 14 processes.
  The leaderboard now has track ML. Test added.

Numbers (`results/runner_ml/SUMMARY.md`)
- **600 of 600** frozen ML tasks give Exp 20's stored joint-plan test value exactly.
- v1.0 (2x, `t <= D`) on-time per setting (4 droplets on 30x30 / 3 droplets on 40x40):

| Router | k4 b0.2 | k4 b0.3 | k4 b0.4 | k3/40 b0.2 | k3/40 b0.3 | k3/40 b0.4 |
|---|---|---|---|---|---|---|
| Joint planning + joint re-planning | 98 % | 91 % | 74 % | 100 % | 98 % | 86 % |
| Sequential reshaping (Exp 12) | 61 % | 49 % | 36 % | 91 % | 85 % | 59 % |
| Health-aware A* (fixed shape), sequential | 61 % | 40 % | 27 % | 89 % | 71 % | 47 % |
| Shiro 2022, sequential | 67 % | 48 % | 25 % | 88 % | 75 % | 49 % |

  Headline (the only medium setting, k4 b0.4): joint planning 74.0 %, sequential reshaping 36.0 %
  (-38.0 [-49.0, -27.0] pts), health-aware A* 27.0 %, Shiro 2022 25.0 % (-49.0 [-59.0, -38.0]).
  Every router delivers every droplet eventually on >= 98 % of tasks.

What this means / caveats
- With 4 droplets, joint planning's lead over the sequential routers grows to 25-38 pts (30x30),
  against 10.9 pts on track M (2-3 droplets): coordination matters more as the chip gets crowded.
- **Tier rule weakness:** the tier is set by the BEST router, so 5 of the 6 ML settings are "easy"
  (joint planning >= 85 %) although the sequential routers are at 25-67 % there. The headline then
  rests on one setting of 100 tasks (wide CIs). For v1.1: add denser ML levels (0.5-0.7), or tier
  by the median reference router. Not changed for v1.0 here.

Files: `medaroute/runner.py`, `tests/test_runner.py`, `experiments/exp31_ml_runner.py`,
`experiments/build_leaderboard_v1.py`, `benchmark/LEADERBOARD.md`; `results/runner_ml/`.

Next step: R1 (wrap the learned routers: PPO agents, Liang MARL, the Exp 20 plan critic) or Q3 (pip
package and command-line runner `medabench run`), and the tier-rule question above.

## Protocol as documented in the script

`experiments/exp31_ml_runner.py`:

```text
Experiment 31 - Track ML (4 droplets on 30x30, 3 droplets on 40x40; the Exp 20 test tasks)
through the benchmark runner.

Part 1, reproduction: the Exp 20 test value "Joint plan (Exp 13)" (mean success over 8 test dice,
rl_multi executor, 1.5x budget) of all 600 frozen ML tasks, against
results/rl_multi/k4_s30/test_results.jsonl and k3_s40/test_results.jsonl.
Part 2, v1.0: the four Exp 24 reference routers on all 600 tasks (eventual budget 10 T), scored
with the v1.0 rule at 2x (the multi-droplet deadline), reference joint planning.

  python experiments/exp31_ml_runner.py [--workers 14]
Outputs: results/runner_ml/
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp31_ml_runner.py [--workers 14]
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp31_ml_runner.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |

## Result files in the repository

- `results/runner_ml/` (6 files): `ML_results.csv`, `ML_scored_leaderboard.csv`, `ML_scored_per_setting.csv`, `ML_scored_table.txt`, `SUMMARY.md`, `run_log.txt`
