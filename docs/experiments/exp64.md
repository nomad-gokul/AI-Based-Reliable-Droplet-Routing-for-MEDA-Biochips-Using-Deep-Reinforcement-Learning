# Experiment 64: The single-droplet board with 5 dice per task

[<- Experiment 63](exp63.md) · [All experiments](README.md) · [Experiment 65 ->](exp65.md)

| | |
|---|---|
| **In one line** | The single-droplet board with 5 dice per task |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp64_five_dice_board.py`](../../experiments/exp64_five_dice_board.py) |
| **Library code** | [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/five_dice_board`](../../results/five_dice_board) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (27): the single-droplet board with 5 dice per task (Experiment 64)

Every router on the headline settings of V-soft and V-hard (frozen Exp 34 tiers) with 5 dice per task; paired
95 % CI against health-aware A* over tasks (per-task mean of the 5 dice); "board" is die 0, the frozen v1.0 run.
  | router | V-soft, 5 dice | vs health-aware A* | board | V-hard, 5 dice | vs health-aware A* | board |
  |---|---|---|---|---|---|---|
  | optimum (deadline-aware DP) | 49.1 % | +9.6 [+8.4, +10.9] | 48.7 % | 52.5 % | +15.1 [+13.8, +16.4] | 52.7 % |
  | ours | 47.8 % | +8.4 [+7.1, +9.6] | 47.1 % | 51.9 % | +14.5 [+13.2, +15.7] | 52.1 % |
  | health-aware A* | 39.4 % | 0 | 37.6 % | 37.4 % | 0 | 38.2 % |
  | Shiro 2022 | 33.8 % | -5.6 [-7.1, -4.2] | 32.9 % | 47.0 % | +9.6 [+8.3, +10.9] | 48.1 % |
  | Keszocze 2017 | 21.4 % | -18.0 | 21.2 % | 36.7 % | -0.6 [-1.9, +0.7] | 37.9 % |
  | A* | 21.4 % | -18.0 | 21.2 % | 29.7 % | -7.7 | 31.1 % |
  | Elfar 2023 (rebuilt) | 5.3 % | -34.2 | 5.6 % | 7.1 % | -30.3 | 7.6 % |

What this says
- The ranking of the frozen one-die board is unchanged with 5 dice; every board value is within 1.8 points of its
  5-dice value. The leads tighten: ours over health-aware A* +8.4 [+7.1, +9.6] (soft) and +14.5 [+13.2, +15.7]
  (walls). These are the numbers to quote in the paper, with the one-die board as the reproducible protocol.
- Only one pair is not separated: Keszocze 2017 against health-aware A* on walls (-0.6 [-1.9, +0.7]).
- Ours is within 1.3 (soft) and 0.6 (walls) points of the optimum with 5 dice, matching the exact values of Exp 56.

Files: `experiments/exp64_five_dice_board.py`, `results/five_dice_board/`.

## Protocol as documented in the script

`experiments/exp64_five_dice_board.py`:

```text
Experiment 64: the single-droplet board with 5 dice per task.

Exp 50 found that most of the per-task variance of a lead on V-soft is the move-outcome dice. Here every router
on V-soft and V-hard is run with 5 dice per task (seed + 1 + d x 10^7; d = 0 is the frozen board's die) on the
headline settings (frozen Exp 34 tiers). Reported: headline on time with 5 dice, paired 95 % CI against
health-aware A* over tasks (per-task mean of 5 dice), and the 1-die board value for comparison.

    python experiments/exp64_five_dice_board.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp64_five_dice_board.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp64_five_dice_board.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/five_dice_board` (4 files): `SUMMARY.md`, `SUMMARY_elfar_3dice.md`, `V-hard.npy`, `V-soft.npy`
