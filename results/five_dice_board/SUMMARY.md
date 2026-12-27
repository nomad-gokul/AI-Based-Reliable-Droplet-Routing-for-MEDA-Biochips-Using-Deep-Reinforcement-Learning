# Experiment 64: single-droplet board with 5 dice per task

## V-soft

| router | 5 dice | vs health-aware A* (pts, 95 % CI) | board (die 0) |
|---|---|---|---|
| optimum (deadline-aware DP) | 49.1 % | +9.6 [+8.4, +10.9] | 48.7 % |
| Health- and velocity-aware reshaping (ours) | 47.8 % | +8.4 [+7.1, +9.6] | 47.1 % |
| Health-aware A* | 39.4 % | +0.0 [+0.0, +0.0] | 37.6 % |
| Shiro 2022 | 33.8 % | -5.6 [-7.1, -4.2] | 32.9 % |
| A* | 21.4 % | -18.0 [-19.6, -16.5] | 21.2 % |
| Keszocze 2017 | 21.4 % | -18.0 [-19.6, -16.5] | 21.2 % |
| Elfar 2023 (deep RL, rebuilt) | 5.3 % | -34.2 [-35.9, -32.4] | 5.6 % |

## V-hard

| router | 5 dice | vs health-aware A* (pts, 95 % CI) | board (die 0) |
|---|---|---|---|
| optimum (deadline-aware DP) | 52.5 % | +15.1 [+13.8, +16.4] | 52.7 % |
| Health- and velocity-aware reshaping (ours) | 51.9 % | +14.5 [+13.2, +15.7] | 52.1 % |
| Shiro 2022 | 47.0 % | +9.6 [+8.3, +10.9] | 48.1 % |
| Health-aware A* | 37.4 % | +0.0 [+0.0, +0.0] | 38.2 % |
| Keszocze 2017 | 36.7 % | -0.6 [-1.9, +0.7] | 37.9 % |
| A* | 29.7 % | -7.7 [-8.5, -6.8] | 31.1 % |
| Elfar 2023 (deep RL, rebuilt) | 7.1 % | -30.3 [-31.7, -28.9] | 7.6 % |

