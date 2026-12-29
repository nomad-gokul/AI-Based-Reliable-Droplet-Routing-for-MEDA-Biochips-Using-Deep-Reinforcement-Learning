# Experiment 149: per-chip self-calibration against the sensor offset (L-elfar, 10 chips x 1,000 jobs)

| sensor offset | ours | self-calibrating (per chip) | health-aware A* | calibrated minus ours | chips ahead |
|---|---|---|---|---|---|
| -0.40 | 17.5 % | 27.9 % | 13.8 % | +10.4 [+9.6, +11.4] | 10/10 |
| -0.25 | 19.6 % | 27.7 % | 19.2 % | +8.1 [+7.5, +8.8] | 10/10 |
| -0.10 | 25.6 % | 27.6 % | 22.8 % | +2.0 [+1.5, +2.4] | 10/10 |
| +0.00 | 27.1 % | 27.5 % | 23.4 % | +0.4 [-0.3, +1.0] | 7/10 |
| +0.25 | 27.4 % | 26.8 % | 21.0 % | -0.7 [-1.2, -0.2] | 2/10 |
