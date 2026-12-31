# MEDA routing benchmark v1.0: leaderboard (draft)

Every number is read from the scored files of Experiments 27-31 (`results/runner_*`); nothing is estimated. v1.0 rules: on time = delivered and t <= ceil(s T); eventual = within 10 T; sequence tracks use Elfar's 2:1 shape library and T_r2. Differences are against the track's reference router, with 95 % paired bootstrap CIs over tasks (per-task tracks) or chips (sequence tracks). Rebuild: `python experiments/build_leaderboard_v1.py`.

## Summary across every frozen track (Exps 249-252)

| kind | tracks with the reference routers run | ours first | lead clear of zero |
|---|---|---|---|
| single droplet (five planners) | 101 | 101 | 100 (not the unit-speed check, V-soft-unit) |
| chip life | 30 | 30 | 30 |
| several droplets (joint planning) | 19 | 19 | 19 |
| bioassays (runs before the first late run) | 35 | 33 first or level | 25 (short 30 x 30 assays tie; two low-sensor tracks without calibration n.s. behind) |

Full tables: `results/benchmark_scoring/SUMMARY_first_{everywhere,life,multi,assays}.md`.

## Track B: Single droplet under blockage (Exp 6 tasks)

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health-aware A* | 45.4 % | +0.0 [+0.0, +0.0] | 89.4 % | 1.000 [1.000, 1.000] |
| A* | 13.7 % | -31.6 [-33.0, -30.3] | 55.6 % | 1.464 [1.444, 1.485] |

## Track R: Reshaping under blockage (Exp 9 tasks)

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health-aware reshaping A* | 49.5 % | +29.1 [+27.1, +31.1] | 90.2 % | 0.863 [0.852, 0.873] |
| Reshaping A* | 27.6 % | +7.2 [+5.2, +9.1] | 31.3 % | 1.168 [1.140, 1.204] |
| Health-aware A* | 20.4 % | +0.0 [+0.0, +0.0] | 68.6 % | 1.000 [1.000, 1.000] |
| A* | 11.2 % | -9.2 [-10.5, -7.9] | 31.3 % | 1.184 [1.159, 1.219] |

## Track M: Multi-droplet, 2 and 3 droplets (Exp 12/13 tasks)

Deadline 2x; headline = on-time over the medium + hard tiers; reference: Joint planning + joint re-planning (new).

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Joint planning + joint re-planning (new) | 45.1 % | +0.0 [+0.0, +0.0] | 99.2 % | 1.000 [1.000, 1.000] |
| Sequential reshaping (Experiment 12) | 34.2 % | -10.9 [-13.3, -8.5] | 96.2 % | 1.104 [1.093, 1.115] |
| Health-aware A* (fixed shape) (sequential) | 25.9 % | -19.2 [-21.8, -16.5] | 86.9 % | 1.189 [1.176, 1.202] |
| Velocity-aware routing [Shiro 2022] (sequential) | 22.4 % | -22.7 [-25.3, -20.0] | 38.8 % | 1.287 [1.265, 1.309] |

## Track ML: Multi-droplet, large (Exp 20 test tasks: 4 droplets on 30x30, 3 on 40x40)

Deadline 2x; reference: joint planning. At 2x the tier rule labels 5 of the 6 settings easy (the best router is on time >= 85 %), so the headline (medium + hard) is the single setting k4_s30_b0.40; the per-setting on-time is shown too.

| Router | headline on-time | vs ref (pts) | k3_s40_b0.20 | k3_s40_b0.30 | k3_s40_b0.40 | k4_s30_b0.20 | k4_s30_b0.30 | k4_s30_b0.40 |
|---|---|---|---|---|---|---|---|---|
| Joint planning + joint re-planning (new) | 74.0 % | +0.0 [+0.0, +0.0] | 100 % | 98 % | 86 % | 98 % | 91 % | 74 % |
| Sequential reshaping (Experiment 12) | 36.0 % | -38.0 [-49.0, -27.0] | 91 % | 85 % | 59 % | 61 % | 49 % | 36 % |
| Health-aware A* (fixed shape) (sequential) | 27.0 % | -47.0 [-58.0, -36.0] | 89 % | 71 % | 47 % | 61 % | 40 % | 27 % |
| Velocity-aware routing [Shiro 2022] (sequential) | 25.0 % | -49.0 [-59.0, -38.0] | 88 % | 75 % | 49 % | 67 % | 48 % | 25 % |

