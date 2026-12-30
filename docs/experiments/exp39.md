# Experiment 39: A health map for the Liang 2021 policy

[<- Experiment 38](exp38.md) · [All experiments](README.md) · [Experiment 40 ->](exp40.md)

| | |
|---|---|
| **In one line** | A health map for the Liang 2021 policy |
| **Type** | Negative result |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | no script of its own: run with existing scripts or `python -m medabench.score` options, see the write-up |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (13): a health map for the Liang 2021 policy (Experiment 39), a negative result

What was done
- `LiangHealthEnv` / `liang2021-health`: Liang's shared policy with a fourth input channel holding the electrode
  health, trained on Liang's chips where half the chips also have 10-50 % blocked electrodes (health 0), so that the
  map is worth reading. Two stages of 3 million steps each (the second continues from the first); held-out success on
  its own chip distribution 0.465 after stage 1 and 0.830 after stage 2 (logs `results/benchmark/training/
  liang2021-health*.csv`; model `medabench/models/liang2021-health.pt`).
- Scored on track M (3:1) and M-2to1 with the medabench executor.

Results (headline at 2 T, difference to joint planning; eventual success in the stress tier; time relative to joint)
  | router | M | M-2to1 | stress eventual (M) | time / joint (M) |
  |---|---|---|---|---|
  | Liang 2021 (rebuilt) | 4.0 % | 4.9 % | 31.1 % | 1.77 |
  | Liang 2021 + health map | 0.2 % | 0.5 % | 2.8 % | 2.57 |
- Delivered at 2 droplets, 40 % blocked: 151 of 200 with the health map against 195 without; no merges in either.

Reading
- Giving the multi-agent policy the health map does not close the gap; it does worse. On its own chips it succeeds in
  83 % of episodes within Liang's step limit (2 (W + H) moves per droplet), but it takes about 140 moves per episode,
  so with shape-dependent move durations it runs out of the benchmark's 10 T budget. This is the same pattern as
  the DRL router of Exp 38: the learned policies reach the goal under a generous step limit and are slow in time.
- Together with Exps 38 and 42: learned step-level control loses to planning on every track we tried, with or
  without health input and with or without a time reward, while learned plan selection (the critic) wins.

Files: `medabench/learned.py` (LiangHealthEnv, liang2021-health), `results/benchmark/{multi-droplet,M-2to1}/liang2021-health.*`.
