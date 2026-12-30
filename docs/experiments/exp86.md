# Experiment 86: M-hard with 5 dice per task

[<- Experiment 85](exp85.md) · [All experiments](README.md) · [Experiment 87 ->](exp87.md)

| | |
|---|---|
| **In one line** | M-hard with 5 dice per task |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp86_m_hard_dice.py`](../../experiments/exp86_m_hard_dice.py) |
| **Library code** | [`medabench/multi.py`](../../medabench/multi.py), [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/m_hard/dice.npy`](../../results/m_hard/dice.npy), [`results/m_hard/SUMMARY.md`](../../results/m_hard/SUMMARY.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (51): M-hard with 5 dice per task (Experiment 86)

Headline settings of M-hard (2 droplets at 8 %, 3 droplets at 6 and 8 % walls), 100 tasks each, 5 dice per task,
paired task bootstrap against joint planning:
  | router | on time | vs joint planning |
  |---|---|---|
  | sequential health-aware A* | 13.9 % | -36.5 [-41.5, -31.7] |
  | sequential reshaping (ours) | 29.5 % | -20.9 [-25.0, -17.1] |
  | joint planning, fixed shape | 37.1 % | -13.4 [-17.1, -9.9] |
  | joint planning (ours) | 50.5 % | +0.0 |
  | joint-on-time | 52.2 % | +1.7 [+0.7, +2.9] |

What this says
- The one-die numbers of Exp 81 hold (50.3, 28.0, 37.0 there). The plan choice gain on walled chips is +1.7 with
  5 dice (one die gave +2.7 [+1.0, +4.7]); same size as on M (+1.6) and M-k4.
- On walled multi-droplet chips, joint planning with reshaping is 3.6x the strongest published-style sequential
  router (health-aware A*).

Files: `experiments/exp86_m_hard_dice.py`, `results/m_hard/dice.npy`, `results/m_hard/SUMMARY.md`.

## Protocol as documented in the script

`experiments/exp86_m_hard_dice.py`:

```text
Experiment 86: M-hard with 5 dice per task for the decomposition of Exps 81-84 (headline settings of M-hard:
2 droplets at 8 %, 3 droplets at 6 and 8 % walls), paired against joint planning over tasks.

    python experiments/exp86_m_hard_dice.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp86_m_hard_dice.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp86_m_hard_dice.py`**

_No command-line options (settings are fixed in the script)._