## Track D: Hidden defects (Exp 18 sites; 2 settings x 10 chips x 400 jobs)

Reference: counts. Usable life = jobs until the rolling on-time share (50 jobs) first drops below 0.5.

| Router | on-time | vs ref (pts) | usable life (jobs) | vs ref (jobs) | reads / job | dead at end |
|---|---|---|---|---|---|---|
| oracle | 48.8 % | +5.5 [+4.2, +6.8] | 214 | +22.6 [+14.6, +31.1] | 0.0 | 66 |
| ours | 45.7 % | +2.3 [+1.2, +3.4] | 200 | +9.2 [+4.3, +14.3] | 0.0 | 67 |
| counts | 43.4 % | +0.0 [+0.0, +0.0] | 191 | +0.0 [+0.0, +0.0] | 0.0 | 68 |
| blacklist | 43.1 % | -0.3 [-1.4, +0.9] | 193 | +2.0 [-3.1, +7.0] | 0.0 | 69 |
| elfar | 26.7 % | -16.7 [-17.8, -15.6] | 131 | -60.1 [-70.2, -50.8] | 900.0 | 110 |

## Track S: Sensing cost (Exp 17 sites; 2 settings x 10 chips x 600 jobs)

Reference: ours. Usable life = jobs until the rolling on-time share (50 jobs) first drops below 0.5.

| Router | on-time | vs ref (pts) | usable life (jobs) | vs ref (jobs) | reads / job | dead at end |
|---|---|---|---|---|---|---|
| oracle | 35.9 % | +0.9 [+0.4, +1.3] | 233 | +4.8 [+0.7, +9.2] | 0.0 | 106 |
| ours | 35.0 % | +0.0 [+0.0, +0.0] | 228 | +0.0 [+0.0, +0.0] | 32.3 | 117 |
| none | 34.9 % | -0.1 [-0.6, +0.3] | 225 | -3.2 [-7.5, +1.1] | 0.0 | 116 |
| counts | 34.9 % | -0.1 [-0.8, +0.4] | 226 | -1.6 [-5.7, +2.6] | 0.0 | 125 |
| periodic | 34.6 % | -0.5 [-1.0, +0.1] | 227 | -0.6 [-6.0, +4.3] | 36.0 | 116 |
| route_all | 32.8 % | -2.2 [-2.8, -1.7] | 216 | -12.2 [-17.1, -7.9] | 84.5 | 131 |
| full_job | 21.3 % | -13.8 [-14.4, -13.2] | 150 | -78.3 [-83.7, -73.0] | 900.0 | 355 |
| blind | 20.6 % | -14.4 [-15.6, -13.1] | 142 | -86.3 [-97.5, -75.0] | 0.0 | 245 |

## Track L: Lifetime wear (Exp 11 sites; 2 wear models x 10 chips x 1,000 jobs)

Reference: Health- and velocity-aware reshaping. Usable life = jobs until the rolling on-time share (50 jobs) first drops below 0.5.

| Router | on-time | vs ref (pts) | usable life (jobs) | vs ref (jobs) | reads / job | dead at end |
|---|---|---|---|---|---|---|
| Health- and velocity-aware reshaping | 37.0 % | +0.0 [+0.0, +0.0] | 313 | +0.0 [+0.0, +0.0] | 0.0 | 219 |
| + wear anticipation (new) | 32.0 % | -4.9 [-5.7, -4.1] | 248 | -64.8 [-83.6, -47.1] | 0.0 | 251 |
| Health-aware A* (fixed shape) | 30.3 % | -6.7 [-7.2, -6.1] | 249 | -64.5 [-82.1, -47.0] | 0.0 | 242 |
| Velocity-aware routing [Shiro 2022] | 27.6 % | -9.4 [-10.2, -8.6] | 230 | -83.2 [-104.2, -62.8] | 0.0 | 241 |

## Track LG: Liang et al. meda-env, degrade 0.5 (n = 2, 3, 4 x 5 chips x 2,000 games)

Reference: Health-aware planner. Usable life = jobs until the rolling on-time share (50 jobs) first drops below 0.5.

