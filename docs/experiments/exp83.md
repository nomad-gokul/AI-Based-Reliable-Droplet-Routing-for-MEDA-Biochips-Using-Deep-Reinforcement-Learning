# Experiment 83: Health inside joint planning

[<- Experiment 82](exp82.md) · [All experiments](README.md) · [Experiment 84 ->](exp84.md)

| | |
|---|---|
| **In one line** | Health inside joint planning |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | no script of its own: run with existing scripts or `python -m medabench.score` options, see the write-up |
| **Results** | [`results/m_hard`](../../results/m_hard) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (48): health inside joint planning (Experiment 83)

Ablation `joint-time-only` (`medabench/multi.py`): joint planning with reshaping and the time-only step cost (health
ignored when planning).
  | track | joint planning | health ignored | fixed shape (Exp 82) |
  |---|---|---|---|
  | M (frozen, no walls, 1 die) | 45.1 % | 27.5 % (-17.6 [-20.2, -15.0]) | 37.7 % (-7.4) |
  | M-hard (walls) | 50.3 % | 49.3 % (-1.0 [-3.0, +1.0]) | 37.0 % (-13.3) |
(sequential Shiro 2022, also health-blind: 23.3 % on M, 29.3 % on M-hard)

What this says
- The single-droplet ablation (Exp 35) carries over to several droplets: without walls health is the largest
  ingredient (-17.6 without it, -7.4 without reshaping); with walls shape is (-13.3) and health adds nothing
  measurable (-1.0, interval includes 0), because walls, not dead electrodes, decide where droplets can go.

Files: `medabench/multi.py` (JointTimeOnly), `experiments/exp81_m_hard.py`, `results/m_hard/`.
