# Experiment 97: five droplets (30-50 % blocked, one die)

| router | on time | vs joint planning | planning ms, median | 90th percentile |
|---|---|---|---|---|
| seq-health-astar | 13.0 % | -41.3 [-46.7, -36.0] | - | - |
| seq-hv-reshaping | 17.0 % | -37.3 [-43.0, -31.7] | - | - |
| joint-hv-nodes-5 | 54.7 % | +0.3 [-1.3, +2.0] | 1061 | 4174 |
| joint-hv-reshaping | 54.3 % | +0.0 [+0.0, +0.0] | 3511 | 11264 |
| joint-on-time | 60.7 % | +6.3 [+3.0, +9.7] | 8445 | 25615 |

## 3 dice per task, fast routers (Experiment 99)

| router | on time | vs joint planning (limit 5) |
|---|---|---|
| seq-health-astar | 13.8 % | -40.2 [-44.4, -36.0] |
| seq-hv-reshaping | 16.4 % | -37.6 [-41.6, -33.4] |
| joint-hv-nodes-5 | 54.0 % | +0.0 [+0.0, +0.0] |
| joint-on-time-fast | 59.6 % | +5.6 [+3.2, +8.1] |
