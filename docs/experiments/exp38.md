# Experiment 38: Time-aware reward for the Elfar 2023 policy

[<- Experiment 37](exp37.md) · [All experiments](README.md) · [Experiment 39 ->](exp39.md)

| | |
|---|---|
| **In one line** | Time-aware reward for the Elfar 2023 policy |
| **Type** | Negative result |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp38_time_reward.py`](../../experiments/exp38_time_reward.py) |
| **Library code** | [`medabench/learned.py`](../../medabench/learned.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/benchmark/training`](../../results/benchmark/training), [`results/time_reward/SUMMARY.md`](../../results/time_reward/SUMMARY.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (4): time-aware reward for the Elfar 2023 policy (Experiment 38), a negative result

What was done
- `ElfarTimeEnv`: Elfar's training environment with one change, a reward of -0.01 per time step of electrode moves
  (shape-dependent durations, failed attempts included). Same chips, observation, actions, network and PPO settings;
  2 million steps; model selection on held-out chips by success, then mean routing time (held-out success 0.975,
  about 30 actions per episode). Model `medabench/models/elfar2023-time.pt`, log `results/benchmark/training/`.
- Part 1, benchmark (V tracks, 2:1): the time-aware policy is not better. Headline 3.9 % (V-soft), 5.3 % (V-hard),
  4.7 % (V-soft-elfar), 3.5 % (V-hard-elfar) against 5.8, 6.7, 6.7, 4.2 % for the original rebuild; its routes are
  slower relative to health-aware A* (1.66 against 1.50 on V-soft).
- Part 2, on Elfar et al.'s own chip distribution (300 held-out chips never used in training or selection), same
  executor and dice:

  | router | on time (1.5 T) | delivered (10 T) | median time / T |
  |---|---|---|---|
  | elfar2023 (rebuilt) | 13.3 % | 96.7 % | 2.14 |
  | elfar2023-time | 12.3 % | 96.0 % | 2.33 |
  | health-aware A* | 37.0 % | 100.0 % | 1.72 |
  | health + time, fixed shape | 36.0 % | 100.0 % | 1.73 |
  | ours (health- and velocity-aware reshaping) | 42.0 % | 100.0 % | 1.63 |
  | A* | 18.0 % | 85.7 % | 2.27 |

Reading
- The gap is not a distribution shift: on its own training chips the rebuilt policy delivers 96.7 % of droplets,
  in line with the success the paper reports, but meets the 1.5 T deadline on only 13.3 %, a third of health-aware
  A*. A success-only metric (delivered within the step limit) hides this; the benchmark's deadline shows it.
- Rewarding time does not help with this action design (multi-step moves along one direction, the action ends at
  the first failed electrode move). A stronger policy would need another action space or planning inside the
  policy; we report the time-aware variant as a negative result and keep the paper-faithful rebuild on the board.

Files: `medabench/learned.py` (ElfarTimeEnv, elfar2023-time), `experiments/exp38_time_reward.py`,
`results/time_reward/SUMMARY.md`, `results/benchmark/V-*/elfar2023-time.*`.

## Protocol as documented in the script

`experiments/exp38_time_reward.py`:

```text
Experiment 38: does a time-aware reward close the gap between deep RL and the planners?

Part 1 (benchmark): the Elfar 2023 policy retrained with one change to its reward, a cost per time step
of electrode moves (medabench/learned.py ElfarTimeEnv, model elfar2023-time.pt), scored on the four
2:1 V tracks by experiments/exp34_published_routers.py.

Part 2 (on the paper's own chips): 300 held-out chips of Elfar et al.'s training distribution
(seeds 2,000,000 + j, never used in training or model selection), routed by both policies and by
the planners, on the same executor and dice. This separates the two possible causes of the
benchmark gap: the objective (time vs moves) and the chip distribution (the benchmark's blockage
chips are unlike the paper's chips). Deadline 1.5 T with T the least time of the 3x4 droplet with
the 2:1 library, health ignored.

    python experiments/exp38_time_reward.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp38_time_reward.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp38_time_reward.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/benchmark/training` (10 files): `elfar2023-time.csv`, `elfar2023-time_heldout.csv`, `elfar2023.csv`, `liang2021-health.csv`, `liang2021-health_heldout.csv`, `liang2021-health_stage2.csv`, `liang2021-health_stage2_heldout.csv`, `liang2021.csv`, `liang2021_mild.csv`, `liang2021_mild_heldout.csv`
