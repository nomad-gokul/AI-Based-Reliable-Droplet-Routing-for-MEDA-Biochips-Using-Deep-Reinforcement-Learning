# Experiment 34: The published routers on the v1.0 rules

[<- Experiment 33](exp33.md) · [All experiments](README.md) · [Experiment 35 ->](exp35.md)

| | |
|---|---|
| **In one line** | The published routers on the v1.0 rules |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp34_published_routers.py`](../../experiments/exp34_published_routers.py) |
| **Library code** | [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/seq_scoring.py`](../../medaroute/seq_scoring.py) |
| **Results** | [`results/benchmark`](../../results/benchmark), [`results/published_v1/SUMMARY.md`](../../results/published_v1/SUMMARY.md), [`results/published_v1`](../../results/published_v1), [`results/sensor_bits`](../../results/sensor_bits), [`results/task_budget`](../../results/task_budget), [`results/fresh_task_sets`](../../results/fresh_task_sets), [`results/published_v1/M-2to1_long.csv`](../../results/published_v1/M-2to1_long.csv) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27: R1 / R2 (part), the published routers on the v1.0 rules (Experiment 34); benchmark paper draft (T4)

Backlog items: R1 (Keszocze 2017, Shiro 2022 on single-droplet tracks, Elfar 2023 DRL and Liang 2021 MARL wrapped),
R2 (part), Q1c (track A frozen), S1b (rescored on the realistic droplet), T4 (first draft).

What was done
- Merged the `benchmark-suite` branch (the `medabench` package: Experiment 10-14 tracks, the published routers, the
  rebuilt Elfar 2023 and Liang 2021 policies with their training logs and weights). It only imports
  `medaroute.shapes` and `medaroute.multi`, which are the same on both branches.
- New tracks with Elfar's 2:1 shape limit (3x4, 4x3), same chips and tasks as the legacy 3:1 ones, deadline recomputed
  with the 2:1 library: V-soft, V-hard, V-soft-elfar, V-hard-elfar (Exp 10 tasks), A-pcr, A-invitro, A-protein
  (Exp 14 assays; the UCR graphs are downloaded on first use, not shipped) and L-simple, L-elfar (Exp 11 chips).
  `Track.aspect` holds the ratio; fingerprints frozen in `medabench/tasks/`. The learned routers now read droplet
  shapes from the chip, so they run with either library.
- Ran all six single-droplet routers on the nine 2:1 tracks; `experiments/exp34_published_routers.py` converts the
  per-task files to the long format and scores them with `medaroute.scoring` (tiers, paired bootstrap) and
  `medaroute.seq_scoring` (chips). Summary: `results/published_v1/SUMMARY.md`.

Numbers (headline = medium + hard on-time, difference to health-aware A*, 95 % CI)
- V-soft: HV reshaping +9.6 [+7.2, +12.0]; Shiro 2022 -4.7; A* = Keszocze 2017 -16.3; Elfar 2023 (rebuilt) -31.8.
- V-hard: HV reshaping +13.9; Shiro 2022 +9.9 (walls: thin shapes are the only way through); Keszocze -0.3; A* -7.1.
- 2:1 against 3:1 on the same tasks: the reshaping lead falls from +13.6 to +9.6 (soft) and +26.2 to +13.9 (walls),
  in line with Exp 26.
- Track M through the medabench executor: joint planning 45.1 % headline at 2x, the same as the runner's Exp 24
  number; Liang 2021 (rebuilt) 4.0 % headline, 31.1 % eventual in the stress tier, never merges.
- L-simple: HV reshaping +9.8 pts of on-time jobs, +31.9 jobs before the first late job; L-elfar +3.7, +17.9.
- A: the single-droplet ranking holds (PCR +1.1 pts, +2.0 runs before the first failure for HV reshaping).
- Tier rule: ranking unchanged with tiers from the median router on all four V tracks.

What did not work / open
- Six tests of the frozen task sets fail on this machine and also on the unchanged research-daily branch
  (B hard_worn chips, R hard_b0.15, S pcb/sim): regenerated chips differ from the stored fingerprints, while starts
  and goals match. Most likely last-bit float differences between numpy builds; a fingerprint of rounded values would
  make the check portable.
- The Kundu et al. 2025 paper (S0) could not be fetched (the repository host turned the request away), so the
  paper cites it as related work without a claim about its use of morphing.
- M stays on the 3:1 library in v1.0; aligning it with 2:1 needs a decision.

Files: `medabench/` (tracks, learned routers), `experiments/exp34_published_routers.py`, `results/published_v1/`,
`results/benchmark/{V-*,A-*,L-*}/`, `paper/benchmark/` (main.tex, make_tables.py, tables, figure), tests in
`tests/test_benchmark.py`.

