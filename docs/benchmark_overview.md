# The MEDA routing benchmark

From 8 December 2026 the main research target was a **benchmark paper**: an open MEDA
droplet-routing benchmark with frozen task sets, fixed metrics, one runner, a pip-installable
package, every existing router as a baseline, and a leaderboard, so that other groups can test
their routers against all existing ones on equal terms. Each published MEDA routing paper uses
its own task sets, which is the gap this fills (prior-art check:
[`research/benchmark_novelty.md`](research/benchmark_novelty.md)).

The benchmark has two layers, both in this branch:

1. **v1.0 frozen task sets and runner** (Experiments 22-33): `benchmark/tasks/v1.0/` (90 checksummed
   task-set files), loaded by `medaroute/tasksets.py`, run by `medaroute/runner.py`, scored by
   `medaroute/scoring.py` and `seq_scoring.py`, with the `medabench` command line (`medaroute/cli.py`).
   Sections 1-8 below describe it.
2. **The `medabench` package** (`medabench/`): a common router interface (`Router`, `ChipView`,
   `Actuator`), **224 tracks** with **220 frozen task fingerprints** in `medabench/tasks/`, **61
   registered routers**, and `python -m medabench.score`. It was first written on the branch
   `benchmark-suite` (draft PR #20) and is what Experiments 34-265 use. The track catalogue and
   the router registry are in [`tracks_and_routers.md`](tracks_and_routers.md); its own guide is
   [`benchmark.md`](benchmark.md) and its result tables [`benchmark_results.md`](benchmark_results.md).
   The last section of this page summarises it.

| Document | Content |
|---|---|
| [`research/benchmark_spec.md`](research/benchmark_spec.md) | the specification: design principles, common model, 8 tracks, tiers, time budgets, task-set sizes, reference routers |
| [`research/benchmark_metrics.md`](research/benchmark_metrics.md) | result-file format, every metric, leaderboard scores, bootstrap CIs, deadline rule |
| [`research/realism.md`](research/realism.md) | every simulator parameter, its source and how it was checked |
| [`../benchmark/README.md`](../benchmark/README.md) | install, first run, router interfaces |
| [`../benchmark/tasks/README.md`](../benchmark/tasks/README.md) | the frozen task-set format |
| [`../benchmark/LEADERBOARD.md`](../benchmark/LEADERBOARD.md) | the leaderboard (draft): v1.0 tracks, every published router (Exp 34), optimum and deadline-aware routers, candidate v1.1 tracks |
| [`research/v1_1_proposals.md`](research/v1_1_proposals.md) | proposed v1.1 additions (30x60 chip, diagonal rule, fault clusters, sensor faults) |
| [`research/baseline_fidelity.md`](research/baseline_fidelity.md) | what each published router specifies against our benchmark version |
| [`../benchmark/SUBMITTING.md`](../benchmark/SUBMITTING.md) | how an outside group submits a result (draft) |
| [`research/backlog.md`](research/backlog.md), [`research/log.md`](research/log.md) | the ordered work plan and the day-by-day log |

## 1. Design principles

1. **Frozen tasks.** A task is fully determined by its stored record (chip seed, droplets, goals,
   seed of the move-outcome dice). Every router sees the same chip and the same random numbers,
   so comparisons are paired.
2. **Chips are regenerated, not stored**, and checked against a SHA-256 fingerprint; the loader
   refuses a chip whose fingerprint differs, so a change in generator code fails loudly. Every
   task-set file's own SHA-256 is in `benchmark/tasks/v1.0/manifest.json`.
3. **Tiers come from reference results**, not guesses (Experiment 23).
4. **Honest scope**: simulation only; each track states which physical effects it models.
5. **Small**: the 90 task-set files take about 1.8 MB.

## 2. Tracks

| ID | Track | Source protocol | Chip | Droplets | What varies | Router sees | Deadline |
|---|---|---|---|---|---|---|---|
| B | Blockage sweep | Exp 6 | 30x30 (and 12x12 `soft12`) | 1, 3x3 (soft) / 1x1 (hard) | b = 10-90 %; `soft`, `soft_worn`, `hard_worn`, `soft12` | true health | 1.5x |
| R | Reshaping under blockage | Exp 9 | 30x30 | 1, 3x3 / 2x4 / 4x2 | soft b = 10-90 %, hard b = 2-20 % | true health | 1.5x |
| M | Multi-droplet | Exp 12/13 | 30x30 | 2, 3 | b = 10-80 % | true health | 2x |
| ML | Multi-droplet, large | Exp 20 test tasks | 30x30 (4 droplets), 40x40 (3) | 3, 4 | b = 20-40 % | true health | 2x |
| L | Lifetime wear (sequence) | Exp 11 | 30x30, 6 sites | 1, 12 electrodes | `simple` and `elfar` wear; 1,000 jobs scored | true health | 1.5x T_r2 |
| S | Sensing cost (sequence) | Exp 17 | 30x30, 6 sites | 1 | `pcb` and `sim` wear parameters; reads cost charge; 600 jobs scored | only what it reads + move outcomes | 1.5x T_r2 |
| D | Hidden defects (sequence) | Exp 18 / 25 | 30x30, 6 sites | 1 | 5 % defects, single (c1) or 2x2 clusters (c2); 400 jobs scored | sensed health, not the defects | 1.5x T_r2 |
| A | Bioassays (sequence) | Exp 14 | 24x24 with modules | assay graph | in-vitro, protein, PCR | true health | 1.5x ideal |
| LG | Liang meda-env compatibility | Exp 21 / 22 | 30x60 | 2, 3, 4 (7x7) | per_degrade 0, 0.5, 1.0; 2,000 games per chip | their observation (+ health map option) | their step limit |

Track A is **not frozen** yet: its assay graphs are UCR MFSimStatic files under an academic
licence that cannot be redistributed (backlog Q1c).

Task-set sizes (v1.0): B 8,100 tasks (+ 2,700 for `soft12`), R 5,100, M 3,200 (8,000 droplets),
ML 600; D 2 x 10 chips x 1,000 jobs, S 2 x 20 chips x 1,500 jobs, L 2 x 10 chips x 1,500 jobs; LG
9 settings x 5 chips x 2,000 games. Built by `experiments/build_tasksets_v1.py` in about 22 s.

## 3. Rules fixed for v1.0

| Rule | Value | Decided in |
|---|---|---|
| On time | delivered and `t <= ceil(s T)` | Exp 25 (P2c) |
| s | 1.5 (B, R, L, S, D), 2 (M, ML) | Exp 24 (P1b) |
| Eventual | within 10 T | spec |
| Least time T for reshaping sequence tracks | `T_r2`: least time with Elfar's 2:1 shape library (3x4, 4x3), independent of the router's own library | Exp 26, Q1b |
| Sequence lengths scored | D 400, S 600, L 1,000 jobs, LG 2,000 games (frozen lists are longer) | Exp 28 |
| Usable life | jobs until the rolling on-time share over 50 jobs first drops below 0.5 | P2b |
| Headline score | mean on-time over the **medium + hard** tiers, equal weight per setting | P2 |
| CIs | 95 % paired stratified bootstrap, 10,000 resamples, seed 0; over tasks (per-task tracks) or chips (sequence tracks) | P2, P2b |
| Paired time ratio | geometric mean of t / t_ref on tasks both routers solved | P2 |

**Difficulty tiers** (from the best reference router's on-time s\* and eventual e\*): easy
s\* >= 0.85; medium 0.40-0.85; hard 0.10-0.40; stress s\* < 0.10 and e\* >= 0.5 (scored on
eventual success and time); excluded s\* < 0.10 and e\* < 0.5. Tiers are a frozen label of a
setting. Experiment 32 proposes computing them from the **median** reference router instead
(exclusion still from the best); this is not applied yet.

## 4. Package, runner and command line

- `pyproject.toml`: package `medabench` 1.0.0.dev0, modules `medaroute` and `medabench_tasks`;
  dependencies numpy, gymnasium, scipy (torch and stable-baselines3 optional).
- `medaroute/tasksets.py`: generators, `save`, `load(track, setting, chips=False)` with checksum
  and fingerprint checks; `$MEDABENCH_TASKS` overrides the task-set folder.
- `medaroute/runner.py`: `run_B`, `run_M`, `run_R`, `run_ML`, `run_B_agents` (PPO agents),
  `run_sequence` (D, S, L, LG) with a per-run cache; `b_env(setting, k)` gives a frozen B task
  as a Gymnasium environment.
- `medaroute/scoring.py`, `medaroute/seq_scoring.py`: per-task and per-chip scoring.
- `medaroute/cli.py` (`medabench list | verify [--chips] | run | score`).
- `benchmark/examples/greedy_router.py`: a 20-line example router (hard_worn 30 %: 18.0 % on time
  vs 66.0 % for HA\* and 8.7 % for A\*).
- The wheel was built and installed outside the repository and run on a user router; not on
  PyPI.

Router interfaces: track B `planner(env, start, goal) -> actions`; M and ML
`route(chip, S, G, budget, rng) -> (ok, t)`; sequence tracks follow `medaroute.sensing.Router`
(S), `hidden_faults.DefectRouter` (D), `lifetime_wear.route` (L) or the planners in
`liang_env.py` (LG). One interface for all tracks is still open (R1).

## 5. Reproduction of stored results through the runner

| Track | Reproduces | Match |
|---|---|---|
| B | Exp 6 | 54 / 54 setting x router rows (with `<=`) |
| M | Exp 24 (= Exps 12/13) | 12,800 / 12,800 task x router results |
| D, S | Exps 25 and 17 | 283 / 283 chip runs, job by job |
| LG | Exp 21 | 90 / 90 chip runs (180,000 games), game by game |
| L | Exp 11 | per job, both wear models (test) |
| R | Exp 9 | 68 / 68 rows |
| ML | Exp 20 joint-plan baseline | 600 / 600 tasks |
| B soft12 + PPO | Exp 7 | 99 / 99 rows |

Known non-reproductions: 7 of 396 Exp 18 chip runs (Exp 25) and the Exp 11 wear-anticipation rows
(Exp 26); both are described on those pages.

## 6. Leaderboard (draft)

Summary across every frozen `medabench` track (Experiments 249-252, `benchmark/LEADERBOARD.md`):

| Kind | Tracks with the reference routers | Ours first | Lead clear of zero |
|---|---|---|---|
| single droplet (five planners) | 89 | 89 | 88 (not the unit-speed check) |
| chip life | 30 | 30 | 30 |
| several droplets (joint planning) | 19 | 19 | 19 |
| bioassays (runs before the first late run) | 35 | 33 first or level | 25 |

The v1.0 tracks of the first layer:

Full tables, CIs and extra columns: [`../benchmark/LEADERBOARD.md`](../benchmark/LEADERBOARD.md)
(rebuilt with `python experiments/build_leaderboard_v1.py`). Headline numbers:

| Track | Reference | Best router (headline) | Others |
|---|---|---|---|
| B | HA\* 45.4 % | HA\* | A\* 13.7 % (-31.6 [-33.0, -30.3]) |
| B soft12 | HA\* 42.7 % | HA\* | health-aware PPO 40.2-40.6 %, A\* 34.0 %, PPO 29.9-34.2 % |
| R | HA\* 20.4 % | health-aware reshaping A\* 49.5 % (+29.1 [+27.1, +31.1]) | reshaping A\* 27.6 %, A\* 11.2 % |
| M | joint planning 45.1 % | joint planning | sequential reshaping 34.2 %, HA\* 25.9 %, Shiro 22.4 % |
| ML | joint planning 74.0 % (k4, 40 %) | joint planning | sequential reshaping 36.0 %, HA\* 27.0 %, Shiro 25.0 % |
| D | counts 43.4 % | oracle 48.8 %; ours 45.7 % (+2.3 [+1.2, +3.4]) | blacklist 43.1 %, full read 26.7 % |
| S | ours 35.0 % | oracle 35.9 %; ours level with none / counts (34.9 %) | periodic 34.6 %, route_all 32.8 %, full read 21.3 %, blind 20.6 % |
| L | reshaping 37.0 % | reshaping | + wear anticipation 32.0 %, HA\* 30.3 %, Shiro 27.6 % |
| LG | health-aware planner 67.9 % | health-aware planner | health-blind 66.8 %, Liang static 32.0 % |

What the board shows: health awareness pays on every track where it is tested; shape change pays
(R, L, M); health sensing does not pay (S); defect localisation pays a little (D); wear
anticipation loses (L) and is dropped.

## 7. Development steps that are not numbered experiments

| Step | Date | What was done |
|---|---|---|
| M1 prior-art check | 9 Dec | no MEDA routing benchmark suite found; a 2026 BTP repository (`codebreaker32/meda`) already has a Gymnasium MEDA env, so "first Gymnasium MEDA env" must not be claimed; Kundu et al. TIST 2025 mentions morphing and must be read (S0, open) |
| P1 spec | 17 Dec | `benchmark_spec.md`, tiers (Exp 23) |
| P2 metrics and scorer | 18 Dec | `scoring.py`, 7 tests; reproduces Exp 24 on 320 checks. At 2x: joint 43.2 %, sequential reshaping 32.5 % (-10.7 [-12.9, -8.3]), HA\* 24.1 %, Shiro 20.6 %. At 1.5x HA\* and Shiro swap order. Paired CIs are 1.22-1.47x narrower than unpaired |
| P2b sequence scoring | 19 Dec | `seq_scoring.py`; reproduces stored Exp 11 and 17 numbers exactly; found wear anticipation significantly worse (-1.4, -2.9 pts) and that reads do not beat no reads in the base regime; dead-electrode counts do not rank routers like success does |
| P3 realism table | 23 Dec | `realism.md`; found the 2:1 aspect-ratio gap and that the wear data come from mm-scale PCB electrodes |
| Q1, Q1b task sets | 23 Dec | 81 frozen task sets (90 with `soft12`), manifest, 26 task-set tests; found Exp 9's hard levels are 0.02-0.20 |
| Q3 package | 23 Dec | `pyproject.toml`, `medabench` command line, wheel tested outside the repo; full suite 105 passed |
| Leaderboard | 23 Dec | `benchmark/LEADERBOARD.md` built from stored scored files only |
| T1 submission guide | 23 Dec | `benchmark/SUBMITTING.md` (draft) |

## 8. Open items when research was frozen (30 Dec 2026)

The current list is the "Open" section of [`research/findings_2026-12-27.md`](research/findings_2026-12-27.md)
and [`research/backlog.md`](research/backlog.md). Items from the 23 December backlog, some of which
Experiments 34-265 have since addressed (R1/R2: every published router on the benchmark, Exp 34;
S2: a reshaping planner in Liang's simulator, Exps 52-53; S4: the 4-droplet collapse, Exp 73; T3:
figures, `experiments/make_figures.py`; T4: paper draft, `paper/benchmark/`):

- **Q1c** track A task set (needs the UCR assay files), train / validation seed ranges, final
  confirmation of T_r2 as the v1.0 deadline.
- **Q2c** decide the tier rule (median proposal of Exp 32) and write tiers into the manifest.
- **Q4** Liang meda-env track with reshaping.
- **R1** wrap the remaining routers behind the runner: Liang MARL (under-trained checkpoint), the
  Exp 20 plan critic under one executor, sensing-aware and hidden-defect routers behind one API.
- **R2 / R3** every baseline on every track; reproduction checks in CI.
- **S0** read Kundu et al., ACM TIST 2025 (may affect the reshaping novelty claim).
- **S2-S4** health-aware reshaping planner inside meda-env; full run; diagnose the 4-droplet
  collapse.
- **T2-T4** Zenodo release with DOI, one script that rebuilds every table and figure, the
  benchmark paper.
- Rename one of the two `medabench` names (the pip package and the `medabench/` folder).

## 9. The `medabench` package (Experiments 34-265)

First written on the branch `benchmark-suite` (draft PR #20, 11 Dec 2026), then extended on this
branch. It needs only numpy (PyTorch and Stable-Baselines3 for the two learned routers).

- `medabench/api.py`: `Router` base class (offline `plan` or online `route`), `ChipView` (sensed
  health only, never the true degradation) and `Actuator` (one executor for every router: legal
  steps, durations, wear, common random numbers, budget). `medabench/multi.py`: `MultiRouter` and a
  shared-clock `MultiActuator` that fails a task if two droplets merge.
- `medabench/tracks.py`: 224 tracks. Families: `V-` single droplet (soft and walled, mean-health and
  Elfar move models), `L-` chip life, `M-` several droplets, `A-` bioassays, plus the first ten
  (`blockage-*`, `lifetime*`, `multi-droplet`, `bioassay-*`). Variants cover chip size (20-90 wide,
  the fabricated chip's 30x60), Shiro et al.'s diagonal rule, fault clusters, sensor bits, bias,
  noise, drift and sudden faults, wrong move models, droplet volume, unit speed, wear rate and
  depth, hidden defects, fresh task sets, and the "most realistic" board (`-real`). Full list:
  [`tracks_and_routers.md`](tracks_and_routers.md).
- `medabench/tasks/`: 220 task fingerprint files; `experiments/check_frozen_tasks.py` rebuilds the
  first and last task of every level of every frozen track (last run: 220 tracks, 0 mismatches).
- `medabench/score.py`: `python -m medabench.score --router <name> --track <track>` (full and quick
  runs, 95 % CIs, per-task `.npz` in `results/benchmark/<track>/`, `--jobs`), `--table` rebuilds
  `docs/benchmark_results.md`.
- `medabench/learned.py`, `medabench/models/`: Elfar et al. 2023 (deep RL) and Liang et al. 2021
  (multi-agent RL) rebuilt from their papers and retrained on CPU on each paper's own chip
  distribution (`experiments/train_rl_baselines.py`); what each paper specifies and what was filled in
  is in [`benchmark.md`](benchmark.md).
- `medabench/routers.py`, `medabench/multi.py`: 61 routers, from the published baselines
  (`astar`, `health-astar`, `keszocze2017`, `shiro2022`, `elfar2023`, `liang2021`) to ours
  (`hv-reshaping`, `joint-hv-reshaping`, `joint-on-time`, `joint-on-time-fast`), the exact optimum
  and every ablation and add-on tested (self-calibration `hv-calibrated-*`, bin-midpoint `*-mid`,
  defect beliefs, wear penalties).
- Statistics: every "ours beats X" claim is checked with a Holm correction over its family; 481 of
  481 hold (Exps 100, 102, 139, 154, 169, 177).
- Figures for the paper: `figures/` (built by `experiments/make_figures.py`); benchmark paper
  draft: `paper/benchmark/main.tex` (tables from `paper/benchmark/make_tables.py`).

Note on names: the pip package built from `pyproject.toml` is also called `medabench`, but it
packages `medaroute` and the v1.0 task sets, not the `medabench/` folder. Before a public release
one of the two names should change.

The first ten tracks of the package, as first scored on the `benchmark-suite` branch
(`benchmark_results.md`), on time unless stated:

| Track | astar | health-astar | keszocze2017 | shiro2022 | elfar2023 | hv-reshaping |
|---|---|---|---|---|---|---|
| blockage-soft, 40 % blocked (of 300) | 51 | 89 | 51 | 82 | 12 | **132** |
| blockage-soft, 90 %, eventually | 19 | 105 | 19 | 18 | 10 | **157** |
| blockage-hard, 10 % (of 300) | 45 | 50 | 121 | 154 | 14 | **168** |
| blockage-soft-elfar, 30 % | 8 | 77 | 8 | 59 | 9 | **138** |
| lifetime, success | 0.185 | 0.332 | 0.185 | 0.380 | 0.063 | **0.489** |
| lifetime-elfar, success | 0.097 | 0.210 | 0.097 | 0.224 | 0.066 | **0.297** |
| bioassay-pcr, runs per chip (of 150) | 7.2 | 11.8 | 7.2 | 11.0 | 3.8 | **14.8** |

Multi-droplet (on time, of 200): 3 droplets at 20 % blocked: `seq-health-astar` 63,
`seq-shiro2022` 82, `liang2021` 9, `seq-hv-reshaping` 99, **`joint-hv-reshaping` 162**.
These first ten tracks keep the 3:1 shape library; the `V-`, `L-`, `M-` and `A-` tracks use the
2:1 library and are the ones the later experiments and the leaderboard summary above use.