| Router | on-time | vs ref (pts) | usable life (jobs) | vs ref (jobs) | reads / job | dead at end |
|---|---|---|---|---|---|---|
| Windowed space-time planner (Exp 75) | 74.8 % | +7.0 [+6.5, +7.4] | 1409 | +223.3 [+88.7, +361.5] | 0.0 | 613 |
| Health-aware planner | 67.9 % | +0.0 [+0.0, +0.0] | 1186 | +0.0 [+0.0, +0.0] | 0.0 | 571 |
| Planner (health-blind) | 66.8 % | -1.1 [-1.6, -0.6] | 1085 | -100.3 [-333.9, +106.0] | 0.0 | 555 |
| Static router (Liang baseline) | 32.0 % | -35.8 [-36.4, -35.2] | 326 | -859.3 [-1066.6, -627.3] | 0.0 | 557 |

## Published routers on the realistic droplet (Experiment 34)

Tracks of the `medabench` package with Elfar et al.'s 2:1 shape limit; Keszocze 2017, Shiro 2022, Elfar 2023 (deep RL, rebuilt) and Liang 2021 (multi-agent RL, rebuilt). Built by `experiments/exp34_published_routers.py`.

#### Track V-soft

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 47.1 % | +9.6 [+7.2, +12.0] | 87.5 % | 0.944 [0.937, 0.951] |
| Health-aware A* | 37.6 % | +0.0 [+0.0, +0.0] | 81.7 % | 1.000 [1.000, 1.000] |
| Shiro 2022 | 32.9 % | -4.7 [-7.4, -1.9] | 58.2 % | 1.114 [1.093, 1.138] |
| A* | 21.2 % | -16.3 [-19.0, -13.8] | 56.3 % | 1.221 [1.198, 1.247] |
| Keszocze 2017 | 21.2 % | -16.3 [-19.0, -13.8] | 56.3 % | 1.221 [1.198, 1.247] |
| Elfar 2023 (deep RL, rebuilt) | 5.8 % | -31.8 [-34.8, -28.8] | 48.8 % | 1.502 [1.469, 1.535] |

Tiers: b0.10 easy, b0.20 easy, b0.30 medium, b0.40 medium, b0.50 hard, b0.60 stress, b0.70 stress, b0.80 stress, b0.90 stress. Stored on-time flags that differ from the v1.0 rule: 164.

#### Track V-hard

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 52.1 % | +13.9 [+12.2, +15.6] | - | 0.944 [0.936, 0.952] |
| Shiro 2022 | 48.1 % | +9.9 [+8.1, +11.7] | - | 0.970 [0.961, 0.979] |
| Health-aware A* | 38.2 % | +0.0 [+0.0, +0.0] | - | 1.000 [1.000, 1.000] |
| Keszocze 2017 | 37.9 % | -0.3 [-2.1, +1.5] | - | 1.024 [1.014, 1.034] |
| A* | 31.1 % | -7.1 [-8.5, -5.7] | - | 1.045 [1.038, 1.052] |
| Elfar 2023 (deep RL, rebuilt) | 6.7 % | -31.5 [-33.5, -29.5] | - | 1.384 [1.345, 1.428] |

Tiers: b0.02 medium, b0.04 medium, b0.06 medium, b0.08 medium, b0.10 hard, b0.12 hard, b0.15 excluded, b0.20 excluded. Stored on-time flags that differ from the v1.0 rule: 111.

#### Track V-soft-elfar

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 46.4 % | +9.2 [+6.9, +11.7] | 87.2 % | 0.928 [0.921, 0.934] |
| Health-aware A* | 37.2 % | +0.0 [+0.0, +0.0] | 82.6 % | 1.000 [1.000, 1.000] |
| Shiro 2022 | 25.4 % | -11.8 [-14.9, -8.7] | 10.3 % | 1.218 [1.116, 1.351] |
| A* | 6.7 % | -30.6 [-33.6, -27.6] | 5.9 % | 1.773 [1.563, 1.996] |
| Keszocze 2017 | 6.7 % | -30.6 [-33.6, -27.6] | 5.9 % | 1.773 [1.563, 1.996] |
| Elfar 2023 (deep RL, rebuilt) | 6.7 % | -30.6 [-33.4, -27.7] | 20.2 % | 1.627 [1.568, 1.689] |

Tiers: b0.10 easy, b0.20 medium, b0.30 medium, b0.40 hard, b0.50 stress, b0.60 stress, b0.70 stress, b0.80 excluded, b0.90 excluded. Stored on-time flags that differ from the v1.0 rule: 121.