Next step: R2 for the remaining routers (plan critic on ML, learned routers on the sequence tracks S and D), then
T2 (Zenodo) and the paper's statistics pass (T3).

### Research log, 2026-12-27 (3): multi-droplet under 2:1 (Exp 34 M-2to1), sensor precision (Exp 37), tasks per setting (Exp 40), fresh task sets (Exp 41)

Track M with the 2:1 library (M-2to1, same tasks, deadline recomputed with 2:1; 2x slack)
- Joint planning 48.9 % headline; sequential reshaping -10.5 [-12.6, -8.4]; sequential health-aware A* -16.1;
  sequential Shiro 2022 -24.4; Liang 2021 (rebuilt) -44.0. The joint-planning lead is the same as with 3:1
  (-11.4 for sequential reshaping), so the multi-droplet result does not depend on the long shapes.

Experiment 37: health-sensor bits (frontier model; b = 1, 2, 3, exact)
- V-hard-elfar: our lead over health-aware A* +7.3 [+5.5, +8.9] (1 bit), +8.3 (2), +8.9 (3), +8.7 (exact).
- L-elfar (1,000 jobs per chip): +3.8 [+2.8, +4.6] with 2 bits, +3.7 with 3, +3.9 exact, but -1.8 [-3.0, -0.8]
  with a 1-bit sensor. The expected-time cost with a fixed shape collapses more (10.3 % on-time jobs at 1 bit against
  22.0 % at 2 bits). Health-aware routing that weighs move durations needs at least a 2-bit sensor on a wearing chip.
- The rebuilt Elfar 2023 policy does not change with the sensor (4.1-4.4 %, 8.0-9.0 %).

Experiment 40: tasks per setting
- With 100 tasks per setting the 95 % CI of the headline difference between the two best routers is 4.0-8.3 pts
  wide and excludes zero in every one of 200 subsamples on all four tracks tested; with 25 tasks it does so in 54-96 %.
  A quick check with 100 tasks per setting is enough to see a gap of 4 points or more.

Experiment 41: fresh task sets (seed offsets of 1 and 2 million, V-soft and V-hard)
- Kendall tau between the frozen and each fresh ranking: 1.00 on both tracks.
- Our router's lead over the next best: V-soft +9.6, +7.8, +7.4 (all CIs above +5); V-hard +4.0, +4.9, +5.4.
  The leaderboard order is a property of the routers, not of the frozen tasks.

Files: `experiments/exp37_sensor_bits.py`, `exp40_task_budget.py`, `exp41_fresh_task_sets.py`; `results/sensor_bits/`,
`results/task_budget/`, `results/fresh_task_sets/`, `results/published_v1/M-2to1_long.csv`.

Next step: time-aware reward for the Elfar 2023 policy (Exp 38), health-map input for the Liang 2021 policy (Exp 39).

## Protocol as documented in the script

`experiments/exp34_published_routers.py`:

```text
Experiment 34: the published MEDA routers on the v1.0 benchmark rules.

Tracks (medabench package, the realistic droplet of Experiment 10: 12 electrodes, speed that
depends on the shape, Elfar et al.'s 2:1 shape limit):
  V-soft, V-hard, V-soft-elfar, V-hard-elfar   single droplet under blockage (Exp 10 tasks)
  A-pcr, A-invitro, A-protein                  published bioassays on a wearing chip (Exp 14)
  multi-droplet                                2 and 3 droplets (Exp 12/13 tasks = track M), for
                                               Liang et al. 2021 (multi-agent RL, rebuilt)
Routers: A*, health-aware A*, Keszocze et al. 2017, Shiro et al. 2022, Elfar et al. 2023 (deep RL,
rebuilt), health- and velocity-aware reshaping (ours).

This script turns the stored per-task results (results/benchmark/<track>/<router>.npz, written by
`python -m medabench.score`) into the benchmark's long format and scores them with the v1.0
scorer: tiers, medium + hard headline, paired bootstrap CIs over tasks (V, M) or chips (A).

    python experiments/exp34_published_routers.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp34_published_routers.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp34_published_routers.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/benchmark` (2682 files): `A-invitro/` (14 files), `A-invitro-2x/` (12 files), `A-invitro-30x60/` (12 files), `A-invitro-30x60-bm25/` (4 files), `A-invitro-30x60-ds/` (14 files), `A-invitro-3x/` (12 files), `A-invitro-3x-c20/` (8 files), `A-invitro-c20/` (10 files), `A-invitro-c20-bm25/` (6 files), `A-invitro-real-bm25/` (4 files), `A-invitro-real-mh/` (14 files), `A-invitro-s48/` (8 files), `A-invitro-s48-c20/` (8 files), `A-pcr/` (14 files), `A-pcr-2x/` (12 files), `A-pcr-30x60/` (12 files), `A-pcr-30x60-bm25/` (4 files), `A-pcr-30x60-ds/` (14 files), `A-pcr-3x/` (12 files), `A-pcr-c20/` (10 files), `A-pcr-c20-bm25/` (6 files), `A-pcr-real-bm25/` (4 files), `A-pcr-real-mh/` (14 files), `A-pcr-s48/` (8 files), `A-pcr-s48-c20/` (8 files), `A-protein/` (14 files), `A-protein-2x/` (12 files), `A-protein-30x60/` (12 files), `A-protein-30x60-bm25/` (4 files), `A-protein-30x60-ds/` (14 files), `A-protein-3x/` (12 files), `A-protein-3x-c20/` (8 files), `A-protein-c20/` (10 files), `A-protein-c20-bm25/` (6 files), `A-protein-real-bm25/` (4 files), `A-protein-real-mh/` (14 files), `A-protein-s48/` (8 files), `A-protein-s48-c20/` (8 files), `L-elfar/` (44 files), `L-elfar-30x60/` (20 files) ...
