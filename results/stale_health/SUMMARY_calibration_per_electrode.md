# Experiment 150: self-calibration with per-electrode sensor errors (L-elfar, 10 chips x 1,000 jobs)

| reading error | ours | self-calibrating (per chip) | health-aware A* | calibrated minus ours | chips ahead |
|---|---|---|---|---|---|
| none | 27.1 % | 27.5 % | 23.4 % | +0.4 [-0.3, +1.0] | 7/10 |
| -0.25 on every electrode | 19.6 % | 27.7 % | 19.2 % | +8.1 [+7.5, +8.8] | 10/10 |
| N(-0.25, 0.15) per electrode | 20.8 % | 26.8 % | 18.4 % | +6.0 [+5.4, +6.7] | 10/10 |
| N(0, 0.2) per electrode | 25.7 % | 26.6 % | 22.4 % | +0.9 [+0.2, +1.5] | 9/10 |
