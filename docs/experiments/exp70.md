# Experiment 70: The multi-droplet board with 5 dice per task

[<- Experiment 69](exp69.md) · [All experiments](README.md) · [Experiment 71 ->](exp71.md)

| | |
|---|---|
| **In one line** | The multi-droplet board with 5 dice per task |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp70_m_five_dice.py`](../../experiments/exp70_m_five_dice.py) |
| **Library code** | [`medabench/multi.py`](../../medabench/multi.py), [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/m_five_dice`](../../results/m_five_dice) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (35): the multi-droplet board with 5 dice per task (Experiment 70)

Headline settings of M, 5 dice per task (joint planning and joint-on-time reused from Exps 60 and 61, same seeds),
paired against joint planning over tasks:
  | router | on time | vs joint planning |
  |---|---|---|
  | joint, plan chosen for the deadline | 47.3 % | +1.6 [+1.0, +2.2] |
  | joint planning (ours) | 45.7 % | 0 |
  | sequential reshaping (ours) | 35.3 % | -10.4 [-11.8, -9.0] |
  | sequential health-aware A* | 28.5 % | -17.2 [-18.7, -15.6] |
  | sequential Shiro 2022 | 24.0 % | -21.7 [-23.2, -20.1] |
  | Liang 2021 (multi-agent RL, rebuilt) | 3.7 % | -42.0 [-43.5, -40.6] |
  | Liang 2021 + health map (Exp 39) | 0.4 % | -45.3 [-46.7, -43.9] |

What this says
- The one-die board's order on M holds with 5 dice; every pair is separated. These are the M numbers to quote.
- Reshaping helps within each planning scheme (sequential reshaping +6.8 over sequential health-aware A*), and
  planning the droplets together adds another 10.4; choosing the plan for the deadline adds 1.6 more.

Files: `experiments/exp70_m_five_dice.py`, `results/m_five_dice/`.

## Protocol as documented in the script

`experiments/exp70_m_five_dice.py`:

```text
Experiment 70: the multi-droplet board (M) with 5 dice per task, every router.

Headline settings of M (2 and 3 droplets, 40-60 % blocked, deadline 2 x), 5 dice per task (same seeds as Exps 60
and 61, whose joint planning and joint-on-time results are reused), paired against joint planning over tasks.

    python experiments/exp70_m_five_dice.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp70_m_five_dice.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp70_m_five_dice.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/m_five_dice` (2 files): `SUMMARY.md`, `new_routers.npy`