#### Track V-hard-elfar

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 30.9 % | +8.9 [+7.1, +10.7] | - | 0.937 [0.925, 0.948] |
| Health-aware A* | 21.9 % | +0.0 [+0.0, +0.0] | - | 1.000 [1.000, 1.000] |
| Shiro 2022 | 19.5 % | -2.5 [-4.4, -0.5] | - | 1.103 [1.081, 1.125] |
| Keszocze 2017 | 8.7 % | -13.2 [-15.2, -11.3] | - | 1.337 [1.303, 1.371] |
| A* | 7.1 % | -14.8 [-16.7, -13.0] | - | 1.372 [1.341, 1.405] |
| Elfar 2023 (deep RL, rebuilt) | 4.2 % | -17.7 [-19.7, -15.7] | - | 1.429 [1.383, 1.477] |

Tiers: b0.02 medium, b0.04 hard, b0.06 hard, b0.08 hard, b0.10 hard, b0.12 excluded, b0.15 excluded, b0.20 excluded. Stored on-time flags that differ from the v1.0 rule: 73.

#### Track M (2 and 3 droplets), medabench executor

Deadline 2x; headline = on-time over the medium + hard tiers; reference: Joint planning (ours). Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Joint planning (ours) | 45.1 % | +0.0 [+0.0, +0.0] | 99.2 % | 1.000 [1.000, 1.000] |
| Sequential reshaping (ours) | 33.7 % | -11.4 [-13.6, -9.3] | 95.1 % | 1.102 [1.092, 1.113] |
| Health-aware A* (sequential) | 27.9 % | -17.2 [-19.9, -14.5] | 85.8 % | 1.180 [1.166, 1.193] |
| Shiro 2022 (sequential) | 23.3 % | -21.8 [-24.5, -18.9] | 38.1 % | 1.291 [1.264, 1.316] |
| Liang 2021 (multi-agent RL, rebuilt) | 4.0 % | -41.1 [-43.6, -38.6] | 31.1 % | 1.765 [1.726, 1.807] |

Tiers: k2_b0.10 easy, k2_b0.20 easy, k2_b0.30 easy, k2_b0.40 medium, k2_b0.50 medium, k2_b0.60 hard, k2_b0.70 stress, k2_b0.80 stress, k3_b0.10 easy, k3_b0.20 easy, k3_b0.30 easy, k3_b0.40 medium, k3_b0.50 hard, k3_b0.60 hard, k3_b0.70 stress, k3_b0.80 stress. A merge of two droplets fails the task.

#### Track A-pcr (the assay run again and again on one wearing chip; 5 chips)

Reference: Health-aware A*. on-time = share of runs finished within 1.5x the ideal time; first failure = runs before the first late run; brackets: 95 % paired bootstrap over chips.

| Router | runs on time | vs ref (pts) | runs before first failure | vs ref (runs) |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 9.2 % | +1.1 [+0.5, +1.6] | 13.8 | +2.0 [+0.8, +3.2] |
| Health-aware A* | 8.1 % | +0.0 [+0.0, +0.0] | 11.8 | +0.0 [+0.0, +0.0] |
| Shiro 2022 | 6.1 % | -2.0 [-2.7, -1.5] | 9.2 | -2.6 [-3.4, -1.6] |
| A* | 5.2 % | -2.9 [-3.3, -2.4] | 7.8 | -4.0 [-4.8, -3.0] |
| Keszocze 2017 | 5.2 % | -2.9 [-3.3, -2.4] | 7.8 | -4.0 [-4.8, -3.0] |
| Elfar 2023 (deep RL, rebuilt) | 3.1 % | -5.1 [-5.3, -4.8] | 4.2 | -7.6 [-8.0, -7.2] |

#### Track A-invitro (the assay run again and again on one wearing chip; 5 chips)

Reference: Health-aware A*. on-time = share of runs finished within 1.5x the ideal time; first failure = runs before the first late run; brackets: 95 % paired bootstrap over chips.

