# Experiment 69: Planning time of the new routers

[<- Experiment 68](exp68.md) · [All experiments](README.md) · [Experiment 70 ->](exp70.md)

| | |
|---|---|
| **In one line** | Planning time of the new routers |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp69_planning_time_new.py`](../../experiments/exp69_planning_time_new.py) |
| **Library code** | [`medabench/api.py`](../../medabench/api.py), [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/planning_time_new`](../../results/planning_time_new) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (34): planning time of the new routers (Experiment 69)

Median and 90th percentile per task, one core in Python (other jobs not running):
  | router | track | median | 90th percentile |
  |---|---|---|---|
  | ours (hv-reshaping) | V-soft 30-50 % | 5.7 ms | 13.8 ms |
  | deadline-dp | V-soft 30-50 % | 42 ms | 51 ms |
  | joint planning | M (2-3 droplets, 40-50 %) | 0.18 s | 3.6 s |
  | joint, plan chosen for the deadline | M | 0.42 s | 5.7 s |
  | joint planning | M-k4 (30-40 %) | 1.5 s | 7.7 s |
  | joint, plan chosen for the deadline | M-k4 | 3.1 s | 12.1 s |

What this says
- The optimal on-time router costs about 7 x our router (42 against 6 ms), still far below one actuation cycle of a
  MEDA chip at the time scales Elfar et al. report, so it is usable online, not only as a bound.
- The deadline-aware plan choice costs about 2 x joint planning. Both are pre-planning costs paid once per task (and
  at a re-plan); the long tail (seconds) comes from CBS on crowded chips, the same for both. A C++ CBS would cut it,
  which is engineering, not part of the comparison.

Files: `experiments/exp69_planning_time_new.py`, `results/planning_time_new/`.

## Protocol as documented in the script

`experiments/exp69_planning_time_new.py`:

```text
Experiment 69: planning time of the routers added on 27 Dec (deadline-dp on V-soft; joint-on-time on M, M-k4).

Median and 90th percentile of the planning time per task (ms, one core): for single-droplet routers the time of
`route` minus the time spent in the executor is not separable, so we time the plan itself: hv-reshaping.plan, the
DP tables and backward pass of deadline-dp; for joint routers the `begin` call (CBS / candidate plans).

    python experiments/exp69_planning_time_new.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp69_planning_time_new.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp69_planning_time_new.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/planning_time_new` (3 files): `SUMMARY.md`, `SUMMARY_30x60.md`, `SUMMARY_size.md`
