# Experiment 84: Speed inside joint planning, and the full ablation with several droplets

[<- Experiment 83](exp83.md) · [All experiments](README.md) · [Experiment 85 ->](exp85.md)

| | |
|---|---|
| **In one line** | Speed inside joint planning, and the full ablation with several droplets |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | no script of its own: run with existing scripts or `python -m medabench.score` options, see the write-up |
| **Results** | [`results/m_hard`](../../results/m_hard) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (49): speed inside joint planning, and the full ablation with several droplets (Experiment 84)

Ablation `joint-health-only` (`medabench/multi.py`): joint planning with reshaping and the health-only step cost 1 / p
(shape-dependent speed ignored when planning; the chip still moves at shape-dependent speed).
  | joint planning ... | M (no walls, 1 die) | M-hard (walls) |
  |---|---|---|
  | with health, speed and reshaping (ours) | 45.1 % | 50.3 % |
  | without speed | 30.8 % (-14.3 [-17.0, -11.7]) | 50.0 % (-0.3 [-2.7, +2.0]) |
  | without health | 27.5 % (-17.6 [-20.2, -15.0]) | 49.3 % (-1.0 [-3.0, +1.0]) |
  | without reshaping | 37.7 % (-7.4 [-9.8, -5.2]) | 37.0 % (-13.3 [-17.7, -9.3]) |

What this says
- The single-droplet ablation (Exp 35) holds with several droplets. Without walls, health (-17.6) and speed
  (-14.3) carry the gain and reshaping adds -7.4; with walls, reshaping is the whole story (-13.3) and health and
  speed are within noise.
- One method, three ingredients, each needed in its own regime; joint planning then adds coordination on top.

Files: `medabench/multi.py` (JointHealthOnly), `experiments/exp81_m_hard.py`, `results/m_hard/`.
