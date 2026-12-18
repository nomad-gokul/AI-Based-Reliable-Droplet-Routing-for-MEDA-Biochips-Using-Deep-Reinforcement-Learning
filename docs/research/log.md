# Daily research log

Newest entry at the top. Each entry: date, backlog item, what was done, numbers, what did not
work, files, next step.

## 2026-12-18 (evening): P2, metrics and scoring script

Backlog item: P2 (done for the per-task tracks; sequence-track metrics split off as P2b). Extra
session on Gokul's request after P1b.

What was done
- `docs/research/benchmark_metrics.md`: the results-file format (long: track, setting, task,
  router, ok, t, T), per-task metrics (on time = ok and t < ceil(s*T), the Exp 6-24 rule; eventual;
  paired time ratio on tasks both routers solved, geometric mean), leaderboard scores (headline =
  mean on-time over medium + hard settings, easy on-time as sanity, stress eventual, time vs
  reference) and 95 % paired stratified bootstrap CIs (10,000 resamples).
- `medaroute/scoring.py`: loader (refuses files where routers were not run on the same tasks),
  the metrics, the bootstrap, tiers by the spec rule, the leaderboard, a command line
  (`python -m medaroute.scoring results.csv --ref ... --slack ...`), and a converter from Exp 24's
  wide `per_task.csv`.
- `tests/test_scoring.py`, 7 tests: ceil deadline rule, paired ratio only on jointly solved
  tasks, bootstrap is exactly 0 for identical routers and finds a clear gap, unpaired files are
  rejected, a hand-made example, and **the scorer reproduces Experiment 24's stored on-time and
  eventual counts on all 64 router x setting rows at all 5 deadlines (320 checks)**. Full suite: 60 passed.
- Scored Experiment 24 (3,200 tasks, 4 routers); about 2.5 s per scoring, so no long window run.

Numbers (reference = joint planning + joint re-planning; `results/benchmark_scoring/`)

| Router | headline on-time, 2x (medium+hard, 6 settings) | vs joint, pts (95 % CI) | stress eventual, 2x | time / joint on solved tasks (95 % CI) |
|---|---|---|---|---|
| Joint planning + re-planning | 43.2 % | - | 99.2 % | 1 |
| Sequential reshaping (Exp 12) | 32.5 % | -10.7 [-12.9, -8.3] | 96.2 % | 1.104 [1.093, 1.115] |
| Health-aware A* (fixed shape) | 24.1 % | -19.1 [-21.8, -16.5] | 86.9 % | 1.189 [1.176, 1.202] |
| Shiro 2022 (velocity-aware) | 20.6 % | -22.6 [-25.2, -19.9] | 38.8 % | 1.287 [1.265, 1.309] |

- At 1.5x (5 headline settings) the order of the last two flips: health-aware A* 21.4 % vs Shiro
  23.7 % (vs joint -26.0 and -23.7 pts). The ranking of the two weakest routers therefore depends
  on the deadline; the top two do not.
- Common random numbers pay off: paired CIs on the headline difference are 4.6-5.3 pts wide,
  unpaired ones 6.4-6.7 pts (1.22-1.47x wider; `paired_vs_unpaired.txt`).

What did not work / caveats
- The headline number is only comparable under one frozen tier map: joint planning scores 47.4 % at
  1.5x and 43.2 % at 2x because a longer deadline moves different settings into medium + hard.
  Hence the rule (in the metrics doc) that tiers are stored with the task set, not recomputed.
- Shiro 2022 delivers every droplet on only 38.8 % of stress tasks at 2x (66.9 % at 1.5x is a
  different set of stress settings): in its sequential form it fails on the 50-80 % levels, which
  matches Exp 13 (e.g. 15 of 200 at 80 %, 3 droplets).
- Sequence-track metrics (lifetime, reads, violations, decision time) are not implemented yet
  (P2b).

Files: `medaroute/scoring.py`, `tests/test_scoring.py`, `docs/research/benchmark_metrics.md` (new);
`results/benchmark_scoring/` (leaderboards and per-setting tables at 1.5x and 2x, printed tables,
`paired_vs_unpaired.txt`). The 840 KB long-format copy `exp24_long.csv` stays on the laptop
(rebuilt with `scoring.wide_to_long` from `results/multi_deadline/per_task.csv`).

