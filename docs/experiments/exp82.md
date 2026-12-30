# Experiment 82: Reshaping inside joint planning on walled chips

[<- Experiment 81](exp81.md) · [All experiments](README.md) · [Experiment 83 ->](exp83.md)

| | |
|---|---|
| **In one line** | Reshaping inside joint planning on walled chips |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | no script of its own: run with existing scripts or `python -m medabench.score` options, see the write-up |
| **Results** | [`results/m_hard`](../../results/m_hard) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (47): reshaping inside joint planning on walled chips (Experiment 82)

Ablation `joint-fixed-shape` (`medabench/multi.py`): joint planning (CBS + ADG, our step cost) with the droplets' shape
fixed. M-hard, same tiers as Exp 81: 37.0 % against 50.3 % for joint planning with reshaping, -13.3 [-17.7, -9.3].
Fixed-shape joint planning is still ahead of sequential fixed-shape planning (14.3 %), so with walls both ingredients
add roughly equally: coordination +22.7 points (14.3 -> 37.0) and reshaping +13.3 (37.0 -> 50.3), then the
deadline-aware plan choice +2.7.
- On the frozen M track (no walls, 3:1 shapes, 1 die): fixed-shape joint planning 37.7 % against 45.1 %
  (-7.4 [-9.8, -5.2]); sequential health-aware A* 27.9 %, sequential reshaping 33.7 %. Without walls coordination
  adds +9.8 (27.9 -> 37.7) and reshaping +7.4 (37.7 -> 45.1); with walls both are larger (+22.7 and +13.3).

Files: `medabench/multi.py` (JointFixedShape), `experiments/exp81_m_hard.py`, `results/m_hard/`.
