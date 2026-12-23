# MEDA routing benchmark v1.0: leaderboard (draft)

Every number is read from the scored files of Experiments 27-31 (`results/runner_*`); nothing is estimated. v1.0 rules: on time = delivered and t <= ceil(s T); eventual = within 10 T; sequence tracks use Elfar's 2:1 shape library and T_r2. Differences are against the track's reference router, with 95 % paired bootstrap CIs over tasks (per-task tracks) or chips (sequence tracks). Rebuild: `python experiments/build_leaderboard_v1.py`.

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
| Health-aware planner | 67.9 % | +0.0 [+0.0, +0.0] | 1186 | +0.0 [+0.0, +0.0] | 0.0 | 571 |
| Planner (health-blind) | 66.8 % | -1.1 [-1.6, -0.6] | 1085 | -100.3 [-333.9, +106.0] | 0.0 | 555 |
| Static router (Liang baseline) | 32.0 % | -35.8 [-36.4, -35.2] | 326 | -859.3 [-1066.6, -627.3] | 0.0 | 557 |

## Not on the board yet

- A (bioassays; task set not frozen, needs the UCR assay files).
- Learned routers (PPO, Liang's MARL, the plan critic) are not wrapped yet (backlog R1).
