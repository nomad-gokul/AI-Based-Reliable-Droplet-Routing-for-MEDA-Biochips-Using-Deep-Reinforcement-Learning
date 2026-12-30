# MEDA routing benchmark: specification (draft v0.1, 17 Dec 2026)

Backlog item P1. This fixes *what* the benchmark contains before any package code is written
(Q1-Q4). Every track reuses a protocol we have already run, so reference numbers exist for it on
day one; the source experiment is named in each track. Metric formulas and the scoring script:
`benchmark_metrics.md` (P2). Parameter sources are P3.

Working name: **MEDABench** (package `medabench`, task sets `v1.0`).

## 1. Design principles

1. **Frozen tasks.** A task is fully determined by its stored record (chip, droplets, goals, seed of
   the move-outcome dice). Two routers on the same task see the same chip and the same random
   numbers for move outcomes (common random numbers), so comparisons are paired.
2. **One router API** (Q2): `plan(observation, budget) -> action per droplet`, called every time
   step. The observation states exactly what the router may see in each track (true health,
   sensed health, or nothing).
3. **Tiers from reference results**, not from guesses (section 4, Experiment 23).
4. **Honest scope.** Simulation only. Each track says which physical effects it models and which
   it does not (no volume change on mixing, no evaporation, no electrode-level electrical model).
5. **Small.** Task sets stay under ~50 MB total so they can live on Zenodo and in CI.

## 2. Common model

| Item | Setting | Source in repo |
|---|---|---|
| Chip | W x H microelectrodes, each with health h in [0, 1] | `medaroute/env.py`, `shapes.py` |
| Droplet | rectangle of electrodes; centre and shape are the droplet state | `shapes.py` |
| Moves | 8 directions (single droplet tracks) or 4 + wait (multi-droplet); a move succeeds with probability p(footprint) | Liang 2021 / Elfar 2021 models |
| p(footprint) | **mean** health under the new footprint (Liang model) or **frontier set** health (Elfar model); fixed per track | `blockage.py`, `shapes.FrontierChip` |
| Wear | per actuation; Elfar D = tau^(n / c) or Liang tau^floor(n/50); fixed per track | `shapes.elfar_degradation`, `liang_env.py` |
| Droplet model | two settings per track: **fixed** shape, or **reshaping allowed** (equal area, aspect ratio <= 2, reshape succeeds with health of the new footprint) | Exp 9, 10, 22 |
| Speed | fixed-shape tracks: 1 step per move; reshaping tracks: shape-dependent duration (Shiro 2022) | `shapes.py` |
| Contamination | multi-droplet: two droplets closer than one free electrode (our tracks) or 1.5 (r_i + r_j) (Liang track) is a violation | Exp 13, 21 |

## 3. Tracks

Each track has a short ID used in file names and on the leaderboard.

| ID | Track | Protocol (source) | Chip | Droplets | What varies | Router sees |
|---|---|---|---|---|---|---|
| **B** | Blockage sweep | Exp 6 | 30x30 | 1, 3x3 (soft) / 1x1 (hard) | blockage b = 10 ... 90 %; sub-tracks `soft`, `soft+worn`, `hard+worn` | true health |
| **R** | Reshaping under blockage | Exp 9, 10 | 30x30 | 1, 12-electrode | b = 10 ... 80 % | true health |
| **M** | Multi-droplet | Exp 12, 13, 20 | 30x30 and 40x40 | 2, 3, 4 | b = 10 ... 80 % | true health |
| **L** | Lifetime wear | Exp 11, 16 | 30x30, 6 fixed sites | 1, 12-electrode | 1,500 jobs in a row on one chip; Elfar and simple wear models | true health |
| **S** | Sensing cost | Exp 17 | 30x30, 6 sites | 1 | reads cost charge cycles (omega = 1) and wear the electrode; 2-bit sensor | only what it reads (+ move outcomes) |
| **D** | Hidden defects | Exp 18 | 30x30, 6 sites | 1 | 5 % electrodes dead when actuated, healthy when read; cluster 1 and 2 | sensed health, not the defects |
| **A** | Bioassays | Exp 14 | 30x30 with reservoirs, 4 mixers, 2 detectors | sequence from the assay graph | in-vitro, protein, PCR (UCR MFSimStatic graphs) run back to back on one wearing chip | true health (3-bit sensed in the Elfar setting) |
| **LG** | Liang meda-env compatibility | Exp 21, 22 | 30x60 | 2, 3, 4, 7x7 | per_degrade 0, 0.5, 1.0; 2,000 games in a row per chip; fixed shape and reshaping | their observation (+ health map as an option) |

