# Experiment 137: distance to the optimal on-time rate on large chips (exact, no dice)

## V-soft-s60 (headline settings: 40%, 50%)

| router | expected headline on time | gap to the optimum (pts) | share of the optimum |
|---|---|---|---|
| optimum (deadline-aware DP) | 27.4 % | 0.0 | 100 % |
| Health- and velocity-aware reshaping (ours) | 26.4 % | 1.0 | 96 % |
| Health-aware A* | 15.6 % | 11.8 | 57 % |
| Shiro 2022 | 10.8 % | 16.6 | 39 % |
| A* | 4.8 % | 22.6 | 18 % |
| Keszocze 2017 | 4.8 % | 22.6 | 18 % |

## V-hard-s60 (headline settings: 2%, 4%, 6%, 8%, 10%)

| router | expected headline on time | gap to the optimum (pts) | share of the optimum |
|---|---|---|---|
| optimum (deadline-aware DP) | 59.3 % | 0.0 | 100 % |
| Health- and velocity-aware reshaping (ours) | 58.9 % | 0.4 | 99 % |
| Shiro 2022 | 49.7 % | 9.6 | 84 % |
| Health-aware A* | 35.0 % | 24.3 | 59 % |
| Keszocze 2017 | 31.6 % | 27.7 | 53 % |
| A* | 23.2 % | 36.2 | 39 % |

## V-soft-s90 (headline settings: 40%)

| router | expected headline on time | gap to the optimum (pts) | share of the optimum |
|---|---|---|---|
| optimum (deadline-aware DP) | 45.9 % | 0.0 | 100 % |
| Health- and velocity-aware reshaping (ours) | 44.9 % | 1.0 | 98 % |
| Health-aware A* | 24.4 % | 21.5 | 53 % |
| Shiro 2022 | 13.9 % | 32.0 | 30 % |
| A* | 5.8 % | 40.1 | 13 % |
| Keszocze 2017 | 5.8 % | 40.1 | 13 % |

## V-hard-s90 (headline settings: 2%, 4%, 6%, 8%)

| router | expected headline on time | gap to the optimum (pts) | share of the optimum |
|---|---|---|---|
| optimum (deadline-aware DP) | 70.6 % | 0.0 | 100 % |
| Health- and velocity-aware reshaping (ours) | 70.1 % | 0.5 | 99 % |
| Shiro 2022 | 55.6 % | 15.0 | 79 % |
| Health-aware A* | 36.7 % | 33.9 | 52 % |
| Keszocze 2017 | 29.3 % | 41.3 | 42 % |
| A* | 20.6 % | 50.0 | 29 % |

