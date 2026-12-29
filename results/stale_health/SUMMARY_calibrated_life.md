# Experiment 148: self-calibration over a chip's life (L-elfar-bm25, 10 chips x 1,000 jobs)

| router | per-job success | successful jobs per chip | minus ours (95 % CI over chips, chips ahead) |
|---|---|---|---|
| hv-reshaping | 19.6 % | 196 |  |
| hv-calibrated | 22.8 % | 228 | +3.2 [+2.7, +3.6], 10/10 |
| hv-calibrated-chip | 27.7 % | 277 | +8.1 [+7.5, +8.8], 10/10 |
| health-astar | 19.2 % | 192 | -0.4 [-1.3, +0.7], 2/10 |

Unbiased sensor (L-elfar): ours 27.1 %, hv-calibrated-chip 27.5 % (+0.4 [-0.3, +1.0], 7/10 chips ahead), health-aware A* 23.4 %.