Notes per track
- **B**: the `hard+worn` sub-track is a percolation problem above ~55 % blockage: only 25 % of
  goals are reachable at 60 % and 2 % at 70 % (Exp 6 `reachable_tasks`). Those levels are excluded
  (section 4), not scored as router failures.
- **M**: the 4-droplet and 40x40 set-ups use the Experiment 20 task folders (`results/rl_multi/tasks/`,
  generator seeds stored). Multi-droplet success = **every** droplet on time and no contamination.
- **L / S / D / A** are *sequence* tracks: the score is over the whole job sequence on one chip
  (lifetime), so a router's earlier choices change later tasks. Tasks are stored as (chip seed,
  site seed, job list); the chip itself evolves, and is therefore not stored per job.
- **LG** uses Liang et al.'s unmodified `meda.py` at a fixed commit (downloaded, not
  redistributed; Apache-2.0) through `medaroute/liang_env.py`; its reshaping setting is ours (A1).

## 4. Difficulty tiers

Rule (applied per track and setting, from the on-time success s* of the **best** reference router
and its eventual success e* within the 10x budget):

| Tier | Rule | Scored on |
|---|---|---|
| easy | s* >= 0.85 | on-time success, time |
| medium | 0.40 <= s* < 0.85 | on-time success, time |
| hard | 0.10 <= s* < 0.40 | on-time success, time |
| stress | s* < 0.10 and e* >= 0.50 | eventual success, time (on-time is reported but near zero for every router) |
| excluded | s* < 0.10 and e* < 0.50 | not scored (mostly infeasible tasks) |

The tiers are recomputed whenever a new reference router beats s*, but the **task sets are not
regenerated**: a tier is a label on a frozen setting. Experiment 23 applies the rule to the stored
Exp 6 and Exp 13 results (`results/benchmark_tiers/tiers.csv`):

| Track / setting | easy | medium | hard | stress | excluded |
|---|---|---|---|---|---|
| B soft (3x3 droplet) | 10-30 % | 40 % | 50-60 % | 70-80 % | 90 % |
| B soft + worn | - | 10-20 % | 30-40 % | 50-80 % | 90 % |
| B hard walls + worn (1x1) | - | 10-40 % | 50 % | - | 60-90 % |
| M, 2 droplets | 10-20 % | 30 % | 40 % | 50-80 % | - |
| M, 3 droplets | 10 % | 20-30 % | 40 % | 50-80 % | - |

Consequences for the benchmark
- The **easy** tier leaves 0.003-0.14 of on-time success to gain over health-aware A* / joint
  planning; it is a sanity tier, not where routers are separated. The headline leaderboard number
  is the mean over **medium + hard**.
- Half of the multi-droplet levels (8 of 16) are **stress** (on-time <= 0.055 for every router, but every
  droplet is eventually delivered on >= 98.5 % of tasks). With a 1.5x deadline these settings only
  separate routers on time and eventual success. **Settled by Experiment 24 (P1b): the M track uses a
  2x deadline**, which leaves 4 of 16 levels stress (70-80 %); the M tiers at 2x are: 2 droplets easy
  10-30 %, medium 40-50 %, hard 60 %, stress 70-80 %; 3 droplets easy 10-30 %, medium 40 %, hard
  50-60 %, stress 70-80 % (`results/multi_deadline/tiers_by_deadline.csv`).
- Tiers for L, S, D, A and LG need per-job or per-chip reference rows that are not in the stored
  summaries; they are computed in R2 when the baselines are re-run through the benchmark runner.

## 5. Time budgets

- **Deadline** T = 1.5 x the least possible time of the task on a fresh (all-healthy) chip, with the
  droplet model of the track (reshaping tracks: least time of a reshaping droplet), the bioassay
  deadline of Exp 6-20. Multi-droplet (M): **2 x** the longest single-droplet least time (Experiment 24;
  1.5x left 8 of 16 M levels in the stress tier). M results also report the 1.5x number for comparison
  with Experiments 12/13.
