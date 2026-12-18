# MEDA routing benchmark: metrics and scoring (v0.1, 18 Dec 2026)

Backlog item P2. Implemented in `medaroute/scoring.py`, tested in `tests/test_scoring.py`.
Tracks, tiers and deadlines are in [`benchmark_spec.md`](benchmark_spec.md).

## Results file (long format)

One row per (setting, task, router). A setting is one frozen track configuration, e.g. `k3_b0.4`
(3 droplets, 40 % blocked).

| Column | Meaning |
|---|---|
| `track` | track ID (B, R, M, L, S, D, A, LG) |
| `setting` | setting ID inside the track |
| `task` | task index; every router must have exactly the same task indices in a setting (checked) |
| `router` | router name |
| `ok` | 1 if every droplet arrived within the eventual budget (10 x T), else 0 |
| `t` | finishing time of the last droplet, in time steps (ignored when `ok` = 0) |
| `T` | least possible time of the task on a fresh chip (the deadline reference) |
| optional | `violations`, `reads`, `decision_ms` (scored from P2 v0.2 on; not yet used) |

## Per-task metrics

- **On time** (deadline slack s, 2x for M, 1.5x elsewhere): `ok = 1 and t < ceil(s * T)`. This is
  exactly the rule of Experiments 6-24, so stored results score the same (checked on all 64
  router x setting rows of Exp 24 at 5 deadlines).
- **Eventual**: `ok = 1`.
- **Paired time ratio** against a reference router: `t / t_ref`, only on tasks **both** solved.
  Averaged as a geometric mean (a router twice as slow on half the tasks and equal on the other half
  scores 1.41, and A vs B is the inverse of B vs A).

## Per-router scores (leaderboard)

| Score | Settings used | Aggregation |
|---|---|---|
| **Headline**: medium + hard on-time | tiers medium and hard | mean over settings of the per-setting on-time share (equal weight per setting) |
| Easy on-time (sanity) | tier easy | same |
| Stress eventual | tier stress | mean of the per-setting eventual share |
| Time vs reference | medium, hard, stress | geometric mean of the paired time ratio, equal weight per setting |

Tiers are a **frozen label** of each setting (stored with the task set), not recomputed from each
submission; otherwise a stronger router would change which settings count.

## Confidence intervals

95 % **paired, stratified bootstrap** (10,000 resamples, seed 0): within each setting the same
resampled tasks are used for the router and the reference, settings are resampled separately and
pooled with equal weight. Reported on the difference router - reference (percentage points) and on
the time ratio. For sequence tracks (L, S, D, A) the resampling unit will be the chip, not the task.

## Commands

    python -m medaroute.scoring results.csv --ref "Joint planning" --slack 2.0 [--tiers tiers.csv] [--out prefix]

`scoring.wide_to_long()` converts Experiment 24's `per_task.csv` into the long format.
