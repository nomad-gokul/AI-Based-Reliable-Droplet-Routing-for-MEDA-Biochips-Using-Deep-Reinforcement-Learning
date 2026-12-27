# Experiment 34: published routers on the v1.0 rules

### Track V-soft

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 47.1 % | +9.6 [+7.2, +12.0] | 87.5 % | 0.944 [0.937, 0.951] |
| Health-aware A* | 37.6 % | +0.0 [+0.0, +0.0] | 81.7 % | 1.000 [1.000, 1.000] |
| Shiro 2022 | 32.9 % | -4.7 [-7.4, -1.9] | 58.2 % | 1.114 [1.093, 1.138] |
| A* | 21.2 % | -16.3 [-19.0, -13.8] | 56.3 % | 1.221 [1.198, 1.247] |
| Keszocze 2017 | 21.2 % | -16.3 [-19.0, -13.8] | 56.3 % | 1.221 [1.198, 1.247] |
| Elfar 2023 (deep RL, rebuilt) | 5.8 % | -31.8 [-34.8, -28.8] | 48.8 % | 1.502 [1.469, 1.535] |
| Elfar 2023 + time-aware reward (ours, Exp 38) | 3.9 % | -33.7 [-36.7, -30.7] | 35.2 % | 1.655 [1.599, 1.718] |

Tiers: b0.10 easy, b0.20 easy, b0.30 medium, b0.40 medium, b0.50 hard, b0.60 stress, b0.70 stress, b0.80 stress, b0.90 stress. Stored on-time flags that differ from the v1.0 rule: 319.

### Track V-hard

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 52.1 % | +13.9 [+12.2, +15.6] | - | 0.944 [0.936, 0.952] |
| Shiro 2022 | 48.1 % | +9.9 [+8.1, +11.7] | - | 0.970 [0.961, 0.979] |
| Health-aware A* | 38.2 % | +0.0 [+0.0, +0.0] | - | 1.000 [1.000, 1.000] |
| Keszocze 2017 | 37.9 % | -0.3 [-2.1, +1.5] | - | 1.024 [1.014, 1.034] |
| A* | 31.1 % | -7.1 [-8.5, -5.7] | - | 1.045 [1.038, 1.052] |
| Elfar 2023 (deep RL, rebuilt) | 6.7 % | -31.5 [-33.5, -29.5] | - | 1.384 [1.345, 1.428] |
| Elfar 2023 + time-aware reward (ours, Exp 38) | 5.3 % | -32.8 [-34.9, -30.8] | - | 1.503 [1.455, 1.556] |

Tiers: b0.02 medium, b0.04 medium, b0.06 medium, b0.08 medium, b0.10 hard, b0.12 hard, b0.15 excluded, b0.20 excluded. Stored on-time flags that differ from the v1.0 rule: 206.

### Track V-soft-elfar

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 46.4 % | +9.2 [+6.9, +11.7] | 87.2 % | 0.928 [0.921, 0.934] |
| Health-aware A* | 37.2 % | +0.0 [+0.0, +0.0] | 82.6 % | 1.000 [1.000, 1.000] |
| Shiro 2022 | 25.4 % | -11.8 [-14.9, -8.7] | 10.3 % | 1.218 [1.116, 1.351] |
| A* | 6.7 % | -30.6 [-33.6, -27.6] | 5.9 % | 1.773 [1.563, 1.996] |
| Keszocze 2017 | 6.7 % | -30.6 [-33.6, -27.6] | 5.9 % | 1.773 [1.563, 1.996] |
| Elfar 2023 (deep RL, rebuilt) | 6.7 % | -30.6 [-33.4, -27.7] | 20.2 % | 1.627 [1.568, 1.689] |
| Elfar 2023 + time-aware reward (ours, Exp 38) | 4.7 % | -32.6 [-35.3, -29.8] | 18.9 % | 1.716 [1.634, 1.822] |

Tiers: b0.10 easy, b0.20 medium, b0.30 medium, b0.40 hard, b0.50 stress, b0.60 stress, b0.70 stress, b0.80 excluded, b0.90 excluded. Stored on-time flags that differ from the v1.0 rule: 224.

### Track V-hard-elfar

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 30.9 % | +8.9 [+7.1, +10.7] | - | 0.937 [0.925, 0.948] |
| Health-aware A* | 21.9 % | +0.0 [+0.0, +0.0] | - | 1.000 [1.000, 1.000] |
| Shiro 2022 | 19.5 % | -2.5 [-4.4, -0.5] | - | 1.103 [1.081, 1.125] |
| Keszocze 2017 | 8.7 % | -13.2 [-15.2, -11.3] | - | 1.337 [1.303, 1.371] |
| A* | 7.1 % | -14.8 [-16.7, -13.0] | - | 1.372 [1.341, 1.405] |
| Elfar 2023 (deep RL, rebuilt) | 4.2 % | -17.7 [-19.7, -15.7] | - | 1.429 [1.383, 1.477] |
| Elfar 2023 + time-aware reward (ours, Exp 38) | 3.5 % | -18.5 [-20.5, -16.5] | - | 1.528 [1.476, 1.584] |