- **Eventual** budget 10 x the least time; a run that exceeds it is a failure.
- **What a router is told.** In the medabench single-droplet scorer the router plans with the run's budget, not the
  deadline: on time is read from the long-budget run (a fixed route gives the same time in both runs, since both use
  the same random numbers). A router that wants to aim at the deadline computes it from the public rule, as
  `deadline-dp` and `hv-pick-on-time` do: ceil(1.5 x least time of the time-only route on the sensed chip). Found when
  a router took its budget for the deadline (log 2026-12-30 (43)); a v1.1 option could pass the deadline explicitly.
- **LG**: Liang et al.'s own step limit (w + l = 90 for 30x60).
- **Decision time** is reported, not limited, in v1.0 (Python routers on one CPU core). A
  real-time limit (for example 10 ms per step) is a candidate for v1.1.

## 6. Sizes of the frozen task sets (v1.0)

| Track | Settings | Tasks per setting | Repeats (dice) | Source of seeds |
|---|---|---|---|---|
| B | 3 sub-tracks x 9 levels | 300 | 1 | Exp 6 generator |
| R | 2 modes x 9 levels | 300 | 1 | Exp 9 generator |
| M | (2, 3, 4 droplets) x levels, 30x30; 3 droplets 40x40 | 200 (Exp 13 levels) / 300 test (Exp 20) | 8 dice on Exp 20 tasks | Exp 12/13, Exp 20 task folders |
| L | 2 wear models | 1 chip x 1,500 jobs (frozen); scored on the first 1,000 (Exp 11) | 10 chips (2-11) | Exp 11/16 |
| S | 2 parameter sets (pcb, sim) | 1 chip x 1,500 jobs (frozen); scored on the first 600 (Exp 17) | 20 chips (10 run so far) | Exp 17 |
| D | hidden 5 %, cluster 1 / 2 | 1 chip x 1,000 jobs (frozen); scored on the first 400 (Exp 18) | 10 chips | Exp 18 |
| A | 3 assays | runs back to back until the chip fails | 5 chips | Exp 14 |
| LG | (2, 3, 4) x degrade (0, 0.5, 1.0) x shape (fixed, reshaping) | 2,000 games | 5 chips | Exp 21 `task_list` |

**Sequence length (decided 23 Dec 2026, Exp 28):** the frozen job lists are longer than what is
scored. On track D with 1,000 jobs, jobs 401-1,000 were on time 0.1 % of the time (jobs 1-400:
43.1 %, 18 chip runs) but took 86 % of the routing time: the chip is past its usable life (~200
jobs) and every late job runs to its 10 T budget. v1.0 scores the first 400 (D), 600 (S) and
1,000 (L) jobs, the lengths of Exps 18, 17 and 11; all are well past end of life.

A **train / validation / test** split is fixed for learning routers: test seeds are the ones above
(they reproduce our published numbers); training and validation seeds come from disjoint seed
ranges (as Exp 20 already does: train from 9,000,000).

## 7. Metrics (defined in P2)

On-time success; eventual success; routing time on tasks solved by both routers (paired);
contamination violations (multi-droplet); jobs until the first failure and dead electrodes at the
end (sequence tracks); number of health reads and charge cycles spent on sensing (S, D); decision
time per step. 95 % CIs by paired bootstrap over tasks (or over chips for sequence tracks).

## 8. Reference results already available (per track)

| Track | Reference routers with stored results |
|---|---|
| B | A*, health-aware A*, PPO (12x12 only) |
| R | A*, health-aware A*, reshaping A*, health-aware reshaping A* |
| M | health-aware A* (sequential), Shiro 2022 (sequential), sequential reshaping, joint planning (CBS), learned plan critic (Exp 20) |
| L | health-aware A*, Shiro 2022, health- and velocity-aware reshaping, wear anticipation; wear-aware A* (Exp 16) |
| S | oracle, blind, none, full_step (Elfar TCAD 2023), full_job (Elfar DATE 2021), periodic, ours + ablations |
| D | the Exp 18 policies (`medaroute/hidden_faults.py`) |
| A | A*, health-aware A*, Keszocze 2017, Shiro 2022, health- and velocity-aware reshaping |
| LG | Liang static router, our planner (health-blind and health-aware); Liang MARL only under-trained (negative result, Exp 21) |

## 9. Open questions (to settle in P2 / Q1)

- ~~Whether the 1.5x deadline is too tight for multi-droplet tracks.~~ Settled (Experiment 24,
  2026-12-18): 2x for the M track.
- Whether to keep the 12x12 PPO setting of Exp 6 as a "small chip" sub-track for learning routers.
- Licence of the UCR assay graphs (academic non-commercial): the benchmark can only ship the
  download script, not the graphs.
