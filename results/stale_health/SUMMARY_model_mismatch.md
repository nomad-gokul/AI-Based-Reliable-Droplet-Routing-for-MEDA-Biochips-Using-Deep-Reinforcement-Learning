# Experiment 175: a wrong move model (correct sensor; 10 chips x 1,000 jobs)

| true step success | ours | + calibration (2,000) | + calibration (500) | health-aware A* | ours minus health-aware A* | calibration (500) minus ours |
|---|---|---|---|---|---|---|
| p ** 0.7 (easier than modelled) | 37.2 % | 39.0 % | 38.9 % | 32.6 % | +4.6 [+3.2, +5.6], 9/10 | +1.7 [+1.1, +2.4], 10/10 |
| p (the model is right) | 27.1 % | 27.5 % | 27.8 % | 23.4 % | +3.7 [+2.9, +4.5], 10/10 | +0.7 [+0.1, +1.2], 8/10 |
| p ** 1.5 (harder than modelled) | 18.5 % | 18.3 % | 18.4 % | 16.0 % | +2.4 [+1.6, +3.2], 9/10 | -0.1 [-0.4, +0.2], 3/10 |
