# Experiment 37: health-sensor precision

## V-hard-elfar: headline on-time (medium + hard settings of Exp 34)

| router | 1 bit | 2 bits | 3 bits (v1.0) | exact |
|---|---|---|---|---|
| Health-aware A* | 20.7 % | 21.3 % | 21.9 % | 22.5 % |
| health + time, fixed shape | 20.3 % | 22.0 % | 22.9 % | 22.7 % |
| Health- and velocity-aware reshaping (ours) | 28.0 % | 29.6 % | 30.9 % | 31.1 % |
| Elfar 2023 (deep RL, rebuilt) | 4.3 % | 4.4 % | 4.2 % | 4.1 % |
| lead of ours over health-aware A* (pts) | +7.3 [+5.5, +8.9] | +8.3 [+6.5, +10.1] | +8.9 [+7.1, +10.7] | +8.7 [+6.9, +10.5] |

## L-elfar: on-time jobs and jobs before the first late job (10 chips, 1,000 jobs)

| router | 1 bit | 2 bits | 3 bits (v1.0) | exact |
|---|---|---|---|---|
| Health-aware A* | 19.6 %, 14 | 22.7 %, 74 | 23.4 %, 82 | 24.5 %, 91 |
| Health- and velocity-aware reshaping (ours) | 17.8 %, 20 | 26.4 %, 103 | 27.1 %, 100 | 28.4 %, 118 |
| lead of ours over health-aware A* (on-time pts, 95 % CI over chips) | -1.8 [-3.0, -0.8] | +3.8 [+2.8, +4.6] | +3.7 [+2.8, +4.5] | +3.9 [+3.0, +4.8] |
| health + time, fixed shape | 10.3 %, 13 | 22.0 %, 80 | 23.4 %, 86 | 24.3 %, 93 |
| Elfar 2023 (deep RL, rebuilt) | 8.0 %, 2 | 8.8 %, 3 | 9.0 %, 2 | 8.9 %, 3 |
