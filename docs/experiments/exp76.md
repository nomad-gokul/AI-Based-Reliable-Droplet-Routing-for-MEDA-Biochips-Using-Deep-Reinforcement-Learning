# Experiment 76: Pilot, re-planning after waits

[<- Experiment 75](exp75.md) · [All experiments](README.md) · [Experiment 77 ->](exp77.md)

| | |
|---|---|
| **In one line** | Pilot, re-planning after waits |
| **Type** | Negative result |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | no script of its own: run with existing scripts or `python -m medabench.score` options, see the write-up |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (41): pilot, re-planning after waits (Experiment 76, negative)

`joint-on-time-replan` (`medabench/multi.py`): joint-on-time that, once a droplet has waited 3 time steps for the
planned order while no droplet is moving, re-plans from where the droplets are with the same deadline-aware choice
for the time left. Pilot, 40 tasks x 5 dice: 3 droplets at 40 %: 77.5 % against 80.5 %; 2 droplets at 50 %: 48.0 %
against 47.0 %. No gain. As Exp 60's probe found, droplets rarely wait on each other, so the execution loss is not
idle waiting that a re-plan could recover; it is the planned order itself delaying the droplets after a failed move.
