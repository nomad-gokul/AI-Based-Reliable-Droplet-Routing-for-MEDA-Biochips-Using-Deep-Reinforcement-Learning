# Experiment 49: planning on the middle of the sensor bin

## V-hard-elfar: headline on-time (Exp 34 tiers) and lead over health-aware A* (pts, 95 % CI)

| router | 1 bit | 2 bits | 3 bits |
|---|---|---|---|
| Health-aware A* | 20.7 % (+0.0 [+0.0, +0.0]) | 21.3 % (+0.0 [+0.0, +0.0]) | 21.9 % (+0.0 [+0.0, +0.0]) |
| health-aware A* + bin-midpoint estimate | 21.7 % (+0.9 [-0.2, +2.1]) | 21.8 % (+0.5 [-0.3, +1.3]) | 22.3 % (+0.4 [-0.2, +1.1]) |
| Health- and velocity-aware reshaping (ours) | 28.0 % (+7.3 [+5.5, +8.9]) | 29.6 % (+8.3 [+6.5, +10.1]) | 30.9 % (+8.9 [+7.1, +10.7]) |
| ours + bin-midpoint estimate | 31.1 % (+10.4 [+8.6, +12.3]) | 30.8 % (+9.5 [+7.7, +11.3]) | 31.2 % (+9.3 [+7.5, +11.1]) |

## L-elfar: on-time jobs (lead over health-aware A*, 95 % CI over 10 chips), jobs before the first late job

| router | 1 bit | 2 bits | 3 bits |
|---|---|---|---|
| ours + bin-midpoint estimate | 25.3 % (+5.7 [+4.7, +6.5]), 98 | 27.4 % (+4.8 [+4.0, +5.5]), 97 | 27.8 % (+4.3 [+3.4, +5.2]), 103 |
| health-aware A* + bin-midpoint estimate | 21.4 % (+1.8 [+1.4, +2.3]), 74 | 23.4 % (+0.7 [+0.2, +1.2]), 82 | 23.8 % (+0.3 [+0.1, +0.6]), 82 |
| Health-aware A* | 19.6 % (+0.0 [+0.0, +0.0]), 14 | 22.7 % (+0.0 [+0.0, +0.0]), 74 | 23.4 % (+0.0 [+0.0, +0.0]), 82 |
| Health- and velocity-aware reshaping (ours) | 17.8 % (-1.8 [-3.0, -0.8]), 20 | 26.4 % (+3.8 [+2.9, +4.6]), 103 | 27.1 % (+3.7 [+2.9, +4.5]), 100 |