Tiers: b0.02 medium, b0.04 hard, b0.06 hard, b0.08 hard, b0.10 hard, b0.12 excluded, b0.15 excluded, b0.20 excluded. Stored on-time flags that differ from the v1.0 rule: 138.

### Track blockage-soft

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 45.1 % | +13.6 [+11.0, +16.2] | 87.2 % | 0.929 [0.921, 0.936] |
| Shiro 2022 | 32.2 % | +0.7 [-2.2, +3.6] | 56.8 % | 1.095 [1.072, 1.123] |
| Health-aware A* | 31.6 % | +0.0 [+0.0, +0.0] | 80.9 % | 1.000 [1.000, 1.000] |
| A* | 18.8 % | -12.8 [-15.1, -10.6] | 56.1 % | 1.220 [1.197, 1.245] |
| Keszocze 2017 | 18.8 % | -12.8 [-15.1, -10.6] | 56.1 % | 1.220 [1.197, 1.245] |
| Elfar 2023 (deep RL, rebuilt) | 3.4 % | -28.1 [-31.0, -25.2] | 48.6 % | 1.500 [1.461, 1.540] |

Tiers: b0.10 easy, b0.20 easy, b0.30 medium, b0.40 medium, b0.50 hard, b0.60 stress, b0.70 stress, b0.80 stress, b0.90 stress. Stored on-time flags that differ from the v1.0 rule: 133.

### Track blockage-hard

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 57.7 % | +26.2 [+24.3, +28.1] | - | 0.935 [0.926, 0.944] |
| Shiro 2022 | 53.6 % | +22.1 [+20.1, +24.1] | - | 0.958 [0.947, 0.968] |
| Keszocze 2017 | 38.4 % | +6.9 [+5.0, +8.7] | - | 1.019 [1.009, 1.030] |
| Health-aware A* | 31.5 % | +0.0 [+0.0, +0.0] | - | 1.000 [1.000, 1.000] |
| A* | 25.8 % | -5.7 [-6.9, -4.6] | - | 1.041 [1.034, 1.048] |
| Elfar 2023 (deep RL, rebuilt) | 5.5 % | -26.0 [-27.7, -24.3] | - | 1.452 [1.396, 1.516] |

Tiers: b0.02 medium, b0.04 medium, b0.06 medium, b0.08 medium, b0.10 medium, b0.12 hard, b0.15 hard, b0.20 excluded. Stored on-time flags that differ from the v1.0 rule: 100.

### Track blockage-soft-elfar

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 47.7 % | +17.1 [+14.4, +19.8] | 96.7 % | 0.853 [0.845, 0.861] |
| Health-aware A* | 30.6 % | +0.0 [+0.0, +0.0] | 82.3 % | 1.000 [1.000, 1.000] |
| Shiro 2022 | 26.0 % | -4.6 [-7.8, -1.3] | 15.3 % | 1.095 [1.031, 1.167] |
| A* | 5.6 % | -25.0 [-27.8, -22.2] | 5.9 % | 1.773 [1.563, 1.996] |
| Keszocze 2017 | 5.6 % | -25.0 [-27.8, -22.2] | 5.9 % | 1.773 [1.563, 1.996] |
| Elfar 2023 (deep RL, rebuilt) | 4.1 % | -26.4 [-29.2, -23.8] | 20.6 % | 1.584 [1.532, 1.640] |

Tiers: b0.10 easy, b0.20 medium, b0.30 medium, b0.40 hard, b0.50 stress, b0.60 stress, b0.70 stress, b0.80 excluded, b0.90 excluded. Stored on-time flags that differ from the v1.0 rule: 89.

### Track blockage-hard-elfar

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 29.7 % | +13.7 [+12.1, +15.4] | - | 0.925 [0.910, 0.938] |
| Shiro 2022 | 18.8 % | +2.8 [+1.2, +4.4] | - | 1.083 [1.056, 1.113] |
| Health-aware A* | 16.0 % | +0.0 [+0.0, +0.0] | - | 1.000 [1.000, 1.000] |
| Keszocze 2017 | 9.6 % | -6.4 [-8.0, -4.9] | - | 1.286 [1.247, 1.328] |
| A* | 6.0 % | -10.0 [-11.4, -8.7] | - | 1.324 [1.288, 1.365] |
| Elfar 2023 (deep RL, rebuilt) | 3.2 % | -12.8 [-14.2, -11.3] | - | 1.427 [1.369, 1.492] |

