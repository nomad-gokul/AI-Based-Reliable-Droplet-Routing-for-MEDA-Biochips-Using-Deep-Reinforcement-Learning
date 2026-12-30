# Experiment 61: Choosing the joint plan for the deadline

[<- Experiment 60](exp60.md) · [All experiments](README.md) · [Experiment 62 ->](exp62.md)

| | |
|---|---|
| **In one line** | Choosing the joint plan for the deadline |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp61_joint_on_time.py`](../../experiments/exp61_joint_on_time.py) |
| **Library code** | [`medabench/multi.py`](../../medabench/multi.py), [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/joint_on_time`](../../results/joint_on_time) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (24): choosing the joint plan for the deadline (Experiment 61)

New router `joint-on-time` (`medabench/multi.py`): candidate joint plans are the CBS plan and prioritised
space-time plans in every droplet order (all with our step cost); it keeps the one with the highest exact
probability that every droplet arrives by the deadline (computed by `_plan_on_time` from the public v1.0 rule,
2 x the least time of the slowest droplet). Execution and re-planning unchanged. Same tasks and dice seeds as the
5-dice joint planning numbers of Exp 60:
  | setting | joint planning | joint-on-time | gain | chosen plan's exact value | CBS plan kept |
  |---|---|---|---|---|---|
  | 2 droplets, 40 % | 84.7 % | 85.9 % | +1.2 | 86.7 % | 82 % |
  | 2 droplets, 50 % | 47.8 % | 48.9 % | +1.1 | 53.3 % | 82 % |
  | 2 droplets, 60 % | 16.2 % | 16.9 % | +0.7 | 17.3 % | 90 % |
  | 3 droplets, 40 % | 77.8 % | 81.7 % | +3.9 | 87.0 % | 62 % |
  | 3 droplets, 50 % | 38.0 % | 41.3 % | +3.3 | 46.0 % | 67 % |
  | 3 droplets, 60 % | 9.6 % | 9.2 % | -0.4 | 10.9 % | 78 % |
  | headline | 45.7 % | 47.3 % | +1.6 [+1.0, +2.2] | | |

What this says
- Picking the plan by its on-time probability rather than its expected time gains +1.6 points on M (significant),
  up to +3.9 with 3 droplets, where the order between droplets matters most. It needs no learning and a few
  extra space-time searches per task.
- It recovers about a third of the detour gap of Exp 60 (5.4 points). The chosen plans' exact values sit 1-5 points
  above what is measured, which is the execution loss (failed moves delaying the droplets planned after them).
- Frozen board (1 die, Exp 34 tiers): 46.7 % against 45.1 % for joint planning, +1.6 [+0.4, +2.7] points, the same
  gain as with 5 dice. It is the new best router on M. Cost: about 4x the scoring time of joint planning (one
  space-time search per droplet order).
- M-2to1 (Elfar's 2:1 shapes, frozen board, 1 die): 50.9 % against 48.9 %, +2.0 [+0.7, +3.3] points. The gain holds
  with either shape library.

Files: `medabench/multi.py` (JointOnTime, _plan_on_time), `experiments/exp61_joint_on_time.py`,
`results/joint_on_time/`, test in `tests/test_benchmark.py`.

## Protocol as documented in the script

`experiments/exp61_joint_on_time.py`:

```text
Experiment 61: choosing the joint plan by its exact on-time probability (track M).

`joint-on-time` (medabench/multi.py) builds the CBS plan and prioritised space-time plans in every droplet
order, and keeps the one with the highest exact probability that all droplets arrive by the deadline
(Experiment 60's per-droplet values, multiplied). Measured with 5 dice per task on the headline settings of M,
paired with joint planning's 5-dice results from Experiment 60 (same tasks, same dice seeds).

    python experiments/exp61_joint_on_time.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp61_joint_on_time.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp61_joint_on_time.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/joint_on_time` (4 files): `M-2to1_board_long.csv`, `M_board_long.csv`, `SUMMARY.md`, `joint_on_time.npy`
