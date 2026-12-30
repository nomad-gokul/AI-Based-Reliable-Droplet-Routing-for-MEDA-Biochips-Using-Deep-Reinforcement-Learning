# Research backlog (ordered)

**Main target (Gokul, 8 Dec 2026): a BENCHMARK paper.** A standard, open MEDA droplet-routing
benchmark that other groups adopt: they download our task sets and conditions, run their own
router, and compare it with all existing routing algorithms on one leaderboard.
Target venues: IEEE TCAD, DATE or ICCAD, or the NeurIPS Datasets & Benchmarks track.

Work top to bottom. Mark an item `[x]` when done, with the date and the log entry.
Add new items where they belong; write down dead ends as negative results, do not delete them.

## M. Is it new? (do first)

- [x] M1. (2026-12-09, log entry "M1, prior-art check", `benchmark_novelty.md`: none found) Prior-art check for benchmarks: does a MEDA (or DMFB) *routing* benchmark suite already
      exist? Check at least: Liang et al. meda-env (ICML 2021, a simulator, not a benchmark suite),
      Elfar DRL4MEDA code, UCR/Grissom-Brisk DMFB static-synthesis benchmarks, Su & Chakrabarty
      bioassay benchmarks, MEDA papers 2023-2026 (see `novelty_check.md`). Write
      `docs/research/benchmark_novelty.md`: what exists, what it lacks (wear, hidden defects, sensing
      cost, multi-droplet, fixed metrics, baselines, leaderboard), and the safe novelty claim.
      Add any paywalled paper to `papers_needed.md`.

## P. Benchmark design (spec before code)

- [x] P1. (2026-12-17, log entry "P1, benchmark spec", Experiment 23 tiers) Write `docs/research/benchmark_spec.md`: tracks (single droplet vs blockage 10-90%; chip
      wear over a lifetime; hidden defects; sensing cost; multi-droplet 2/3/4+; bioassays; Liang
      meda-env compatible track), difficulty tiers (easy / medium / hard), chip sizes, droplet model
      (fixed shape and reshaping allowed as two settings), time budgets (deadline 1.5x, eventually 10x).
- [x] P1b. (2026-12-18, log entry "P1b, multi-droplet deadline", Experiment 24: 2x chosen) Decide the multi-droplet deadline: with 1.5x, 8 of 16 Exp 13 levels are stress tier
      (on-time <= 0.055 for every router). Re-run the Exp 13 reference routers on the 50-80 % levels
      with a 2x deadline (results only change the scoring, tasks stay the same) and pick 1.5x or 2x.
- [x] P2. (2026-12-18, log entry "P2, metrics and scoring script"; on-time, eventual, paired time, paired
      bootstrap CIs, leaderboard done; sequence-track metrics split to P2b) Fixed metrics, defined once: on-time success, eventual success, routing time on tasks
      solved by both routers (paired), dead electrodes / lifetime, number of health reads (sensing
      cost), runtime per decision. Paired bootstrap 95% CIs. A scoring script that takes a results
      file and prints the table.
- [x] P2b. (2026-12-19, log entry "P2b, sequence-track scoring"; tracks L and S done, D split to P2c) Scoring for the sequence tracks (L, S, D, A) and the extra columns: jobs until first
      failure, dead electrodes at the end, health reads / charge cycles, contamination violations,
      decision time; bootstrap over chips instead of tasks. Test on stored Exp 17/18 runs.jsonl.
- [x] P2c. (2026-12-23, log entry "P2c, track D scoring", Experiment 25; rule `<=` chosen) Track D scoring: re-run Exp 18 (hidden defects) with per-job ok/got/reads saved, via a new
      script that imports the Exp 18 code unchanged; score with `seq_scoring`; check against the stored
      Exp 18 runs.jsonl aggregates. Also decide the one deadline rule (`<` or `<=`) for v1.0.
