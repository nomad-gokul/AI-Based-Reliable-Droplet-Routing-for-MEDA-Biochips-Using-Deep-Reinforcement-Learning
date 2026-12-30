# Experiment 25: Experiment 18 re-run with per-job data; v1.0 deadline rule

[<- Experiment 24](exp24.md) · [All experiments](README.md) · [Experiment 26 ->](exp26.md)

| | |
|---|---|
| **Question** | Re-run all 396 Exp 18 chip runs saving per-job data, score track D, and decide `<` vs `<=` for the deadline. |
| **Result** | 389 of 396 runs reproduce exactly (7 differ late in the sequence; cause open). Pooled: ours +3.0 pts over counts, but no significant gain in the realistic single-defect + sudden-fault setting. Deadline rule fixed to t <= ceil(sT). |
| **Type** | Benchmark method / reproduction step |
| **When** | 23 Dec 2026 (phase: Benchmark) |
| **Scripts** | [`experiments/exp25_hidden_defects_jobs.py`](../../experiments/exp25_hidden_defects_jobs.py), [`experiments/score_track_d.py`](../../experiments/score_track_d.py) |
| **Library code** | [`medaroute/hidden_faults.py`](../../medaroute/hidden_faults.py), [`medaroute/seq_scoring.py`](../../medaroute/seq_scoring.py) |
| **Results** | [`results/hidden_defects_jobs/`](../../results/hidden_defects_jobs/), [`results/benchmark_scoring/`](../../results/benchmark_scoring/) (seq_D_*) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)); laptop paths are where files were written on the project laptop._

### Research log, 2026-12-23: P2c, track D scoring (Experiment 25) and the v1.0 deadline rule

Backlog item: P2c (done).

What was done
- `experiments/exp25_hidden_defects_jobs.py`: re-runs **all 396 stored Exp 18 chip runs** (10 settings,
  8-16 chips, 5 controllers, 400 jobs each) with the same code path and seeds, now saving per job
  on-time, delivered, time and cumulative reads, plus the final health map (Exp 17 `.npz` format).
  `exp18_hidden_defects.py` is not edited (its `run_one` is copied, because the script parses argv
  at import). 14 worker processes on the laptop, visible window, 1,536 s.
- Each re-run is checked against the stored Exp 18 aggregates. **389 of 396 match exactly; 7 differ**
  (listed in `tests/test_seq_scoring.py`, `EXP18_DIFF`): 4 only in mean time (by at most 0.015 time steps
  per job), 3 also in on-time: h0.05_c2_f5e-5 chip 0 counts (last quarter 5.0 -> 3.0 %, mean time 73.02 -> 73.33),
  h0.10_c2 chip 6 counts (34.00 -> 33.75 %), h0.10_c2 chip 7 blacklist (33.25 -> 31.00 %, 96 -> 102
  flagged). Same seeds and code, so the cause is a late divergence somewhere in a 400-job sequence
  (probably a tie in the planner broken differently); not found today. The effect on the Exp 18
  summaries is within their CIs.
- `experiments/score_track_d.py`: scores track D with `seq_scoring` (bootstrap over chips), with
  `counts` and with `ours` as reference, and measures the deadline rule (recomputes every job's
  deadline from the seeds; asserts the stored flags equal `got and t <= D` for all 158,400 jobs).
- Test `test_track_d_long_format_matches_runs`: long format gives back every Exp 25 aggregate, and the
  set of runs that differ from Exp 18 is exactly the 7 above. Full suite: 66 passed.
- **Deadline rule for v1.0 decided: `t <= ceil(s T)` on every track** (`benchmark_metrics.md`).

Numbers (`results/benchmark_scoring/seq_D_*`; router - counts, 95 % CI over chips)

All 10 settings pooled (76 paired chips, settings weighted equally):

| Router | on-time | vs counts, pts | usable life (jobs) | vs counts, jobs | jobs to 1st failure | reads/job | dead at end |
|---|---|---|---|---|---|---|---|
| oracle (true defects) | 54.5 % | +5.2 [+4.7, +5.6] | 237 | +18.9 [+13.4, +24.6] | 51.3 | 0 | 52.4 |
| ours (Bayesian defect belief) | 52.4 % | +3.0 [+2.6, +3.5] | 230 | +12.2 [+7.5, +17.1] | 29.0 | 0 | 52.6 |
| blacklist | 50.2 % | +0.9 [+0.4, +1.4] | 225 | +7.0 [+3.2, +11.0] | 32.9 | 0 | 53.1 |
| counts | 49.3 % | - | 218 | - | 28.4 | 0 | 53.7 |
| elfar (full read per job) | 29.9 % | -19.4 [-20.1, -18.8] | 142 | -76.1 [-81.3, -70.7] | 20.4 | 900 | 73.9 |

The realistic main setting h0.05_c1 with sudden faults (f5e-5, 16 chips): ours +0.3 [-0.6, +1.2] pts,
life -7.9 [-16.7, +0.8] jobs, i.e. **no significant gain**; oracle +3.8 [+2.7, +4.9]. With 2x2
defect clusters (h0.05_c2_f5e-5, 12 chips) ours gains (Exp 18 SUMMARY: +5.1 [+3.8, +6.3]).

