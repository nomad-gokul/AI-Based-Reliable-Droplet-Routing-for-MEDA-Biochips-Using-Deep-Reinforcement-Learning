# Experiment 87: routable M-hard tasks

| droplets | walls | routable |
|---|---|---|
| 2 | 2 % | 100 % |
| 2 | 4 % | 99 % |
| 2 | 6 % | 92 % |
| 2 | 8 % | 49 % |
| 3 | 2 % | 100 % |
| 3 | 4 % | 93 % |
| 3 | 6 % | 79 % |
| 3 | 8 % | 43 % |

Headline settings (Exp 86), 5 dice, routable tasks only:

| router | on time (all tasks) | on time (routable) | vs joint planning, routable |
|---|---|---|---|
| seq-health-astar | 13.9 % | 23.0 % | -64.4 [-70.7, -57.9] |
| seq-hv-reshaping | 29.5 % | 52.0 % | -35.4 [-41.5, -29.3] |
| joint-fixed-shape | 37.1 % | 63.4 % | -24.0 [-30.1, -17.9] |
| joint-hv-reshaping | 50.5 % | 87.4 % | +0.0 [+0.0, +0.0] |
| joint-on-time | 52.2 % | 90.5 % | +3.1 [+1.2, +5.3] |