- [x] P3. (2026-12-23, log entry "P3, simulator realism table", `realism.md`; Liang TCAD 2020 and Keszocze 2017 still to read) Realism: every simulator parameter traced to a published source (Elfar tau/c, Liang
      health model, Shiro shape-dependent speed, hidden-defect rate ~5%), listed in a table.

## Q. Frozen task sets and package

- [x] Q1. (2026-12-23, log entry "Q1, frozen task sets v1.0"; B, R, M 2-3 droplets, D done) Generate frozen, versioned task sets (v1.0) with published seeds for every track and tier
      (JSON or NPZ, small). A loader with a checksum test so results are reproducible.
- [x] Q1b. (2026-12-23, log entry "Q1b"; S, L, ML, LG, R least times, T_r3 and T_r2 done; A and seeds split to Q1c) Freeze the remaining tracks: L (Exp 11 sites and job lists), S (Exp 17), A (Exp 14 assays),
      LG (Exp 21 task_list), M 4 droplets and 40x40 (Exp 20 task folders); add R least times; fix one
      deadline shape library per reshaping track (Exp 26: the deadline moves 2-7 pts with the library);
      train / validation seed ranges.
- [x] Q1c. (2026-12-27: track A in medabench via the bioassay download script, Experiments 34, 47, 66) Track A task set (needs the UCR MFSimStatic assay files on the laptop: Gokul fetches them
      or approves the download), train / validation seed ranges, and the final v1.0 deadline
      (T_r2 proposed) once the runner can re-score the stored sequence tracks.
- [x] Q2. (2026-12-23, log entry "Q2", Experiment 27: runner for B and M, reproduces Exp 6 and Exp 24 exactly; rest split to Q2b) Router interface: one small Python API (`plan(chip, droplets, goals, budget) -> actions`)
      plus a Gymnasium environment for learning agents. Example: a 20-line random router.
- [x] Q2b. (2026-12-23, log entries (7)-(12), Exps 28-31: all tracks but A run through the runner and reproduce Exps 9, 11, 17, 20, 21, 25) Runner for tracks R, D, S, L, ML, LG (sequence tracks through `seq_scoring`), a Gymnasium
      environment over the frozen tasks, and a 20-line example router; reproduce Exps 9, 11, 17, 18,
      20, 21 through it (R3).
- [x] Q2c. (2026-12-23, log entry "Q2c", Experiment 32: median rule proposed, to confirm with Gokul) Tier rule: tiers come from the best router, so 5 of 6 ML settings are "easy" while the
      sequential routers are at 25-67 % (Exp 31). Decide: denser ML levels or tiers from the median router.
- [x] Q3. (2026-12-23, log entry "Q3": wheel builds and runs outside the repo; not on PyPI) Make it pip-installable (`pyproject.toml`, package name e.g. `medabench`), command-line
      runner `medabench run --router my_module --track blockage --tier medium`.
- [ ] Q4. (2026-12-30 note: the L-simple / A-* wear is already Liang et al.'s law, a decay U(0.6, 1.0) on half the electrodes every 50 actuations, `medabench/tracks.py` WearingChip, `realism.md`; what is left is running inside Liang's own simulator) Liang meda-env compatibility track (uses `medaroute/liang_env.py`, with and without reshaping;
      reshaping moves already added in A1).

## R. Reference baselines and leaderboard

- [ ] R1. (2026-12-23 partial: Exp 7 PPO agents on B soft12, Experiment 33; 2026-12-27: Keszocze 2017, Shiro 2022, Elfar 2023 and Liang 2021 MARL wrapped and scored, Experiment 34; plan critic open) Wrap all existing routers behind the API: A*, health-aware A*, Keszocze 2017, Shiro 2022,
      Liang MARL (best available checkpoint, noted as under-trained), PPO agents, our joint planner,
      learned plan critic, sensing-aware and hidden-defect routers, health-aware reshaping.
- [ ] R2. Run every baseline on every track (laptop, overnight-sized chunks of about 1 hour per day).
      Store raw results; one leaderboard table per track.
