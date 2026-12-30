# Experiment 92: Re-planning after waits does not remove the last deadlocks

[<- Experiment 91](exp91.md) · [All experiments](README.md) · [Experiment 93 ->](exp93.md)

| | |
|---|---|
| **In one line** | Re-planning after waits does not remove the last deadlocks |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | no script of its own: run with existing scripts or `python -m medabench.score` options, see the write-up |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (57): re-planning after waits does not remove the last deadlocks (Experiment 92)

`joint-on-time-replan` (Exp 76) scored on M-hard (one die), routable headline tasks, against joint-on-time:
  | deadline | joint planning | joint-on-time | joint-on-time-replan |
  |---|---|---|---|
  | 1.5 x | 44.2 % (-2.0 [-4.9, +0.4]) | 46.2 % | 46.5 % (+0.3 [-3.7, +4.3]) |
  | 2 x | 87.0 % (-5.0 [-8.8, -1.9]) | 92.0 % | 90.8 % (-1.2 [-3.2, +0.0]) |
  | 3 x | 95.8 % (-0.8 [-2.3, +0.0]) | 96.6 % | 95.8 % (-0.8 [-2.3, +0.0]) |
All three leave the same 5 of 171 routable tasks undelivered.

What this says
- As on M without walls (Exp 76), re-planning after waits buys nothing, and here it does not unlock the 5 residual
  deadlocks either: they come from the plan itself, not from execution drifting off it. joint-on-time stays the
  strongest multi-droplet router; the 3 % residue needs a planner that can search past CBS's node limit.

Files: `results/benchmark/M-hard/joint-on-time-replan.*` (`python -m medabench.score --router joint-on-time-replan
--track M-hard`), analysis inline in this entry (same masks as Exp 87, times as Exp 90).
