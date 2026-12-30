# Experiment 96: The small search limit with four droplets

[<- Experiment 95](exp95.md) · [All experiments](README.md) · [Experiment 97 ->](exp97.md)

| | |
|---|---|
| **In one line** | The small search limit with four droplets |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | no script of its own: run with existing scripts or `python -m medabench.score` options, see the write-up |
| **Results** | [`results/m_hard/Mk4_nodes5_long.csv`](../../results/m_hard/Mk4_nodes5_long.csv) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (61): the small search limit with four droplets (Experiment 96)

`joint-hv-nodes-5` on M-k4 (4 droplets, 30-50 % blocked, one die), all three settings:
  | router | on time | vs joint planning |
  |---|---|---|
  | joint planning, CBS limit 5 | 65.7 % | -1.0 [-3.0, +1.0] |
  | joint planning (ours, limit 120) | 66.7 % | +0.0 |
  | joint-on-time | 69.3 % | +2.7 [-0.3, +5.7] |
  | sequential reshaping (ours) | 34.0 % | -32.7 [-38.7, -26.7] |
Scoring took 84 s on four cores.

What this says
- Even with four droplets, where the joint search has the most conflicts to resolve, a 5-node limit is within
  noise of 120 (-1.0). Across M, M-hard and M-k4 the search depth is not what makes joint planning win.

Files: `results/benchmark/M-k4/joint-hv-nodes-5.*`, `results/m_hard/Mk4_nodes5_long.csv`.
