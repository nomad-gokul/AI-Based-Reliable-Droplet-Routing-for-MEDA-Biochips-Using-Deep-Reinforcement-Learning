# Experiment 71: Pilot, a wider candidate set for the deadline-aware plan choice

[<- Experiment 70](exp70.md) · [All experiments](README.md) · [Experiment 72 ->](exp72.md)

| | |
|---|---|
| **In one line** | Pilot, a wider candidate set for the deadline-aware plan choice |
| **Type** | Negative result |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | no script of its own: run with existing scripts or `python -m medabench.score` options, see the write-up |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (36): pilot, a wider candidate set for the deadline-aware plan choice (Experiment 71, negative)

`joint-on-time-wide` (`medabench/multi.py`): candidates built under three step costs (expected time, time only,
health only), each with CBS and every droplet order, then the same exact on-time choice. Pilot, 40 tasks x 5 dice:
2 droplets at 40 %: 85.5 % against joint-on-time 86.0 %; 3 droplets at 40 %: 81.5 % against 80.5 %. No gain, 3 x the
planning time; plans built with the expected-time cost already contain the best choices. Refactor check:
joint-on-time with the new `_candidates` method reproduces the stored Exp 61 per-task results exactly.