- `results/published_v1` (148 files): `A-invitro_jobs.csv`, `A-pcr_jobs.csv`, `A-protein_jobs.csv`, `L-elfar_jobs.csv`, `L-simple_jobs.csv`, `M-2to1_long.csv`, `M_long.csv`, `SUMMARY.md`, `T_M-2to1.npy`, `T_M-hard-elfar.npy`, `T_M-hard-r-30x60-alt1.npy`, `T_M-hard-r-30x60.npy`, `T_M-hard-r-c2.npy`, `T_M-hard-r-ds.npy`, `T_M-hard-r-elfar-30x60-c2.npy`, `T_M-hard-r-elfar-30x60-ds.npy`, `T_M-hard-r-elfar-30x60.npy`, `T_M-hard-r-m07.npy`, `T_M-hard-r-m15.npy`, `T_M-hard-r-real-alt1.npy`, `T_M-hard-r-real-mh.npy`, `T_M-hard-r-real.npy`, `T_M-hard-r-s60.npy`, `T_M-hard-r.npy`, `T_M-hard-r2-alt1.npy`, `T_M-hard-r2.npy`, `T_M-hard.npy`, `T_M-k4.npy`, `T_V-hard-30x60-alt1.npy`, `T_V-hard-30x60-c2.npy`, `T_V-hard-30x60.npy`, `T_V-hard-alt1.npy`, `T_V-hard-alt2.npy`, `T_V-hard-c2.npy`, `T_V-hard-c4.npy`, `T_V-hard-ds.npy`, `T_V-hard-elfar-30x60-alt1.npy`, `T_V-hard-elfar-30x60-c2.npy`, `T_V-hard-elfar-30x60-h03.npy`, `T_V-hard-elfar-30x60.npy` ...
- `results/sensor_bits` (9 files): `L-elfar-b1_jobs.csv`, `L-elfar-b2_jobs.csv`, `L-elfar-exact_jobs.csv`, `L-elfar_jobs.csv`, `SUMMARY.md`, `V-hard-elfar-b1_long.csv`, `V-hard-elfar-b2_long.csv`, `V-hard-elfar-exact_long.csv`, `V-hard-elfar_long.csv`
- `results/task_budget` (1 files): `SUMMARY.md`
- `results/fresh_task_sets` (23 files): `SUMMARY.md`, `SUMMARY_30x60.md`, `SUMMARY_life_real.md`, `SUMMARY_per_setting.md`, `SUMMARY_real.md`, `V-hard-30x60-alt1_long.csv`, `V-hard-30x60_long.csv`, `V-hard-alt1_long.csv`, `V-hard-alt2_long.csv`, `V-hard-elfar-30x60-alt1_long.csv`, `V-hard-elfar-30x60_long.csv`, `V-hard-elfar-real-alt1_long.csv`, `V-hard-elfar-real_long.csv`, `V-hard_long.csv`, `V-soft-30x60-alt1_long.csv`, `V-soft-30x60_long.csv`, `V-soft-alt1_long.csv`, `V-soft-alt2_long.csv`, `V-soft-elfar-30x60-alt1_long.csv`, `V-soft-elfar-30x60_long.csv`, `V-soft-elfar-real-alt1_long.csv`, `V-soft-elfar-real_long.csv`, `V-soft_long.csv`
