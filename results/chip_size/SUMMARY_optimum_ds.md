# Experiment 194: distance to the optimal on-time rate under Shiro et al.'s diagonal rule (exact, no dice)

## V-soft-ds (headline settings: 30%, 40%, 50%)

| router | expected headline on time | gap to the optimum (pts) | share of the optimum |
|---|---|---|---|
| optimum (deadline-aware DP) | 49.9 % | 0.0 | 100 % |
| Health- and velocity-aware reshaping (ours) | 48.3 % | 1.7 | 97 % |
| Shiro 2022 | 31.3 % | 18.6 | 63 % |
| Health-aware A* | 11.2 % | 38.8 | 22 % |
| A* | 5.1 % | 44.8 | 10 % |
| Keszocze 2017 | 5.1 % | 44.8 | 10 % |

## V-hard-ds (headline settings: 2%, 4%, 6%, 8%, 10%, 12%, 15%)

| router | expected headline on time | gap to the optimum (pts) | share of the optimum |
|---|---|---|---|
| optimum (deadline-aware DP) | 47.7 % | 0.0 | 100 % |
| Health- and velocity-aware reshaping (ours) | 46.7 % | 1.1 | 98 % |
| Shiro 2022 | 41.3 % | 6.5 | 86 % |
| Keszocze 2017 | 14.4 % | 33.3 | 30 % |
| Health-aware A* | 13.9 % | 33.8 | 29 % |
| A* | 10.6 % | 37.2 | 22 % |

