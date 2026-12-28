### Track V-hard-elfar-r

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Deadline-aware DP (ours) | 41.4 % | +15.8 [+14.1, +17.5] | - | 0.962 [0.955, 0.970] |
| Health- and velocity-aware reshaping (ours) | 38.5 % | +12.9 [+11.3, +14.6] | - | 0.950 [0.943, 0.957] |
| Shiro 2022 | 27.0 % | +1.4 [-0.3, +3.1] | - | 1.108 [1.093, 1.123] |
| Health-aware A* | 25.6 % | +0.0 [+0.0, +0.0] | - | 1.000 [1.000, 1.000] |
| Keszocze 2017 | 16.7 % | -8.9 [-10.6, -7.2] | - | 1.283 [1.263, 1.305] |
| A* | 12.0 % | -13.6 [-15.1, -12.2] | - | 1.307 [1.287, 1.327] |
| Elfar 2023 (deep RL, rebuilt) | 6.7 % | -18.9 [-20.5, -17.3] | - | 1.370 [1.343, 1.398] |

Tiers: b0.02 medium, b0.04 medium, b0.06 medium, b0.08 hard, b0.10 medium, b0.12 hard, b0.15 medium, b0.20 medium. Stored on-time flags that differ from the v1.0 rule: 110.
