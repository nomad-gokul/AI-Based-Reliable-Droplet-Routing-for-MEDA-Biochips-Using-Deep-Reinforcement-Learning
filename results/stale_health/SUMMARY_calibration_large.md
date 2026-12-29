# Experiment 165: per-task self-calibration on 60 x 60 chips

| track | sensor | ours | self-calibrating | health-aware A* | calibrated minus ours | calibrated minus health-aware A* |
|---|---|---|---|---|---|---|
| V-soft-elfar-s60 | correct | 49.7 % | 46.7 % | 30.3 % | -3.0 [-6.0, -0.3] | +16.3 [+11.0, +21.7] |
| V-soft-elfar-s60 | 0.25 low | 46.3 % | 45.3 % | 29.0 % | -1.0 [-5.0, +3.0] | +16.3 [+10.7, +21.7] |
| V-hard-elfar-s60 | correct | 24.3 % | 23.4 % | 12.6 % | -0.9 [-2.2, +0.3] | +10.8 [+8.7, +13.0] |
| V-hard-elfar-s60 | 0.25 low | 15.4 % | 20.2 % | 9.9 % | +4.7 [+3.0, +6.6] | +10.2 [+8.1, +12.4] |