| Router | runs on time | vs ref (pts) | runs before first failure | vs ref (runs) |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 5.0 % | +0.3 [+0.0, +1.0] | 3.0 | +0.2 [+0.0, +0.6] |
| Health-aware A* | 4.7 % | +0.0 [+0.0, +0.0] | 2.8 | +0.0 [+0.0, +0.0] |
| Shiro 2022 | 4.3 % | -0.3 [-1.0, +0.0] | 2.6 | -0.2 [-0.6, +0.0] |
| A* | 3.3 % | -1.3 [-1.7, -0.7] | 2.0 | -0.8 [-1.0, -0.4] |
| Keszocze 2017 | 3.3 % | -1.3 [-1.7, -0.7] | 2.0 | -0.8 [-1.0, -0.4] |
| Elfar 2023 (deep RL, rebuilt) | 1.7 % | -3.0 [-3.3, -2.3] | 1.0 | -1.8 [-2.0, -1.4] |

#### Track A-protein (the assay run again and again on one wearing chip; 5 chips)

Reference: Health-aware A*. on-time = share of runs finished within 1.5x the ideal time; first failure = runs before the first late run; brackets: 95 % paired bootstrap over chips.

| Router | runs on time | vs ref (pts) | runs before first failure | vs ref (runs) |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 3.3 % | +0.0 [+0.0, +0.0] | 2.0 | +0.0 [+0.0, +0.0] |
| Health-aware A* | 3.3 % | +0.0 [+0.0, +0.0] | 2.0 | +0.0 [+0.0, +0.0] |
| A* | 1.7 % | -1.7 [-1.7, -1.7] | 1.0 | -1.0 [-1.0, -1.0] |
| Keszocze 2017 | 1.7 % | -1.7 [-1.7, -1.7] | 1.0 | -1.0 [-1.0, -1.0] |
| Shiro 2022 | 1.7 % | -1.7 [-1.7, -1.7] | 1.0 | -1.0 [-1.0, -1.0] |
| Elfar 2023 (deep RL, rebuilt) | 0.3 % | -3.0 [-3.3, -2.3] | 0.2 | -1.8 [-2.0, -1.4] |

#### Track L-simple (1,000 back-to-back jobs between 6 sites on one wearing chip; 10 chips)

Reference: Health-aware A*. on-time = share of jobs finished within 1.5x the least time; first failure = jobs before the first late job; brackets: 95 % paired bootstrap over chips.

| Router | jobs on time | vs ref (pts) | jobs before first failure | vs ref (jobs) |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 48.7 % | +9.8 [+8.9, +10.8] | 104.9 | +31.9 [+16.1, +46.3] |
| Health-aware A* | 38.9 % | +0.0 [+0.0, +0.0] | 73.0 | +0.0 [+0.0, +0.0] |
| Shiro 2022 | 36.4 % | -2.4 [-3.6, -1.1] | 80.6 | +7.6 [-9.7, +25.0] |
| A* | 20.6 % | -18.3 [-20.9, -15.9] | 43.1 | -29.9 [-43.2, -14.0] |
| Keszocze 2017 | 20.6 % | -18.3 [-20.9, -15.9] | 43.1 | -29.9 [-43.2, -14.0] |
| Elfar 2023 (deep RL, rebuilt) | 8.2 % | -30.6 [-34.1, -27.3] | 1.5 | -71.5 [-82.3, -60.6] |

#### Track L-elfar (1,000 back-to-back jobs between 6 sites on one wearing chip; 10 chips)

Reference: Health-aware A*. on-time = share of jobs finished within 1.5x the least time; first failure = jobs before the first late job; brackets: 95 % paired bootstrap over chips.

| Router | jobs on time | vs ref (pts) | jobs before first failure | vs ref (jobs) |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 27.1 % | +3.7 [+2.9, +4.5] | 100.3 | +17.9 [+4.6, +30.6] |
| Health-aware A* | 23.4 % | +0.0 [+0.0, +0.0] | 82.4 | +0.0 [+0.0, +0.0] |
| Shiro 2022 | 21.7 % | -1.8 [-2.4, -1.1] | 86.1 | +3.7 [-3.4, +10.4] |
| A* | 10.8 % | -12.7 [-14.0, -11.4] | 31.1 | -51.3 [-60.8, -43.6] |
| Keszocze 2017 | 10.8 % | -12.7 [-14.0, -11.4] | 31.1 | -51.3 [-60.8, -43.6] |
| Elfar 2023 (deep RL, rebuilt) | 9.0 % | -14.5 [-15.4, -13.5] | 1.5 | -80.9 [-88.0, -72.9] |

#### Track M-2to1 (2 and 3 droplets, 2:1 shapes), medabench executor

