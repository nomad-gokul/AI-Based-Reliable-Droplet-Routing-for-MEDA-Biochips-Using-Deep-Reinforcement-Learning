# Experiment 56: distance to the optimal on-time rate (exact, no dice)

## V-soft (headline settings: 30%, 40%, 50%)

| router | expected headline on time | gap to the optimum (pts) | share of the optimum |
|---|---|---|---|
| optimum (deadline-aware DP) | 47.8 % | 0.0 | 100 % |
| Health- and velocity-aware reshaping (ours) | 46.7 % | 1.1 | 98 % |
| Health-aware A* | 38.4 % | 9.4 | 80 % |
| Shiro 2022 | 33.9 % | 14.0 | 71 % |
| A* | 21.0 % | 26.9 | 44 % |
| Keszocze 2017 | 21.0 % | 26.9 | 44 % |

Per blocked fraction (expected on time, ours / optimum): 10% 99.3 / 99.5; 20% 94.3 / 95.0; 30% 76.6 / 77.6; 40% 46.3 / 47.6; 50% 17.3 / 18.3; 60% 4.6 / 5.0; 70% 0.7 / 0.8; 80% 0.1 / 0.1; 90% 0.0 / 0.0

## V-hard (headline settings: 2%, 4%, 6%, 8%, 10%, 12%)

| router | expected headline on time | gap to the optimum (pts) | share of the optimum |
|---|---|---|---|
| optimum (deadline-aware DP) | 52.4 % | 0.0 | 100 % |
| Health- and velocity-aware reshaping (ours) | 51.9 % | 0.5 | 99 % |
| Shiro 2022 | 46.7 % | 5.6 | 89 % |
| Health-aware A* | 37.1 % | 15.2 | 71 % |
| Keszocze 2017 | 36.7 % | 15.6 | 70 % |
| A* | 29.7 % | 22.7 | 57 % |

Per blocked fraction (expected on time, ours / optimum): 2% 79.8 / 80.5; 4% 73.7 / 74.4; 6% 65.5 / 66.1; 8% 46.0 / 46.5; 10% 28.7 / 29.0; 12% 17.6 / 17.7; 15% 9.0 / 9.1; 20% 1.8 / 1.8


## With the benchmark's dice (v1.0 scoring, frozen tiers)

| track | optimum | ours | lead of the optimum over ours (pts, 95 % CI) |
|---|---|---|---|
| V-soft | 48.7 % | 47.1 % | +1.6 [+0.2, +2.9] |
| V-hard | 52.7 % | 52.1 % | +0.6 [-0.0, +1.3] |
