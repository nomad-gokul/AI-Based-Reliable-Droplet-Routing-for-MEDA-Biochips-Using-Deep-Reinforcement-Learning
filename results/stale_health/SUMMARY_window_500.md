# Experiment 174: calibration window 500 against 2,000 (10 chips x 1,000 jobs)

| sensor | track | ours | window 2,000 | window 500 | 500 minus 2,000 (95 % CI) | chips 500 ahead |
|---|---|---|---|---|---|---|
| correct | L-elfar | 27.1 % | 27.5 % | 27.8 % | +0.3 [-0.3, +0.8] | 7/10 |
| 0.25 high | L-elfar-bp25 | 27.4 % | 26.8 % | 27.2 % | +0.5 [+0.1, +0.8] | 7/10 |
| 0.1 low | L-elfar-bm10 | 25.6 % | 27.6 % | 27.7 % | +0.1 [-0.4, +0.7] | 3/10 |
| 0.25 low | L-elfar-bm25 | 19.6 % | 27.7 % | 27.8 % | +0.1 [-0.3, +0.5] | 4/10 |
| 0.4 low | L-elfar-bm40 | 17.5 % | 27.9 % | 27.7 % | -0.2 [-0.6, +0.1] | 4/10 |
| N(-0.25, 0.15) per electrode | L-elfar-bm25-sd15 | 20.8 % | 26.8 % | 27.1 % | +0.2 [-0.5, +0.9] | 6/10 |
| N(0, 0.2) per electrode | L-elfar-sd20 | 25.7 % | 26.6 % | 26.5 % | -0.1 [-0.5, +0.4] | 4/10 |
| drifting to 0.4 low | L-elfar-drift | 25.4 % | 27.6 % | 27.4 % | -0.2 [-0.6, +0.1] | 2/10 |
| correct, then 0.25 low after job 150 | L-elfar-step | 22.8 % | 27.2 % | 28.0 % | +0.8 [+0.4, +1.2] | 8/10 |
| gain 0.7 | L-elfar-x07 | 19.7 % | 27.6 % | 27.5 % | -0.1 [-0.4, +0.2] | 4/10 |
| gain 0.5 | L-elfar-x05 | 19.0 % | 26.8 % | 27.0 % | +0.2 [-0.2, +0.7] | 6/10 |
| 1-bit | L-elfar-b1 | 17.8 % | 25.6 % | 25.2 % | -0.4 [-1.0, +0.2] | 4/10 |

Range of the difference over 12 sensors: -0.4 to +0.8 points.