Next step: P2b (sequence-track scoring on the stored Exp 17/18 runs), then P3 (parameter sources).

## 2026-12-18: P1b, multi-droplet deadline (Experiment 24)

Backlog item: P1b (done). Decision: the multi-droplet (M) track uses a **2x** deadline.

What was done
- Experiment 24 (`experiments/exp24_multi_deadline.py`): the 4 reference routers of Exp 12/13
  (health-aware A* fixed shape, Shiro 2022 velocity-aware, sequential reshaping, joint planning +
  joint re-planning) re-run on the same 3,200 tasks (2 and 3 droplets, 10-80 % blocked, 200 tasks each,
  same seeds) with only the 10x budget, storing each router's finishing time per task. The routers use
  the budget only as the loop limit, so on-time success at any deadline s*T is read exactly from that
  one run (solved and t < ceil(s*T)). Deadlines 1.5x, 1.75x, 2x, 2.5x, 3x.
- All 10-80 % levels were run (not only 50-80 %), since a longer deadline also moves the lower levels.
- Run: visible window, 15 processes, 1,157 s (19 min) wall time.

Numbers (`results/multi_deadline/`)
- Sanity check: the 1.5x and 10x counts equal the stored Exp 13 table on **64/64 rows** (all 4 routers,
  all 16 settings), so Experiment 24 reproduces Exps 12/13 exactly.
