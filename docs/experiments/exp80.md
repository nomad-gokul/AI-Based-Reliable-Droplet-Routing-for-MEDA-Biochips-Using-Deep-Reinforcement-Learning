# Experiment 80: The deadline-aware DP with a 1-bit sensor

[<- Experiment 79](exp79.md) · [All experiments](README.md) · [Experiment 81 ->](exp81.md)

| | |
|---|---|
| **In one line** | The deadline-aware DP with a 1-bit sensor |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp80_dp_midpoint.py`](../../experiments/exp80_dp_midpoint.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/seq_scoring.py`](../../medaroute/seq_scoring.py) |
| **Results** | [`results/dp_midpoint`](../../results/dp_midpoint) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (45): the deadline-aware DP with a 1-bit sensor (Experiment 80)

New `deadline-dp-mid`: the DP planning on the bin-midpoint health estimate (Exp 49).
  | router | V-hard-elfar-b1 on time | vs health-aware A* | L-elfar-b1 on time | vs health-aware A* |
  |---|---|---|---|---|
  | health-aware A* | 20.7 % | 0 | 19.6 % | 0 |
  | ours | 28.0 % | +7.3 [+5.5, +8.9] | 17.8 % | -1.8 [-3.0, -0.8] |
  | ours + midpoint | 31.1 % | +10.4 [+8.6, +12.3] | 25.3 % | +5.7 [+4.7, +6.5] |
  | deadline-aware DP | 31.3 % | +10.6 [+8.8, +12.5] | 24.2 % | +4.7 [+3.4, +5.5] |
  | deadline-aware DP + midpoint | 33.3 % | +12.5 [+10.5, +14.6] | 24.8 % | +5.2 [+4.3, +5.9] |

What this says
- On single tasks the two fixes add up: with a 1-bit sensor the DP with the midpoint estimate is best (+12.5), 2 points
  over either fix alone.
- On a wearing chip with a 1-bit sensor the DP alone already removes our router's reversal (-1.8 -> +4.7): its
  deadline-awareness offsets the coarse readings. Over a sequence, ours + midpoint stays best (25.3 %, first late
  job at 98), as in Exp 58: per-job optimality is not sequence optimality.

Files: `medabench/routers.py` (DeadlineDPMidpoint), `experiments/exp80_dp_midpoint.py`, `results/dp_midpoint/`,
`results/benchmark/*-b1/deadline-dp*`.

## Protocol as documented in the script

`experiments/exp80_dp_midpoint.py`:

```text
Experiment 80: the deadline-aware DP with a 1-bit health sensor, planning on the sensed value or on the bin-midpoint
estimate (Exp 49), against our router with and without the midpoint (V-hard-elfar-b1: frozen Exp 34 tiers, paired
bootstrap; L-elfar-b1: per-chip bootstrap), each against health-aware A*.

    python experiments/exp80_dp_midpoint.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp80_dp_midpoint.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp80_dp_midpoint.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/dp_midpoint` (3 files): `L-elfar-b1_jobs.csv`, `SUMMARY.md`, `V-hard-elfar-b1_long.csv`