Tiers: b0.02 medium, b0.04 hard, b0.06 hard, b0.08 hard, b0.10 hard, b0.12 hard, b0.15 hard, b0.20 excluded. Stored on-time flags that differ from the v1.0 rule: 47.

### Track M (2 and 3 droplets), medabench executor

Deadline 2x; headline = on-time over the medium + hard tiers; reference: Joint planning (ours). Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Joint planning (ours) | 45.1 % | +0.0 [+0.0, +0.0] | 99.2 % | 1.000 [1.000, 1.000] |
| Sequential reshaping (ours) | 33.7 % | -11.4 [-13.6, -9.3] | 95.1 % | 1.102 [1.092, 1.113] |
| Health-aware A* (sequential) | 27.9 % | -17.2 [-19.9, -14.5] | 85.8 % | 1.180 [1.166, 1.193] |
| Shiro 2022 (sequential) | 23.3 % | -21.8 [-24.5, -18.9] | 38.1 % | 1.291 [1.264, 1.316] |
| Liang 2021 (multi-agent RL, rebuilt) | 4.0 % | -41.1 [-43.6, -38.6] | 31.1 % | 1.765 [1.726, 1.807] |
| Liang 2021 + health map (ours, Exp 39) | 0.2 % | -44.8 [-47.2, -42.4] | 2.8 % | 2.566 [2.490, 2.876] |

Tiers: k2_b0.10 easy, k2_b0.20 easy, k2_b0.30 easy, k2_b0.40 medium, k2_b0.50 medium, k2_b0.60 hard, k2_b0.70 stress, k2_b0.80 stress, k3_b0.10 easy, k3_b0.20 easy, k3_b0.30 easy, k3_b0.40 medium, k3_b0.50 hard, k3_b0.60 hard, k3_b0.70 stress, k3_b0.80 stress. A merge of two droplets fails the task.

### Track M-2to1 (2 and 3 droplets, 2:1 shapes), medabench executor

Deadline 2x; headline = on-time over the medium + hard tiers; reference: Joint planning (ours). Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Joint planning (ours) | 48.9 % | +0.0 [+0.0, +0.0] | 97.6 % | 1.000 [1.000, 1.000] |
| Sequential reshaping (ours) | 38.4 % | -10.5 [-12.6, -8.4] | 95.5 % | 1.098 [1.087, 1.108] |
| Health-aware A* (sequential) | 32.8 % | -16.1 [-18.8, -13.4] | 86.2 % | 1.154 [1.141, 1.167] |
| Shiro 2022 (sequential) | 24.5 % | -24.4 [-27.2, -21.7] | 38.9 % | 1.299 [1.272, 1.326] |
| Liang 2021 (multi-agent RL, rebuilt) | 4.9 % | -44.0 [-46.5, -41.4] | 31.9 % | 1.719 [1.688, 1.751] |
| Liang 2021 + health map (ours, Exp 39) | 0.5 % | -48.4 [-50.8, -46.0] | 3.0 % | 3.024 [2.826, 3.091] |

Tiers: k2_b0.10 easy, k2_b0.20 easy, k2_b0.30 easy, k2_b0.40 medium, k2_b0.50 medium, k2_b0.60 hard, k2_b0.70 stress, k2_b0.80 stress, k3_b0.10 easy, k3_b0.20 easy, k3_b0.30 easy, k3_b0.40 medium, k3_b0.50 medium, k3_b0.60 hard, k3_b0.70 stress, k3_b0.80 stress. A merge of two droplets fails the task.

### Track A-pcr (the assay run again and again on one wearing chip; 5 chips)

Reference: Health-aware A*. on-time = share of runs finished within 1.5x the least time; first failure = runs before the first late run; brackets: 95 % paired bootstrap over chips.

| Router | runs on time | vs ref (pts) | runs before first failure | vs ref (runs) |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 9.2 % | +1.1 [+0.5, +1.6] | 13.8 | +2.0 [+0.8, +3.2] |
| Health-aware A* | 8.1 % | +0.0 [+0.0, +0.0] | 11.8 | +0.0 [+0.0, +0.0] |
| Shiro 2022 | 6.1 % | -2.0 [-2.7, -1.5] | 9.2 | -2.6 [-3.4, -1.6] |
| A* | 5.2 % | -2.9 [-3.3, -2.4] | 7.8 | -4.0 [-4.8, -3.0] |
| Keszocze 2017 | 5.2 % | -2.9 [-3.3, -2.4] | 7.8 | -4.0 [-4.8, -3.0] |
| Elfar 2023 (deep RL, rebuilt) | 3.1 % | -5.1 [-5.3, -4.8] | 4.2 | -7.6 [-8.0, -7.2] |

### Track A-invitro (the assay run again and again on one wearing chip; 5 chips)