- Tier counts over the 16 M levels (best router's on-time success):
  1.5x easy 3 / medium 3 / hard 2 / stress 8; 1.75x 5/3/2/6; **2x 6/3/3/4**; 2.5x 8/3/2/3; 3x 10/2/2/2.
  No level is excluded at any deadline (eventual success >= 0.985).
- Best on-time success at 2x: 2 droplets 1.000 / 1.000 / 0.950 / 0.780 / 0.410 / 0.170 / 0.035 / 0.000
  (10 ... 80 %); 3 droplets 0.995 / 0.995 / 0.940 / 0.740 / 0.360 / 0.130 / 0.005 / 0.000.
- The longer deadline separates routers more, not less. On-time tasks of 200 (HA* / Shiro / sequential
  reshaping / joint), 3 droplets 40 %: 1.5x 15 / 8 / 27 / 35, 2x 81 / 65 / 88 / 148; 3 droplets 50 %:
  1.5x 1 / 2 / 4 / 7, 2x 23 / 22 / 46 / 72; 2 droplets 50 %: 1.5x 8 / 6 / 9 / 11, 2x 53 / 41 / 74 / 82.
- Why 2x and not 2.5x: 2x halves the stress levels (8 -> 4) and gives 6 medium + hard levels; 2.5x
  makes 8 of 16 levels easy (sanity-only) while removing just one more stress level.

What did not work / caveats
- 70-80 % blocked stay stress even at 3x (best on-time <= 0.045 at 80 %, 0.225-0.335 at 70 % only at
  3x). These levels still separate routers on eventual success (80 %, 3 droplets: Shiro 15, HA* 142,
  sequential reshaping 179, joint 197 of 200), so they remain as stress tier, not excluded.
- The deadline is relative to T = the longest single-droplet least time ignoring the other droplets,
  so part of the 1.5x failure is congestion that no router can avoid; a joint least-time bound (CBS
  with the time cost) would be a fairer T but needs another run. Logged as an open question, not done.
- Tests: no package code was touched (only a new experiment script), so no pytest run.

Files: `experiments/exp24_multi_deadline.py` (new); `results/multi_deadline/` (`per_task.csv` 130 KB,
`on_time_by_deadline.csv`, `tiers_by_deadline.csv`, `sanity_vs_exp13.csv`, `multi_deadline.png`,
`run_log.txt`); `docs/research/benchmark_spec.md` (M deadline set to 2x, open question closed);
`docs/research/backlog.md` (P1b ticked).

Next step: P2 (metric formulas and the scoring script: on-time, eventual, paired time, paired
bootstrap 95 % CIs; can be tested directly on `results/multi_deadline/per_task.csv`).

## 2026-12-17: P1, benchmark spec and difficulty tiers (Experiment 23)

Backlog item: P1 (done). New item P1b split off.

What was done
- `docs/research/benchmark_spec.md` (draft v0.1): design principles (frozen tasks, common random
  numbers, one router API), the common chip/droplet/wear model, 8 tracks each tied to an existing
  protocol (B blockage = Exp 6, R reshaping = Exp 9/10, M multi-droplet = Exp 12/13/20, L lifetime =
  Exp 11/16, S sensing = Exp 17, D hidden defects = Exp 18, A bioassays = Exp 14, LG Liang meda-env
  = Exp 21/22), time budgets (1.5x deadline, 10x eventual, Liang's own step limit for LG), task-set
  sizes and seeds, train/val/test split, and the reference routers already run per track.
- Difficulty tiers defined by a rule on the best reference router's on-time success s* and
  eventual success e*: easy s* >= 0.85, medium 0.40-0.85, hard 0.10-0.40, stress s* < 0.10 with
  e* >= 0.50 (scored on eventual success and time), excluded otherwise.
- Experiment 23 (`experiments/exp23_tier_calibration.py`): applies the rule to the stored Exp 6 and
  Exp 13 result tables. No new simulation (runs in about 1 s), so no visible-window run today.

Numbers (Experiment 23, `results/benchmark_tiers/tiers.csv`; best router is health-aware A* in B,
joint planning in M at most levels)
- B soft 3x3: easy 10-30 % (s* 0.997 / 0.970 / 0.860), medium 40 % (0.617), hard 50-60 %
  (0.277, 0.103), stress 70-80 % (s* 0.023 / 0.003, e* 0.950 / 0.817), excluded 90 % (e* 0.273).
- B soft + worn: no easy level (s* 0.647 at 10 %), medium 10-20 %, hard 30-40 %, stress 50-80 %,
  excluded 90 %.
- B hard walls + worn (1x1): medium 10-40 % (0.837 ... 0.420), hard 50 % (0.167), excluded 60-90 %
  (e* 0.177 at 60 %; only 25 % / 2 % of goals reachable at 60 / 70 %).
- M 2 droplets: easy 10-20 % (0.985, 0.880), medium 30 % (0.610), hard 40 % (0.260), stress 50-80 %.
- M 3 droplets: easy 10 % (0.945), medium 20-30 % (0.810, 0.515), hard 40 % (0.175), stress 50-80 %.

What did not work / issues found
- The 1.5x deadline makes half of the multi-droplet levels (8 of 16) stress tier: on-time success
  <= 0.055 for every router while every droplet is eventually delivered on >= 98.5 % of tasks. As it
  stands these levels cannot separate routers on on-time success. Split off as P1b.
- The easy tier leaves only 0.003-0.14 on-time success to gain, so the headline leaderboard number
  is set to the mean over medium + hard.
- Tiers for tracks L, S, D, A and LG could not be computed: their stored summaries do not have the
  per-setting best-router rows needed (and the Exp 21 per-game CSVs are not in this worktree). Left
  for R2.

Files: `docs/research/benchmark_spec.md` (new), `experiments/exp23_tier_calibration.py` (new),
`results/benchmark_tiers/tiers.csv` (new), `docs/research/backlog.md` (P1 ticked, P1b added).
No package code touched, so no tests were run.

Next step: P1b (multi-droplet deadline: re-run the Exp 13 reference routers on 50-80 % blocked with a
2x deadline, about 1 hour on 14 processes), then P2 (metric formulas and the scoring script).

## 2026-12-09: M1, prior-art check for a MEDA routing benchmark

Backlog item: M1 (done).

What was done
- Literature and code search (web, OpenAlex, GitHub, DataCite and the Mendeley API) for any existing
  MEDA or DMFB *routing* benchmark suite. Written up in `docs/research/benchmark_novelty.md`.
- No compute run was needed today.

Findings
- **No MEDA routing benchmark suite found** (about 75% confidence; IEEE Xplore, ACM DL and Scholar
  could not be searched from here).
  - Liang `meda-env`: a PettingZoo simulator, last commit June 2021, no frozen tasks.
  - Elfar `melfar87/MEDA`: reference code with a test-case generator, no suite.
  - Classic DMFB Suites I-III (2006-2009): no wear model and no public download found.
  - 2025-2026 MEDA routing papers (about 10 screened: Tokyo Tech, Shiro / Hamachiyo, VLSID 2026,
    VGAE 2026): each uses its own instances and metrics.
- Closest things to a benchmark:
  - FlockRoute dataset (Mendeley, Oct 2026, active-matrix DMF). It is only a 14 KB `figdata.xlsx`.
  - The Utah MFDA suite and CIDARLAB benchmarks: flow-based microfluidics, a different technology,
    but a precedent that this kind of paper gets published.
- Overlap to cite, not claim: `codebreaker32/meda` (another BTP, Sept-Nov 2026) already has a
  Gymnasium MEDA env (`MEDA-Routing-v0`) reimplementing Elfar TCAD 2023 with 3 routers. So we
  must not claim "first Gymnasium MEDA env".
- Safe claim (in `benchmark_novelty.md`): first open MEDA routing benchmark with frozen, versioned
  task sets including wear, graded health, hidden defects and sensing cost; fixed metrics; one
  router API; reference results from several router families.

What did not work / new risk
- Kundu et al. TIST 2025 is open access on the TUM repository (link in `papers_needed.md`). Its
  body text could not be extracted: glyph-encoded fonts, and no poppler or pypdf on the laptop. The
  readable figure labels include "Shape changing information: Morphing, Splitting" next to
  "Routing cost". This raises the novelty risk for track S (health-aware reshaping). Gokul to read
  Sections 3-5.

Files: `docs/research/benchmark_novelty.md` (new), `docs/research/papers_needed.md` (Kundu
open-access link; FlockRoute, Utah suite, Suites I/II added), `docs/research/backlog.md`.

Next step: P1, write `docs/research/benchmark_spec.md` (tracks, tiers, chip sizes, droplet model,
time budgets), reusing the protocols of Experiments 6, 11, 17, 18, 20 and 21 so that the
reference numbers already exist.

## 2026-12-08 (evening): new main target, benchmark paper

- Gokul set the main target: a benchmark paper that others use to compare their routers with all
  existing MEDA routing algorithms. Backlog reordered (M, P, Q, R, S, T). A1 is kept as done (S1).
- Next step: M1, check that no MEDA routing benchmark suite exists yet, then P1 (spec).

## 2026-12-08: A1, droplet reshaping in Liang et al.'s simulator (Experiment 22)

Backlog item: A1 (done).

What was done
- `medaroute/liang_env.py`: a droplet may now change shape in Liang et al.'s simulator, without
  editing their `meda.py`. `SHAPES` = 7x7, 6x8, 8x6, 5x10, 10x5 (area within one electrode of 49,
  since an exact 49 is only 7x7 or 1x49; aspect ratio at most 2). Actions 0-7 are their moves,
  action 8 + k reshapes to `SHAPES[k]` around the same centre (shifted onto the chip at the edges).
  A `ShapedDroplet` subclass of their `Droplet` allows rectangles and keeps radius 3, so their
  arrival and too-close rules are unchanged. A reshape succeeds with the mean health of the NEW
  footprint (their `getMoveProb` is wrapped on the env instance). New: `enable_reshaping`,
  `step_shaped`, `footprint`, `shape_prob_maps`, and `run_episode(..., reshape=True)`.
  On arrival a droplet becomes their 7x7 goal droplet (their own rule).
- `tests/test_liang_reshape.py`, 6 tests: area and aspect kept, footprint on the chip and centred,
  3,000 random moves/reshapes keep the shape and stay on the chip, reshape success uses the new
  footprint (never succeeds onto dead electrodes, always onto healthy ones), probability maps equal
  their own `getMoveProb`, and with reshaping enabled but unused 40 games give exactly the same
  results, usage and health as their unchanged simulator. Full suite: 53 passed.
- Experiment 22 (`experiments/exp22_reshape_headroom.py`, 87 s on 10 processes): how much reshaping
  could help before building the planner. Experiment 21 protocol (30x60 chip, 2 droplets, 2,000 games
  in a row per chip, 5 chips per setting), health-aware planner WITHOUT reshaping; at every step of
  every unfinished droplet: move-success probability of its 7x7 footprint vs the best of the 5 shapes
  at the same centre. Mean over 5 chips, +- = 95% CI (t, 4 df).

| degrade | games | all arrived | p (7x7) | p (best shape) | gain | steps with gain > 0.05 | expected tries per move 7x7 -> best |
|---|---|---|---|---|---|---|---|
| 0.5 | 1-500 | 96.5% | 0.833 | 0.849 | +0.016 +- 0.002 | 5.7% | 1.22 -> 1.20 |
| 0.5 | 501-1000 | 95.9% | 0.655 | 0.682 | +0.027 +- 0.002 | 18.3% | 1.55 -> 1.49 |
| 0.5 | 1001-1500 | 95.5% | 0.601 | 0.631 | +0.030 +- 0.003 | 21.4% | 1.69 -> 1.61 |
| 0.5 | 1501-2000 | 95.7% | 0.582 | 0.613 | +0.030 +- 0.002 | 22.8% | 1.75 -> 1.66 |
| 1.0 | 1-500 | 94.3% | 0.525 | 0.544 | +0.019 +- 0.001 | 6.8% | 2.53 -> 2.37 |
| 1.0 | 501-1000 | 57.5% | 0.141 | 0.156 | +0.015 +- 0.001 | 4.0% | 11.55 -> 9.72 |
| 1.0 | 1001-1500 | 16.8% | 0.067 | 0.079 | +0.012 +- 0.001 | 1.9% | 29.83 -> 20.49 |
| 1.0 | 1501-2000 | 5.8% | 0.042 | 0.052 | +0.009 +- 0.001 | 0.8% | 57.49 -> 33.25 |

What this says (honestly)
- The LOCAL headroom (same centre, best shape) is small: +0.01 to +0.03 in move-success probability,
  about 5% fewer expected tries per move on the half-degradable chip. Most of the chip wears evenly
  under a 7x7 droplet, and every shape covers ~49 of the same random electrodes.
- With every electrode degradable (degrade 1.0) the chip is dead after ~1,000 games (p ~ 0.04 under
  any shape); reshaping cannot rescue it. The larger drop in expected tries there (57 -> 33) comes
  from a few nearly dead positions (1/p is convex, p clipped at 1e-3), not from a broad gain: do not
  quote it as a headline.
- Not measured yet: the path-level gain. A reshaped droplet can take routes the 7x7 cannot use well
  (thin shapes along a worn corridor's healthy edge), which a planner over (position, shape) can
  exploit. Experiment 9 found its gain mostly that way. This is what A2 measures.

Files: `medaroute/liang_env.py`, `tests/test_liang_reshape.py`, `experiments/exp22_reshape_headroom.py`,
`results/liang_reshape/` (headroom_steps.csv per chip and quarter, headroom_summary.csv, run_log.txt).
Liang's `meda.py` stays in `data/liang_meda_env/` (gitignored, downloaded on first use).

Next step: A2. Cost-to-go over (centre, shape) in this simulator (states 30x60x5, moves keep the
shape, reshape actions with 1 / p(new footprint)), plug into PlannerAgent; pilot on 2 droplets,
degrade 0.5, 5 chips x 2,000 games against the Experiment 21 health-aware planner on the same games.
If the gain stays under ~1 point of arrival rate, note it as a negative result for random
degradation and test a structured-wear chip (worn corridors) before A3.

## 2026-12-08: set-up

- Started the daily routine on branch `research-daily` (based on `liang-benchmark`, which
  has Experiment 21 and the Liang et al. simulator wrapper).
- Wrote the ordered backlog (`backlog.md`). First item: A1, reshaping in the Liang simulator.
- Next step: A1.