- [ ] R4. (2026-12-29 started: `docs/research/baseline_fidelity.md`; diagonal speed rule differs from Shiro et al.'s, Exp 190) Baseline fidelity table: for each published router we reimplemented (Keszocze 2017,
      Shiro 2022, Elfar 2023, Liang 2021), what the paper specifies (cost, moves, shapes, sensing), what our version
      does, and every deviation; reviewers will ask whether the baselines are faithful. Needs the papers (Drive).
- [ ] R3. Sanity checks: reproduce our earlier numbers (Exps 6, 9-14, 17, 18, 21) from the benchmark
      runner within CI; explain any difference.

## S. Our method on the benchmark (health-aware reshaping)

- [x] A1. (2026-12-08, log entry "A1, droplet reshaping", Experiment 22) Add shape-change moves to the Liang simulator wrapper (`medaroute/liang_env.py`):
      7x7 droplet (49 electrodes) to equal-area shapes (for example 5x10, 10x5, 6x8, 8x6),
      move success = mean health under the new footprint, same arrival and too-close rules.
      Unit tests: area is kept, footprint stays on the chip, no change when reshaping is off.
- [ ] S0. Read Kundu et al. TIST 2025 (open access, link in `papers_needed.md`): does its RL
      morph droplets because of electrode health? Update `novelty_check.md` before any S work.
- [x] S1b. (2026-12-23, log entry "S1b", Experiment 26: gain +15.7 -> +8.3 pts simple, +8.7 -> +2.9 Elfar) (from P3) Elfar TCAD 2022 limits droplet aspect ratio to 2:1 (splitting); our library allows 3:1.
      Re-run the reshaping comparisons (Exp 9 blockage, Exp 11 lifetime) with max ratio 2 (3x4 and 4x3
      only) against 3; report how much of the reshaping gain is left.
- [x] S2. (2026-12-27, Experiments 52 and 53: negative, gain at most about 1 point, not significant; log entry 16) Health-aware reshaping planner in the Liang simulator (position + shape), pilot 2 droplets,
      worn chips, 500 games, against the Exp 21 planner on the same games. If the gain is under about
      1 point, log it as negative and try chips with worn corridors.
- [x] S3. (2026-12-28, Experiments 74-75: 2/3/4 droplets at degrade 0.0, 0.5 and 1.0, 5 chips x 2000 frozen games; the windowed space-time planner leads by +3.6, +7.9, +9.4 at d0.5) Full run (2/3/4 droplets, fresh and worn, 5 chips x 2000 games) as part of R2.
- [x] S4. (2026-12-28, Experiment 73: all failures are deadlocks between droplets, none from wear; joint planning is the fix; a windowed space-time planner built for that simulator, Experiments 74-75) Diagnose the 4-droplet collapse (failure causes table); shape-aware conflict-based search.

## T. Release and paper

- [ ] T1. (2026-12-23 draft: benchmark/README.md, SUBMITTING.md, LEADERBOARD.md) Documentation: README for the benchmark, how to submit a result, leaderboard format.
- [ ] T2. Zenodo release with DOI for task sets v1.0 (Gokul creates the Zenodo account/upload).
- [ ] T3. (2026-12-29 partial: `experiments/reproduce_dec27.sh` re-runs Exps 34-181; Holm over 81 claims, Exps 100-102, 139; per-setting tests, Exp 106; one scaling table, Exp 143; seventeen figures by `experiments/make_figures.py` (fig_interactions, fig_prior_objective, fig_realistic_robustness, fig_cost_form, fig_droplet_count and fig_multi_parts added 2026-12-30), log entry 2026-12-29 (50)) Statistics pass and one script that rebuilds every table and figure.
- [ ] T4. (2026-12-27 first draft: `paper/benchmark/main.tex`, numbers generated by `make_tables.py`) Benchmark paper draft (Gokul edits the wording).

## Parked (from the first backlog, still useful)

- Learned shape-choice policy and plan critic inside the Liang simulator (deep-RL contribution).
- Published bioassay end-to-end runs (now part of the bioassay track in P1/Q1).
