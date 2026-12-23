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

- **On time** (deadline slack s, 2x for M, 1.5x elsewhere): `ok = 1 and t <= ceil(s * T)` (v1.0
  rule, P2c). `scoring.on_time(..., rule="<")` gives `t < ceil(s * T)`, the rule of the
  multi-droplet harness of Experiments 12-24 (checked on all 64 router x setting rows of Exp 24 at
  5 deadlines). *Correction (23 Dec, Q2):* Experiment 6 used `<=`, not `<`: its env counts a droplet
  that arrives on the last allowed step (the runner reproduces Exp 6 only with `<=`).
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

## Sequence tracks (L, S, D, A): added 19 Dec 2026 (P2b)

One chip runs a whole job list and wears as it goes, so jobs on one chip are **not** independent:
the unit of replication is the **chip**. Implemented in `medaroute/seq_scoring.py`.

Job file (long format), one row per (setting, chip, router, job):

    track, setting, chip, router, job, ok, got, t, reads

`ok` is the stored on-time flag of the job (the harness decides it; it is not recomputed, because the
sequence harnesses count a job finished **at** the deadline as on time, `t <= ceil(1.5 T)`, while the
per-task tracks use `t < ceil(s T)`; see the note below). `got` = delivered within the eventual budget,
`reads` = electrode health reads spent during the job. A chip-end file
(`track, setting, chip, router, dead`) holds the dead electrodes (health < 0.1) at the end.

| Metric (per chip, then mean over chips) | Definition |
|---|---|
| on-time | share of jobs with `ok = 1` |
| eventual | share of jobs with `got = 1` |
| first failure | jobs before the first `ok = 0` job |
| usable life | jobs until the rolling on-time share over **50** jobs first drops below **0.5** (whole sequence if never); the Exp 17 definition |
| late on-time | on-time share over the last third of the sequence |
| reads per job | health reads / jobs (one read = one electrode) |
| dead at end | electrodes with health < 0.1 after the last job |

CIs: 95 % paired bootstrap **over chips** (10,000 resamples, seed 0) on router - reference, chips
resampled within each setting, settings pooled with equal weight. Two routers are compared only on
chips both ran with the same job count (the loader refuses a mismatch).

Open points
- **Deadline rule: decided for v1.0 (23 Dec 2026, P2c): on time = delivered and `t <= ceil(s T)`**
  ("delivered within s times the least time", deadline inclusive) on every track. Measured on track D
  (Exp 25, 396 chip runs x 400 jobs): 7.7 jobs per chip (1.9 %) finish exactly at the deadline, so
  `<` instead of `<=` lowers on-time by 1.9 pts on average (47.2 % -> 45.2 %), about evenly for all
  routers; of all router pairs only one changed order (h0.02_c1, counts vs ours, 0.1 pt apart, a tie
  either way). The multi-droplet harness of Exps
  12-24 uses `<` (Exp 6 already used `<=`, see above); `scoring` has `rule="<"` to reproduce those
  stored numbers, and the per-task tiers are recomputed under `<=` in R2. Sequence tracks (Exp 11, 17, 18) already use `<=`.
- Exp 11 used a usable-life window of 100 jobs and levels 0.9 / 0.7 / 0.5; the benchmark fixes 50 / 0.5.
- **Pooled absolute columns are only comparable between routers run on the same settings.** The
  differences vs the reference are paired per setting and are always comparable. In the benchmark
  every router runs every setting of a track, so this only matters for the old stored runs.

    python -m medaroute.seq_scoring jobs.csv --ref ours --end end.csv [--settings ...] [--out prefix]
