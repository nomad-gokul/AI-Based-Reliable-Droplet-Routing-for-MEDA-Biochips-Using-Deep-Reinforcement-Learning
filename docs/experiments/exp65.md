# Experiment 65: Pilot, choosing the joint plan by simulated execution

[<- Experiment 64](exp64.md) · [All experiments](README.md) · [Experiment 66 ->](exp66.md)

| | |
|---|---|
| **In one line** | Pilot, choosing the joint plan by simulated execution |
| **Type** | Negative result |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | no script of its own: run with existing scripts or `python -m medabench.score` options, see the write-up |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (28): pilot, choosing the joint plan by simulated execution (Experiment 65, negative)

`joint-on-time-rollout` (`medabench/multi.py`): of the three candidate joint plans with the highest exact on-time
value (Exp 61), keep the one that does best in 8 simulated executions on the sensed model (the router's own random
numbers, the benchmark's executor and dependency rules), to also see delays from the planned order between droplets.
Pilot: 40 tasks of M with 3 droplets at 40 % blocked (the setting with the largest execution gap in Exp 60), 5 dice:
joint-on-time 80.5 %, rollout choice 80.0 %; planning time about 10 x. Not pursued: the exact value already picks
plans whose execution loss is similar, and 8 rollouts are too noisy to separate them. The router stays registered
for reproducibility, not as a reference router.