Deadline rule (all 396 chip runs): 7.7 of 400 jobs per chip end exactly at the deadline; on-time
47.2 % with `<=`, 45.2 % with `<` (-1.9 pts), about the same for every router; of all router pairs in
the 10 settings only one changes order: h0.02_c1, counts vs ours, 61.88 / 61.97 % with `<=` and
59.91 / 59.88 % with `<`, a tie either way (`seq_D_deadline_rule.csv`).

What did not work / caveats
- **Not bit-for-bit reproducible:** 7 of 396 Exp 18 chip runs differ (above). Exp 25's files are now
  the track D reference; the cause of the divergence is still open.
- **Our defect-localising controller only helps clearly with clustered defects or without sudden
  faults.** In the single-electrode defects + sudden faults setting it is level with plain `counts`.
  The pooled +3.0 is driven by c2 and fault-free settings; the paper must not quote it alone.
- **Exp 18 does not match the spec's track D size:** 400 jobs (spec: 1,000) and 8 or 16 chips
  (spec: 10). Q1 freezes the spec size; the first 400 jobs of each chip's 1,000-job list are the
  Exp 18 jobs (same random stream), so these numbers are a prefix of the v1.0 track.
- Dead electrodes at the end count hidden defects too (D() is 0 on them); `final_D_wear` (wear only)
  is saved in the `.npz` files for a wear-only column later.

Files: `experiments/exp25_hidden_defects_jobs.py`, `experiments/score_track_d.py` (new);
`tests/test_seq_scoring.py` (test added); `docs/research/benchmark_metrics.md` (deadline rule);
`results/hidden_defects_jobs/rerun.jsonl` and `run_log.txt`; `results/benchmark_scoring/seq_D_*`.
On the laptop only (gitignored, 6.6 MB + 5.8 MB, rebuilt by the two scripts in about 27 min):
`C:\Users\Gokul\meda-research\results\hidden_defects_jobs\h*\chipNN_<policy>.npz` and
`results\benchmark_scoring\seq_D_jobs.csv`.

Next step: P3 (realism table, started today in `realism.md`), then Q1 (frozen task sets).

## Protocol as documented in the script

`experiments/exp25_hidden_defects_jobs.py`:

```text
Experiment 25 - Experiment 18 (hidden defects) re-run with per-job data saved (backlog P2c).

Exp 18 stored only chip aggregates in runs.jsonl, so track D of the benchmark could not be
scored. This script re-runs every stored Exp 18 setting (its config.json, the chips and
policies found in its runs.jsonl) with the SAME code path and seeds as
experiments/exp18_hidden_defects.py (that file is not edited; its run_one is copied below
because the original parses argv at import time), and saves per job:

    met (on time), got (delivered), time, cumulative reads, final true health

as results/hidden_defects_jobs/<tag>/chipNN_<policy>.npz (the Exp 17 format, so
medaroute.seq_scoring.exp17_to_long reads it). Every re-run is checked against the stored
Exp 18 aggregates (met, got, first/last quarter, mean time, reads/job, flags, defects);
a mismatch is reported, not hidden.

  python experiments/exp25_hidden_defects_jobs.py [--workers 14] [--tags h0.05_c1 ...]
```

`experiments/score_track_d.py`:

```text
Score benchmark track D (hidden defects) from the Experiment 25 per-job re-runs of Exp 18
(backlog P2c), and measure what the deadline rule (`t <= D` vs `t < D`) changes.

  python experiments/score_track_d.py
Outputs: results/benchmark_scoring/seq_D_* (tables, per-setting and pooled CSVs, chip-end file,
deadline-rule CSV). The long job file seq_D_jobs.csv is rebuilt from the .npz files.
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp25_hidden_defects_jobs.py [--workers 14] [--tags h0.05_c1 ...]
python experiments/score_track_d.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp25_hidden_defects_jobs.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |
| `--tags` |  | (nargs *) |  |

**`score_track_d.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/hidden_defects_jobs/` (2 files): `rerun.jsonl`, `run_log.txt`
- `results/benchmark_scoring/` (38 files): `SUMMARY_first_assays.md`, `SUMMARY_first_everywhere.md`, `SUMMARY_first_life.md`, `SUMMARY_first_multi.md`, `exp24_1.5x_leaderboard.csv`, `exp24_1.5x_per_setting.csv`, `exp24_1.5x_table.txt`, `exp24_2.0x_leaderboard.csv`, `exp24_2.0x_per_setting.csv`, `exp24_2.0x_table.txt`, `paired_vs_unpaired.txt`, `seq_D_deadline_rule.csv`, `seq_D_end.csv`, `seq_D_main_per_setting.csv`, `seq_D_main_pooled.csv`, `seq_D_main_table.txt`, `seq_D_ref_counts_per_setting.csv`, `seq_D_ref_counts_pooled.csv`, `seq_D_ref_counts_table.txt`, `seq_D_ref_ours_per_setting.csv`, `seq_D_ref_ours_pooled.csv`, `seq_D_ref_ours_table.txt`, `seq_D_run_log.txt`, `seq_L_elfar_per_setting.csv`, `seq_L_elfar_pooled.csv`, `seq_L_elfar_table.txt`, `seq_L_end.csv`, `seq_L_simple_per_setting.csv`, `seq_L_simple_pooled.csv`, `seq_L_simple_table.txt`, `seq_S_all_per_setting.csv`, `seq_S_all_pooled.csv`, `seq_S_all_table.txt`, `seq_S_base_per_setting.csv`, `seq_S_base_pooled.csv`, `seq_S_base_table.txt`, `seq_S_end.csv`, `seq_run_log.txt`