Reference: Health-aware A*. on-time = share of runs finished within 1.5x the least time; first failure = runs before the first late run; brackets: 95 % paired bootstrap over chips.

| Router | runs on time | vs ref (pts) | runs before first failure | vs ref (runs) |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 5.0 % | +0.3 [+0.0, +1.0] | 3.0 | +0.2 [+0.0, +0.6] |
| Health-aware A* | 4.7 % | +0.0 [+0.0, +0.0] | 2.8 | +0.0 [+0.0, +0.0] |
| Shiro 2022 | 4.3 % | -0.3 [-1.0, +0.0] | 2.6 | -0.2 [-0.6, +0.0] |
| A* | 3.3 % | -1.3 [-1.7, -0.7] | 2.0 | -0.8 [-1.0, -0.4] |
| Keszocze 2017 | 3.3 % | -1.3 [-1.7, -0.7] | 2.0 | -0.8 [-1.0, -0.4] |
| Elfar 2023 (deep RL, rebuilt) | 1.7 % | -3.0 [-3.3, -2.3] | 1.0 | -1.8 [-2.0, -1.4] |

### Track A-protein (the assay run again and again on one wearing chip; 5 chips)

Reference: Health-aware A*. on-time = share of runs finished within 1.5x the least time; first failure = runs before the first late run; brackets: 95 % paired bootstrap over chips.

| Router | runs on time | vs ref (pts) | runs before first failure | vs ref (runs) |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 3.3 % | +0.0 [+0.0, +0.0] | 2.0 | +0.0 [+0.0, +0.0] |
| Health-aware A* | 3.3 % | +0.0 [+0.0, +0.0] | 2.0 | +0.0 [+0.0, +0.0] |
| A* | 1.7 % | -1.7 [-1.7, -1.7] | 1.0 | -1.0 [-1.0, -1.0] |
| Keszocze 2017 | 1.7 % | -1.7 [-1.7, -1.7] | 1.0 | -1.0 [-1.0, -1.0] |
| Shiro 2022 | 1.7 % | -1.7 [-1.7, -1.7] | 1.0 | -1.0 [-1.0, -1.0] |
| Elfar 2023 (deep RL, rebuilt) | 0.3 % | -3.0 [-3.3, -2.3] | 0.2 | -1.8 [-2.0, -1.4] |

### Track L-simple (1,000 back-to-back jobs between 6 sites on one wearing chip; 10 chips)

Reference: Health-aware A*. on-time = share of jobs finished within 1.5x the least time; first failure = jobs before the first late job; brackets: 95 % paired bootstrap over chips.

| Router | jobs on time | vs ref (pts) | jobs before first failure | vs ref (jobs) |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 48.7 % | +9.8 [+8.9, +10.8] | 104.9 | +31.9 [+16.1, +46.3] |
| Health-aware A* | 38.9 % | +0.0 [+0.0, +0.0] | 73.0 | +0.0 [+0.0, +0.0] |
| Shiro 2022 | 36.4 % | -2.4 [-3.6, -1.1] | 80.6 | +7.6 [-9.7, +25.0] |
| A* | 20.6 % | -18.3 [-20.9, -15.9] | 43.1 | -29.9 [-43.2, -14.0] |
| Keszocze 2017 | 20.6 % | -18.3 [-20.9, -15.9] | 43.1 | -29.9 [-43.2, -14.0] |
| Elfar 2023 (deep RL, rebuilt) | 8.2 % | -30.6 [-34.1, -27.3] | 1.5 | -71.5 [-82.3, -60.6] |

### Track L-elfar (1,000 back-to-back jobs between 6 sites on one wearing chip; 10 chips)

Reference: Health-aware A*. on-time = share of jobs finished within 1.5x the least time; first failure = jobs before the first late job; brackets: 95 % paired bootstrap over chips.

| Router | jobs on time | vs ref (pts) | jobs before first failure | vs ref (jobs) |
|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 27.1 % | +3.7 [+2.9, +4.5] | 100.3 | +17.9 [+4.6, +30.6] |
| Health-aware A* | 23.4 % | +0.0 [+0.0, +0.0] | 82.4 | +0.0 [+0.0, +0.0] |
| Shiro 2022 | 21.7 % | -1.8 [-2.4, -1.1] | 86.1 | +3.7 [-3.4, +10.4] |
| A* | 10.8 % | -12.7 [-14.0, -11.4] | 31.1 | -51.3 [-60.8, -43.6] |
| Keszocze 2017 | 10.8 % | -12.7 [-14.0, -11.4] | 31.1 | -51.3 [-60.8, -43.6] |
| Elfar 2023 (deep RL, rebuilt) | 9.0 % | -14.5 [-15.4, -13.5] | 1.5 | -80.9 [-88.0, -72.9] |

