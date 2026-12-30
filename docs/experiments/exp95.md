# Experiment 95: The small search limit on the main multi-droplet track

[<- Experiment 94](exp94.md) · [All experiments](README.md) · [Experiment 96 ->](exp96.md)

| | |
|---|---|
| **In one line** | The small search limit on the main multi-droplet track |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | no script of its own: run with existing scripts or `python -m medabench.score` options, see the write-up |
| **Results** | [`results/m_hard/M_nodes5_long.csv`](../../results/m_hard/M_nodes5_long.csv) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (60): the small search limit on the main multi-droplet track (Experiment 95)

`joint-hv-nodes-5` scored on track M (multi-droplet, no walls, v1.0 headline settings, one die):
  | router | on time | vs joint planning |
  |---|---|---|
  | joint planning, CBS limit 5 | 45.3 % | +0.2 [-0.9, +1.4] |
  | joint planning (ours, limit 120) | 45.1 % | +0.0 |
  | sequential reshaping (ours) | 33.7 % | -11.4 [-13.6, -9.3] |
Scoring took 356 s on four cores, against about 2,400 s for the limit-120 ablations of Exp 84.

What this says
- With or without walls, a CBS limit of 5 nodes loses nothing (+0.2 here, +1.6 n.s. on M-hard) and is about 7x
  faster to score. The joint planning gain over sequential routing does not come from a deep search: a few
  conflict resolutions plus the prioritised space-time fallback are enough.

Files: `results/benchmark/multi-droplet/joint-hv-nodes-5.*` (`python -m medabench.score --router joint-hv-nodes-5
--track multi-droplet`), `results/m_hard/M_nodes5_long.csv`.
