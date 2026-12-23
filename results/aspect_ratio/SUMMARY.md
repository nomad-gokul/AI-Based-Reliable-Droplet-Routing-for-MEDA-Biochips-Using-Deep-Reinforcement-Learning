# Experiment 26: reshaping under Elfar's 2:1 aspect-ratio limit

Exp 11 lifetime set-up, chips 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 1,000 jobs each. Settings: r3_dl3 = max ratio 3 (Exp 11), r2_dl3 = max ratio 2 with the same deadlines, r2_dl2 = max ratio 2 with deadlines from ratio-2 droplets. On-time in %, 95 % CI over chips (bootstrap, 10,000).

## simple wear

| router | setting | on-time | jobs to 1st fail | last 500 | dead |
|---|---|---|---|---|---|
| Health-aware A* (fixed shape) | r3_dl3 | 33.2 | 26 | 17.5 | 183 |
| Health-aware A* (fixed shape) | r2_dl3 | 33.2 | 26 | 17.5 | 183 |
| Health-aware A* (fixed shape) | r2_dl2 | 38.9 | 73 | 20.6 | 186 |
| Velocity-aware routing [Shiro 2022] | r3_dl3 | 38.0 | 71 | 20.0 | 191 |
| Velocity-aware routing [Shiro 2022] | r2_dl3 | 31.2 | 60 | 14.4 | 189 |
| Velocity-aware routing [Shiro 2022] | r2_dl2 | 36.4 | 81 | 18.5 | 194 |
| Health- and velocity-aware reshaping | r3_dl3 | 48.9 | 92 | 29.3 | 191 |
| Health- and velocity-aware reshaping | r2_dl3 | 41.5 | 73 | 22.8 | 185 |
| Health- and velocity-aware reshaping | r2_dl2 | 48.7 | 105 | 28.9 | 189 |
| + wear anticipation (new) | r3_dl3 | 47.8 | 88 | 27.9 | 182 |
| + wear anticipation (new) | r2_dl3 | 40.7 | 70 | 22.7 | 175 |
| + wear anticipation (new) | r2_dl2 | 47.6 | 93 | 28.6 | 176 |

Paired differences (pts, 95 % CI over chips):

- reshaping gain (health- and velocity-aware reshaping - fixed-shape health-aware A*), r3_dl3: +15.7 [+14.3, +17.1] (10 chips)
- reshaping gain (health- and velocity-aware reshaping - fixed-shape health-aware A*), r2_dl3: +8.3 [+7.2, +9.5] (10 chips)
- reshaping gain (health- and velocity-aware reshaping - fixed-shape health-aware A*), r2_dl2: +9.8 [+8.9, +10.8] (10 chips)
- Health-aware A* (fixed shape): ratio 2 - ratio 3, same deadlines: +0.0 [+0.0, +0.0]
- Velocity-aware routing [Shiro 2022]: ratio 2 - ratio 3, same deadlines: -6.8 [-8.2, -5.3]
- Health- and velocity-aware reshaping: ratio 2 - ratio 3, same deadlines: -7.4 [-8.2, -6.5]
- + wear anticipation (new): ratio 2 - ratio 3, same deadlines: -7.1 [-8.4, -5.8]
- Health-aware A* (fixed shape): deadline from ratio 2 - from ratio 3 (both ratio 2): +5.7 [+4.6, +6.8]
- Velocity-aware routing [Shiro 2022]: deadline from ratio 2 - from ratio 3 (both ratio 2): +5.2 [+4.5, +5.9]
- Health- and velocity-aware reshaping: deadline from ratio 2 - from ratio 3 (both ratio 2): +7.2 [+6.3, +8.4]
- + wear anticipation (new): deadline from ratio 2 - from ratio 3 (both ratio 2): +7.0 [+6.3, +7.8]

## elfar wear

