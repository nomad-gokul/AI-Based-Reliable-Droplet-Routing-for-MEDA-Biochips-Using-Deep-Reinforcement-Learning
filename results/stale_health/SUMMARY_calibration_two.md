# Experiment 179: two-parameter self-calibration (offset and move-model exponent; 10 chips x 1,000 jobs)

| setting | ours | one offset (window 500) | offset + exponent | two minus one | two minus ours |
|---|---|---|---|---|---|
| correct sensor and model | 27.1 % | 27.8 % | 28.0 % | +0.2 [-0.3, +0.7], 6/10 | +0.9 [+0.2, +1.6], 9/10 |
| true success p ** 0.7 | 37.2 % | 38.9 % | 39.8 % | +0.9 [+0.3, +1.4], 9/10 | +2.6 [+2.1, +3.2], 10/10 |
| true success p ** 1.5 | 18.5 % | 18.4 % | 18.5 % | +0.1 [-0.3, +0.4], 6/10 | +0.0 [-0.5, +0.5], 4/10 |
| sensor 0.25 low | 19.6 % | 27.8 % | 27.9 % | +0.1 [-0.5, +0.6], 6/10 | +8.3 [+7.8, +8.9], 10/10 |
| sensor gain 0.5 | 19.0 % | 27.0 % | 27.1 % | +0.1 [-0.2, +0.5], 6/10 | +8.1 [+7.2, +9.1], 10/10 |

| setting | ours told the true model | minus ours |
|---|---|---|
| true success p ** 0.7 | 38.9 % | +1.7 [+1.1, +2.3], 9/10 |
| true success p ** 1.5 | 17.8 % | -0.6 [-1.0, -0.3], 1/10 |
