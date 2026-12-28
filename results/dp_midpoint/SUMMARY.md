# Experiment 80: deadline-aware DP with a 1-bit sensor

## V-hard-elfar-b1 (headline on time)

| router | on time | vs health-aware A* |
|---|---|---|
| Health-aware A* | 20.7 % | +0.0 [+0.0, +0.0] |
| Health- and velocity-aware reshaping (ours) | 28.0 % | +7.3 [+5.5, +8.9] |
| ours + bin-midpoint estimate | 31.1 % | +10.4 [+8.6, +12.3] |
| deadline-aware DP | 31.3 % | +10.6 [+8.8, +12.5] |
| deadline-aware DP + bin-midpoint estimate | 33.3 % | +12.5 [+10.5, +14.6] |

## L-elfar-b1 (10 chips x 1,000 jobs)

| router | on time | jobs before the first late job | vs health-aware A* |
|---|---|---|---|
| ours + bin-midpoint estimate | 25.3 % | 98 | +5.7 [+4.7, +6.5] |
| deadline-aware DP + bin-midpoint estimate | 24.8 % | 89 | +5.2 [+4.3, +5.9] |
| deadline-aware DP | 24.2 % | 88 | +4.7 [+3.4, +5.5] |
| Health-aware A* | 19.6 % | 14 | +0.0 [+0.0, +0.0] |
| Health- and velocity-aware reshaping (ours) | 17.8 % | 20 | -1.8 [-3.0, -0.8] |