| router | setting | on-time | jobs to 1st fail | last 500 | dead |
|---|---|---|---|---|---|
| Health-aware A* (fixed shape) | r3_dl3 | 21.0 | 38 | 0.3 | 7 |
| Health-aware A* (fixed shape) | r2_dl3 | 21.0 | 38 | 0.3 | 7 |
| Health-aware A* (fixed shape) | r2_dl2 | 23.4 | 82 | 0.4 | 10 |
| Velocity-aware routing [Shiro 2022] | r3_dl3 | 22.4 | 85 | 0.5 | 83 |
| Velocity-aware routing [Shiro 2022] | r2_dl3 | 19.7 | 75 | 0.2 | 83 |
| Velocity-aware routing [Shiro 2022] | r2_dl2 | 21.7 | 86 | 0.5 | 90 |
| Health- and velocity-aware reshaping | r3_dl3 | 29.7 | 105 | 1.1 | 21 |
| Health- and velocity-aware reshaping | r2_dl3 | 23.9 | 91 | 0.4 | 7 |
| Health- and velocity-aware reshaping | r2_dl2 | 27.1 | 100 | 0.6 | 10 |
| + wear anticipation (new) | r3_dl3 | 21.5 | 35 | 1.2 | 29 |
| + wear anticipation (new) | r2_dl3 | 16.1 | 19 | 0.6 | 19 |
| + wear anticipation (new) | r2_dl2 | 18.8 | 29 | 0.9 | 22 |

Paired differences (pts, 95 % CI over chips):

- reshaping gain (health- and velocity-aware reshaping - fixed-shape health-aware A*), r3_dl3: +8.7 [+7.8, +9.6] (10 chips)
- reshaping gain (health- and velocity-aware reshaping - fixed-shape health-aware A*), r2_dl3: +2.9 [+1.9, +3.7] (10 chips)
- reshaping gain (health- and velocity-aware reshaping - fixed-shape health-aware A*), r2_dl2: +3.7 [+2.9, +4.5] (10 chips)
- Health-aware A* (fixed shape): ratio 2 - ratio 3, same deadlines: +0.0 [+0.0, +0.0]
- Velocity-aware routing [Shiro 2022]: ratio 2 - ratio 3, same deadlines: -2.7 [-3.4, -2.1]
- Health- and velocity-aware reshaping: ratio 2 - ratio 3, same deadlines: -5.8 [-6.8, -4.8]
- + wear anticipation (new): ratio 2 - ratio 3, same deadlines: -5.4 [-6.6, -4.2]
- Health-aware A* (fixed shape): deadline from ratio 2 - from ratio 3 (both ratio 2): +2.5 [+2.0, +3.0]
- Velocity-aware routing [Shiro 2022]: deadline from ratio 2 - from ratio 3 (both ratio 2): +2.0 [+1.7, +2.3]
- Health- and velocity-aware reshaping: deadline from ratio 2 - from ratio 3 (both ratio 2): +3.2 [+2.5, +4.0]
- + wear anticipation (new): deadline from ratio 2 - from ratio 3 (both ratio 2): +2.8 [+2.1, +3.4]

## r3_dl3 against the stored Exp 11 results

- simple: 30 of 40 chip x router rows identical; differ: chip 2 + wear anticipation (new): 0.516 -> 0.502; chip 3 + wear anticipation (new): 0.603 -> 0.592; chip 4 + wear anticipation (new): 0.407 -> 0.404; chip 5 + wear anticipation (new): 0.424 -> 0.420; chip 6 + wear anticipation (new): 0.378 -> 0.385; chip 7 + wear anticipation (new): 0.438 -> 0.447; chip 8 + wear anticipation (new): 0.475 -> 0.484; chip 9 + wear anticipation (new): 0.521 -> 0.511; chip 10 + wear anticipation (new): 0.448 -> 0.471; chip 11 + wear anticipation (new): 0.533 -> 0.560
- elfar: 30 of 40 chip x router rows identical; differ: chip 2 + wear anticipation (new): 0.266 -> 0.194; chip 3 + wear anticipation (new): 0.260 -> 0.215; chip 4 + wear anticipation (new): 0.269 -> 0.222; chip 5 + wear anticipation (new): 0.265 -> 0.225; chip 6 + wear anticipation (new): 0.301 -> 0.234; chip 7 + wear anticipation (new): 0.264 -> 0.225; chip 8 + wear anticipation (new): 0.281 -> 0.204; chip 9 + wear anticipation (new): 0.245 -> 0.201; chip 10 + wear anticipation (new): 0.267 -> 0.191; chip 11 + wear anticipation (new): 0.261 -> 0.237
