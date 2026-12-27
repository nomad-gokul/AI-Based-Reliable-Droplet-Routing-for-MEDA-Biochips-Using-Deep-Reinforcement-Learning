# Experiment 42: learned plan critic on track ML (600 tasks x 8 dice, deadline 1.5 T, Exp 20 executor)

| router | k3_s40_b0.20 | k3_s40_b0.30 | k3_s40_b0.40 | k4_s30_b0.20 | k4_s30_b0.30 | k4_s30_b0.40 | pooled | vs joint plan (pts, 95 % CI) |
|---|---|---|---|---|---|---|---|---|
| Joint plan (Exp 13) | 95.5 | 63.5 | 23.4 | 77.9 | 44.9 | 13.5 | 53.1 | +0.0 [+0.0, +0.0] |
| Learned plan critic, seed 0 | 97.6 | 69.1 | 27.9 | 83.9 | 47.8 | 15.0 | 56.9 | +3.8 [+2.5, +5.1] |
| Learned plan critic, seed 1 | 97.2 | 68.6 | 27.8 | 83.2 | 48.5 | 14.4 | 56.6 | +3.5 [+2.2, +4.9] |
| Learned plan critic, seed 2 | 97.4 | 69.0 | 27.1 | 83.9 | 48.2 | 15.6 | 56.9 | +3.8 [+2.4, +5.2] |
| Simulation pick (10 runs per plan) | 97.6 | 67.2 | 27.8 | 84.2 | 48.5 | 15.0 | 56.7 | +3.6 [+2.5, +4.9] |
| Simulation pick (40 runs per plan) | 97.1 | 68.6 | 27.9 | 85.5 | 48.9 | 16.1 | 57.4 | +4.2 [+3.1, +5.6] |
| Best plan for these dice (bound) | 98.0 | 71.8 | 30.5 | 88.6 | 53.2 | 18.9 | 60.2 | +7.1 [+5.9, +8.3] |

Decision time per task (Exp 20 log): sim10_ms 349.1 ms, sim40_ms 1411.5 ms, critic_ms 0.1 ms
