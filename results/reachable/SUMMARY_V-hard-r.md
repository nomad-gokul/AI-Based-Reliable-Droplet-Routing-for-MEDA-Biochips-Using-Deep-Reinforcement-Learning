### Track V-hard-r

Deadline 1.5x; headline = on-time over the medium + hard tiers; reference: Health-aware A*. Brackets: 95 % paired bootstrap CI.

| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |
|---|---|---|---|---|
| Deadline-aware DP (ours) | 73.8 % | +25.6 [+23.8, +27.5] | - | 0.964 [0.959, 0.969] |
| Health- and velocity-aware reshaping (ours) | 73.3 % | +25.2 [+23.4, +27.0] | - | 0.954 [0.949, 0.958] |
| Shiro 2022 | 67.8 % | +19.7 [+17.8, +21.7] | - | 0.978 [0.972, 0.983] |
| Keszocze 2017 | 56.0 % | +7.9 [+6.0, +9.8] | - | 1.027 [1.021, 1.033] |
| Health-aware A* | 48.1 % | +0.0 [+0.0, +0.0] | - | 1.000 [1.000, 1.000] |
| A* | 40.6 % | -7.5 [-8.8, -6.3] | - | 1.042 [1.038, 1.047] |
| Elfar 2023 (deep RL, rebuilt) | 12.2 % | -36.0 [-37.9, -34.0] | - | 1.381 [1.354, 1.409] |

Tiers: b0.02 medium, b0.04 medium, b0.06 medium, b0.08 medium, b0.10 medium, b0.12 medium, b0.15 medium, b0.20 medium. Stored on-time flags that differ from the v1.0 rule: 182.