Deadline 2x; headline = on-time over the medium + hard tiers; reference: Joint planning (ours). Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Joint planning (ours) | 48.9 % | +0.0 [+0.0, +0.0] | 97.6 % | 1.000 [1.000, 1.000] |
| Sequential reshaping (ours) | 38.4 % | -10.5 [-12.6, -8.4] | 95.5 % | 1.098 [1.087, 1.108] |
| Health-aware A* (sequential) | 32.8 % | -16.1 [-18.8, -13.4] | 86.2 % | 1.154 [1.141, 1.167] |
| Shiro 2022 (sequential) | 24.5 % | -24.4 [-27.2, -21.7] | 38.9 % | 1.299 [1.272, 1.326] |
| Liang 2021 (multi-agent RL, rebuilt) | 4.9 % | -44.0 [-46.5, -41.4] | 31.9 % | 1.719 [1.688, 1.751] |

Tiers: k2_b0.10 easy, k2_b0.20 easy, k2_b0.30 easy, k2_b0.40 medium, k2_b0.50 medium, k2_b0.60 hard, k2_b0.70 stress, k2_b0.80 stress, k3_b0.10 easy, k3_b0.20 easy, k3_b0.30 easy, k3_b0.40 medium, k3_b0.50 medium, k3_b0.60 hard, k3_b0.70 stress, k3_b0.80 stress. A merge of two droplets fails the task.

## Optimum and deadline-aware routers (Experiments 56-61)

Single droplet, headline on time (frozen Exp 34 tiers, one die; exact values without dice in brackets):

| track | deadline-aware DP (optimal on the sensed model) | ours (hv-reshaping) | health-aware A* |
|---|---|---|---|
| V-soft | 48.7 % (47.8 %) | 47.1 % (46.7 %) | 37.6 % (38.4 %) |
| V-hard | 52.7 % (52.4 %) | 52.1 % (51.9 %) | 38.2 % (37.1 %) |
| V-soft-elfar | 47.6 % | 46.4 % | 37.2 % |
| V-hard-elfar | 33.3 % | 30.9 % | 21.9 % |

On V-soft and V-hard the sensor is exact, so the DP row is the highest on-time rate any router can reach.
Lifetime: the DP is a per-job optimum only (L-simple 49.3 % against ours 48.7 %; L-elfar 27.5 % against 27.1 %).

Multi-droplet, headline on time (deadline 2 x): joint planning with the plan chosen for the deadline
(`joint-on-time`) 46.7 % against joint planning 45.1 % on M (+1.6 [+0.4, +2.7]) and 50.9 % against 48.9 % on
M-2to1 (+2.0 [+0.7, +3.3]). Upper bound on M (independent droplets, each optimal): 54.9 %.

## Candidate v1.1 tracks (Experiments 115-120; proposals 9 and 11 in docs/research/v1_1_proposals.md)

Walled tracks with only routable tasks (a task whose goal cannot be reached, by every droplet, is redrawn), one die,
v1.0 scoring. Headline on time against health-aware A*:

| track | deadline-aware DP | ours | Shiro 2022 | health-aware A* |
|---|---|---|---|---|
| V-hard-r (8 levels, 2-20 % walls) | 73.8 % | 73.3 % (+25.2 [+23.4, +27.0]) | 67.8 % | 48.1 % |
| V-hard-elfar-r (frontier, 3-bit) | 41.4 % | 38.5 % (+12.9 [+11.3, +14.6]) | 27.0 % | 25.6 % |

Several droplets, M-hard-r2 (10 and 12 % walls; headline = the 3-droplet settings), against joint planning:

| router | headline on time | vs joint planning |
|---|---|---|
| joint-on-time-fast (CBS limit 5) | 73.5 % | +2.5 [-0.5, +5.5]; +4.2 [+1.8, +6.8] with 3 dice |
| joint planning (ours) | 71.0 % | +0.0 |
| joint planning, fixed shape | 37.5 % | -33.5 [-40.5, -26.5] |
| sequential reshaping (ours) | 34.5 % | -36.5 [-43.5, -29.5] |
| Shiro 2022 (sequential) | 32.5 % | -38.5 [-45.5, -31.5] |
| health-aware A* (sequential) | 10.5 % | -60.5 [-67.5, -53.5] |

A fresh task draw (M-hard-r2-alt1) gives the same ordering within a few points (Exp 118).

