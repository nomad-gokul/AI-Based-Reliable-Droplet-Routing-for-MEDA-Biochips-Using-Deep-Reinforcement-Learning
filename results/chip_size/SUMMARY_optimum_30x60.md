# Experiment 186: distance to the optimal on-time rate on a 30 x 60 chip (exact, no dice)

## V-soft-30x60 (headline settings: 30%, 40%, 50%)

| router | expected headline on time | gap to the optimum (pts) | share of the optimum |
|---|---|---|---|
| optimum (deadline-aware DP) | 47.1 % | 0.0 | 100 % |
| Health- and velocity-aware reshaping (ours) | 46.1 % | 1.0 | 98 % |
| Health-aware A* | 33.0 % | 14.1 | 70 % |
| Shiro 2022 | 29.0 % | 18.1 | 62 % |
| A* | 14.2 % | 32.9 | 30 % |
| Keszocze 2017 | 14.2 % | 32.9 | 30 % |

## V-hard-30x60 (headline settings: 2%, 4%, 6%, 8%, 10%)

| router | expected headline on time | gap to the optimum (pts) | share of the optimum |
|---|---|---|---|
| optimum (deadline-aware DP) | 57.6 % | 0.0 | 100 % |
| Health- and velocity-aware reshaping (ours) | 57.2 % | 0.5 | 99 % |
| Shiro 2022 | 49.5 % | 8.2 | 86 % |
| Health-aware A* | 37.9 % | 19.7 | 66 % |
| Keszocze 2017 | 33.0 % | 24.6 | 57 % |
| A* | 26.6 % | 31.0 | 46 % |

