# Experiment 202: defects the sensor misses on the 30 x 60 chip (3 % of working electrodes)

| track | ours | failure-aware | health-aware A* | Shiro 2022 | A* | ours minus health-aware A* | failure-aware minus ours |
|---|---|---|---|---|---|---|---|
| V-soft-elfar-30x60 | 48.0 % |  | 26.7 % | 14.0 % | 2.3 % | +21.3 [+15.7, +27.0] |  |
| V-soft-elfar-30x60-h03 | 34.3 % | 35.3 % | 20.0 % | 11.7 % | 2.3 % | +14.3 [+9.3, +19.7] | +1.0 [-0.3, +2.3] |
| V-hard-elfar-30x60 | 26.1 % |  | 14.8 % | 12.9 % | 4.3 % | +11.3 [+9.5, +13.2] |  |
| V-hard-elfar-30x60-h03 | 18.3 % | 18.1 % | 11.6 % | 9.3 % | 3.6 % | +6.7 [+5.2, +8.3] | -0.3 [-0.5, -0.1] |

Over a chip's life (10 chips x 1,000 jobs, per-job success):

| track | ours | health-aware A* | ours minus health-aware A* (95 % CI, chips ahead) |
|---|---|---|---|
| L-elfar-30x60 | 31.5 % | 22.9 % | +8.6 [+7.4, +9.9], 10/10 |
| L-elfar-30x60-h03 | 27.6 % | 19.5 % | +8.1 [+7.2, +9.1], 10/10 |