## Candidate large-chip and sensor-fault tracks (Experiments 127-172; proposals 15-17)

All frozen (`medabench/tasks/`), one die, v1.0 scoring with each track's own tiers.

Large chips, headline on time (lead of ours over the next best router; share of the exact optimum):

| track | ours | next best | lead | ours / optimum |
|---|---|---|---|---|
| V-soft-s60 / -s90 | 27.2 / 45.7 % | health-aware A* 17.8 / 29.0 % | +9.3 / +16.7 | 96 / 98 % |
| V-hard-s60 / -s90 | 59.3 / 70.2 % | Shiro 2022 51.1 / 56.3 % | +8.2 / +13.8 | 99 / 99 % |
| V-soft-elfar-s60 | 49.7 % | health-aware A* 30.3 % | +19.3 | |
| V-hard-elfar-s60 | 24.3 % | health-aware A* 12.6 % | +11.8 | |

Chip life (per-job success over 10 chips x 1,000 jobs, ours against health-aware A*): L-simple-s60 59.3 against
42.8 %, L-elfar-s60 37.9 against 31.8 %; bioassays on 48 x 48 with 20 chips (runs before the first late run):
PCR 19.6 against 16.6, in-vitro 5.3 against 4.8, protein 3.0 against 2.0. Several droplets on a 60 x 60 walled chip
(M-hard-r-s60): joint planning 98.5 % against Shiro 2022 81.0 % and sequential reshaping 80.0 % (mean over
the four settings).

Faulty sensors (chip life, L-elfar chips; per-job success):

| track | ours | ours + self-calibration (`hv-calibrated-chip`) | health-aware A* |
|---|---|---|---|
| L-elfar (correct sensor) | 27.1 % | 27.5 % | 23.4 % |
| L-elfar-bm25 (reads 0.25 low) | 19.6 % | 27.7 % | 19.2 % |
| L-elfar-bm40 (0.4 low) | 17.5 % | 27.9 % | 13.8 % |
| L-elfar-bm25-sd15 (per electrode) | 20.8 % | 26.8 % | 18.4 % |
| L-elfar-drift (drifts to 0.4 low) | 25.4 % | 27.6 % | 22.4 % |
| L-elfar-x05 (gain 0.5) | 19.0 % | 26.8 % | 11.1 % |

The fabricated chip's shape, 30 x 60 (Exps 182-183; proposal 18), headline on time (chip life: per-job success):

| track | ours | next best | lead |
|---|---|---|---|
| V-soft-30x60 | 43.3 % | health-aware A* 30.7 % | +12.7 |
| V-hard-30x60 | 57.5 % | Shiro 2022 49.1 % | +8.4 |
| V-soft-elfar-30x60 | 48.0 % | health-aware A* 26.7 % | +21.3 |
| V-hard-elfar-30x60 | 26.1 % | health-aware A* 14.8 % | +11.3 |
| L-simple-30x60 | 50.8 % | health-aware A* 35.9 % | +14.9 |
| L-elfar-30x60 | 31.5 % | health-aware A* 22.9 % | +8.6 |
| V-soft-30x60-alt1 (fresh task set, Exp 203) | 46.6 % | health-aware A* 32.2 % | +14.3 |
| V-hard-30x60-alt1 | 55.3 % | Shiro 2022 47.3 % | +8.1 |
| V-soft-elfar-30x60-alt1 | 47.1 % | health-aware A* 31.9 % | +15.2 |
| V-hard-elfar-30x60-alt1 | 29.8 % | health-aware A* 15.0 % | +14.8 |
| M-hard-r-30x60 (joint planning, 2 x deadline, Exp 184) | 97.0 % | sequential reshaping 76.5 % | +20.5 |
| M-hard-r-30x60-alt1 (fresh task set, Exp 204) | 98.0 % | sequential reshaping 79.5 % | +18.5 |

The most realistic boards (Exp 220): 30 x 60, Elfar et al.'s move model, Shiro et al.'s diagonal rule and 2 x 2 fault
clusters, headline on time:

