# Experiment 58: The deadline-aware optimum on the dice-based board, lifetime included

[<- Experiment 57](exp57.md) · [All experiments](README.md) · [Experiment 59 ->](exp59.md)

| | |
|---|---|
| **In one line** | The deadline-aware optimum on the dice-based board, lifetime included |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp58_deadline_dp_board.py`](../../experiments/exp58_deadline_dp_board.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/seq_scoring.py`](../../medaroute/seq_scoring.py) |
| **Results** | [`results/deadline_dp_board`](../../results/deadline_dp_board) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (21): the deadline-aware optimum on the dice-based board, lifetime included (Experiment 58)

| track | deadline-aware DP | ours | ours + midpoint | health-aware A* | DP minus ours |
  |---|---|---|---|---|---|
  | V-soft | 48.7 % | 47.1 % | (same as ours) | 37.6 % | +1.6 [+0.2, +2.9] |
  | V-hard | 52.7 % | 52.1 % | (same as ours) | 38.2 % | +0.6 [-0.0, +1.3] |
  | V-soft-elfar | 47.6 % | 46.4 % | 47.1 % | 37.2 % | +1.1 [-0.4, +2.8] |
  | V-hard-elfar | 33.3 % | 30.9 % | 31.2 % | 21.9 % | +2.4 [+1.1, +3.7] |

  | lifetime track | router | on time | jobs before the first late job | lead over health-aware A* |
  |---|---|---|---|---|
  | L-simple | deadline-aware DP | 49.3 % | 81 | +10.4 [+9.6, +11.2] |
  | L-simple | ours | 48.7 % | 105 | +9.8 [+8.9, +10.8] |
  | L-elfar | ours + midpoint | 27.8 % | 103 | +4.3 [+3.4, +5.2] |
  | L-elfar | deadline-aware DP | 27.5 % | 110 | +4.1 [+3.4, +4.6] |
  | L-elfar | ours | 27.1 % | 100 | +3.7 [+2.8, +4.5] |

What this says
- The dice confirm Exp 56 and 57: on single tasks the deadline-aware policy is ahead of ours by 0.6-2.4 points,
  most on the walled Elfar-model chips.
- On a sequence of jobs on a wearing chip, the per-job optimum is no longer optimal: it gains only 0.4-0.6 points
  over ours, our router with the midpoint estimate beats it on L-elfar, and on L-simple it has its first late job
  earlier (job 81 against 105). Each job's best on-time policy ignores what it does to later jobs.
- So the lifetime track has real headroom beyond per-task optimality: a router that plans for the sequence
  (wear-aware, or the RL setting of Elfar 2023 done well) is what it rewards. Worth one sentence in the paper's
  track rationale.

Files: `experiments/exp58_deadline_dp_board.py`, `results/deadline_dp_board/`, `results/benchmark/*/deadline-dp.*`,
`results/benchmark/V-soft-elfar/hv-reshaping-mid.*`.

## Protocol as documented in the script

`experiments/exp58_deadline_dp_board.py`:

```text
Experiment 58: the deadline-aware optimal policy on the dice-based board, including the lifetime tracks.

`deadline-dp` (Experiment 56) against our expected-time router on V-hard-elfar and V-soft-elfar (frozen
Exp 34 tiers, paired bootstrap) and on the lifetime tracks L-simple and L-elfar (1,000 jobs per chip, 10
chips; per-chip bootstrap), where maximising each job's on-time chance might wear the chip faster.

    python experiments/exp58_deadline_dp_board.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp58_deadline_dp_board.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp58_deadline_dp_board.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/deadline_dp_board` (7 files): `L-elfar_jobs.csv`, `L-simple_jobs.csv`, `SUMMARY.md`, `V-hard-elfar_long.csv`, `V-hard_long.csv`, `V-soft-elfar_long.csv`, `V-soft_long.csv`
