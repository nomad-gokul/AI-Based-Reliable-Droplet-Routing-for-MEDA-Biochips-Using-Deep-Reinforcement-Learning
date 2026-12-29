# Experiment 147: a self-calibrating sensor estimate (Elfar's move model, 3 bits)

| track | sensor | ours | self-calibrating | health-aware A* | self-calibrating minus ours | self-calibrating minus health-aware A* |
|---|---|---|---|---|---|---|
| V-soft-elfar | exact reading | 46.4 % | 45.6 % | 37.2 % | -0.9 [-1.9, +0.1] | +8.3 [+5.8, +10.9] |
| V-soft-elfar | reads +0.25 | 45.6 % | 44.4 % | 36.6 % | -1.1 [-2.1, -0.2] | +7.9 [+5.3, +10.3] |
| V-soft-elfar | reads -0.25 | 41.2 % | 42.6 % | 37.8 % | +1.3 [-0.3, +2.9] | +4.8 [+2.1, +7.3] |
| V-hard-elfar | exact reading | 30.9 % | 29.3 % | 21.9 % | -1.5 [-2.5, -0.6] | +7.4 [+5.6, +9.2] |
| V-hard-elfar | reads +0.25 | 30.5 % | 29.7 % | 22.2 % | -0.7 [-1.5, +0.1] | +7.5 [+5.8, +9.3] |
| V-hard-elfar | reads -0.25 | 22.7 % | 26.5 % | 19.5 % | +3.8 [+2.5, +5.2] | +7.0 [+5.1, +8.9] |