| track | ours | next best | lead |
|---|---|---|---|
| V-soft-elfar-real | 48.7 % | health-aware A* 13.5 % | +35.2 |
| V-hard-elfar-real | 50.2 % | Shiro 2022 30.1 % | +20.0 |
| L-elfar-real (chip life, Exp 221) | 37.5 % | Shiro 2022 27.4 % | +10.2 |
| M-hard-r-real (joint planning, 2 x deadline, Exp 222) | 98.3 % | sequential reshaping 89.8 % | +8.5 |
| V-soft-elfar-real-alt1 (fresh task set, Exp 230) | 48.7 % | health-aware A* 16.2 % | +32.5 |
| V-hard-elfar-real-alt1 (fresh task set, Exp 230) | 51.0 % | Shiro 2022 30.6 % | +20.5 |
| L-elfar-real-alt1 (ten fresh chips, Exp 241) | 37.2 % | Shiro 2022 27.7 % | +9.5 |
| M-hard-r-real-alt1 (fresh task set, Exp 242) | 98.5 % | sequential reshaping 87.5 % | +11.0 |

On these boards ours is at 97 % (soft) and 98 % (walls) of the exact on-time optimum (Exp 234).

Shiro et al.'s diagonal rule, a diagonal move takes h + w steps (Exp 190; proposal 20), headline on time:

| track | ours | next best | lead |
|---|---|---|---|
| V-soft-ds | 47.9 % | Shiro 2022 29.4 % | +18.4 |
| V-hard-ds | 47.3 % | Shiro 2022 41.6 % | +5.7 |
| V-soft-elfar-ds | 49.0 % | Shiro 2022 22.7 % | +26.3 |
| V-hard-elfar-ds | 41.7 % | Shiro 2022 27.7 % | +14.0 |

The closest prior model, Elfar et al. (DATE 2021, TCAD 2022), plans health and morphing for the fewest cycles.
Its objective, run as a stand-in (the ablation corner `abl-health-reshape`; not the authors' code), against ours,
headline on time (Exp 245, full table in `results/ablation/SUMMARY_formal_synthesis.md`):

| track | stand-in | ours | lead |
|---|---|---|---|
| V-soft-elfar | 36.6 % | 46.4 % | +9.9 |
| V-hard-elfar | 25.9 % | 30.9 % | +5.0 |
| V-soft-elfar-real | 13.3 % | 48.7 % | +35.3 |
| V-hard-elfar-real | 13.1 % | 50.2 % | +37.0 |
| L-elfar-real (chip life) | 16.6 % | 37.5 % | +20.9 |
| V-soft-real (mean-health model) | 10.7 % | 51.0 % | +40.3 |
| V-hard-real (mean-health model) | 13.0 % | 63.3 % | +50.3 |
| L-simple-real (chip life, mean-health model) | 7.5 % | 46.5 % | +39.0 |

## Many droplets on the realistic board (Experiments 271-286)

On time at the 2 x deadline, mean over settings. Planning in time is joint-prioritised-st (Exp 280); for 2 and 3
droplets and the frozen 4-6 droplet sets the joint planner with a 5-node CBS limit is shown, which scores the same
(Exps 280, 281).

| task set | droplets | planning in time (ours) | sequential reshaping (ours) | Shiro 2022 | health-aware A* |
|---|---|---|---|---|---|
| frozen, Elfar model | 2 | 98.5 % | 93.5 % | 77.5 % | 49.0 % |
| frozen, Elfar model | 3 | 98.0 % | 86.0 % | 71.0 % | 41.0 % |
| frozen, Elfar model | 4 | 95.0 % | 70.8 % | 48.3 % | 21.7 % |
| frozen, Elfar model | 5 | 96.2 % | 61.3 % | 41.2 % | 13.7 % |
| frozen, Elfar model | 6 | 93.7 % | 42.5 % | 28.8 % | 6.2 % |
| fresh, Elfar model | 4 | 96.2 % | 65.0 % | 58.8 % | 26.2 % |
| fresh, Elfar model | 5 | 95.0 % | 57.5 % | 47.5 % | 16.2 % |
| fresh, Elfar model | 6 | 88.8 % | 46.2 % | 32.5 % | 12.5 % |
| frozen, mean-health model | 4 | 97.5 % | 78.8 % | 62.5 % | 32.5 % |
| frozen, mean-health model | 5 | 97.5 % | 65.0 % | 60.0 % | 13.8 % |
| frozen, mean-health model | 6 | 96.2 % | 57.5 % | 52.5 % | 11.2 % |

## Not on the board yet

- The learned plan critic (Exp 20) on track ML, and the learned routers on the sequence tracks S and D.
