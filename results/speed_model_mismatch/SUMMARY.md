# Experiment 62: wrong speed model

| track | true speed | router | headline on time | vs health-aware A* (pts, 95 % CI) |
|---|---|---|---|---|
| V-soft-unit | unit speed | Health-aware A* | 57.9 % | +0.0 [+0.0, +0.0] |
| V-soft-unit | unit speed | Health- and velocity-aware reshaping (ours) | 58.3 % | +0.4 [-0.1, +1.1] |
| V-soft-unit | unit speed | ours, assuming shape-dependent speed | 49.7 % | -8.2 [-10.4, -6.1] |
| V-hard-unit | unit speed | Health-aware A* | 34.9 % | +0.0 [+0.0, +0.0] |
| V-hard-unit | unit speed | Health- and velocity-aware reshaping (ours) | 44.6 % | +9.7 [+8.4, +11.1] |
| V-hard-unit | unit speed | ours, assuming shape-dependent speed | 41.0 % | +6.1 [+4.6, +7.7] |
| V-soft | shape-dependent | Health-aware A* | 37.6 % | +0.0 [+0.0, +0.0] |
| V-soft | shape-dependent | Health- and velocity-aware reshaping (ours) | 47.1 % | +9.6 [+7.2, +11.9] |
| V-soft | shape-dependent | ours, assuming unit speed | 37.6 % | -0.0 [-0.6, +0.6] |
| V-hard | shape-dependent | Health-aware A* | 38.2 % | +0.0 [+0.0, +0.0] |
| V-hard | shape-dependent | Health- and velocity-aware reshaping (ours) | 52.1 % | +13.9 [+12.2, +15.7] |
| V-hard | shape-dependent | ours, assuming unit speed | 46.2 % | +8.1 [+6.7, +9.4] |
