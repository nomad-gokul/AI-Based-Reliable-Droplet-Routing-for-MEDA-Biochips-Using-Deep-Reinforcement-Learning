# Experiment 99: Five droplets with 3 dice per task

[<- Experiment 98](exp98.md) · [All experiments](README.md) · [Experiment 100 ->](exp100.md)

| | |
|---|---|
| **In one line** | Five droplets with 3 dice per task |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp99_five_droplets_dice.py`](../../experiments/exp99_five_droplets_dice.py) |
| **Library code** | [`medabench/multi.py`](../../medabench/multi.py), [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/five_droplets/dice.npy`](../../results/five_droplets/dice.npy), [`results/five_droplets/SUMMARY.md`](../../results/five_droplets/SUMMARY.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (64): five droplets with 3 dice per task (Experiment 99)

Exp 97's tasks, 3 dice per task, fast routers, paired task bootstrap against joint planning with a 5-node limit:
  | router | on time | vs joint planning (limit 5) |
  |---|---|---|
  | sequential health-aware A* | 13.8 % | -40.2 [-44.4, -36.0] |
  | sequential reshaping (ours) | 16.4 % | -37.6 [-41.6, -33.4] |
  | joint planning, limit 5 | 54.0 % | +0.0 |
  | joint-on-time-fast | 59.6 % | +5.6 [+3.2, +8.1] |

What this says
- The one-die results of Exp 97 hold (54.3 / 17.0 / 60.7 there); with five droplets the deadline-aware plan choice
  is worth +5.6 with an interval well clear of zero.

Files: `experiments/exp99_five_droplets_dice.py`, `results/five_droplets/dice.npy`, `results/five_droplets/SUMMARY.md`.

## Protocol as documented in the script

`experiments/exp99_five_droplets_dice.py`:

```text
Experiment 99: five droplets with 3 dice per task, fast routers only (as Exp 97: 30-50 % blocked, 100 tasks per
level), paired task bootstrap against joint planning with a 5-node CBS limit.

    python experiments/exp99_five_droplets_dice.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp99_five_droplets_dice.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp99_five_droplets_dice.py`**

_No command-line options (settings are fixed in the script)._
