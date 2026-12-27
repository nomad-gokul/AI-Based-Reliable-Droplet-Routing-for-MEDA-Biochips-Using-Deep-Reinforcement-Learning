# Experiment 55: sensor noise

## V-hard-elfar: headline on-time (medium + hard settings of Exp 34)

| router | no noise (v1.0) | sigma 0.05 | sigma 0.1 | sigma 0.2 |
|---|---|---|---|---|
| A* | 7.1 % | 7.1 % | 7.1 % | 7.1 % |
| Health-aware A* | 21.9 % | 22.1 % | 21.5 % | 20.3 % |
| health-aware A* + bin-midpoint estimate | 22.3 % | 22.1 % | 21.7 % | 20.3 % |
| Shiro 2022 | 19.5 % | 19.5 % | 19.5 % | 19.5 % |
| Health- and velocity-aware reshaping (ours) | 30.9 % | 30.4 % | 30.2 % | 27.9 % |
| ours + bin-midpoint estimate | 31.2 % | 30.9 % | 30.7 % | 29.2 % |
| Elfar 2023 (deep RL, rebuilt) | 4.2 % | 3.6 % | 3.8 % | 4.4 % |
| lead of ours over health-aware A* (pts) | +8.9 [+7.1, +10.7] | +8.3 [+6.3, +10.1] | +8.7 [+6.9, +10.5] | +7.6 [+5.8, +9.5] |

## L-elfar: on-time jobs and jobs before the first late job (10 chips, 1,000 jobs)

| router | no noise (v1.0) | sigma 0.05 | sigma 0.1 | sigma 0.2 |
|---|---|---|---|---|
| ours + bin-midpoint estimate | 27.8 %, 103 | 27.8 %, 103 | 27.5 %, 100 | 26.3 %, 98 |
| Health- and velocity-aware reshaping (ours) | 27.1 %, 100 | 27.1 %, 106 | 26.6 %, 100 | 26.0 %, 102 |
| lead of ours over health-aware A* (on-time pts, 95 % CI over chips) | +3.7 [+2.8, +4.5] | +3.3 [+2.2, +4.0] | +3.2 [+2.3, +3.8] | +3.6 [+2.6, +4.5] |
| health-aware A* + bin-midpoint estimate | 23.8 %, 82 | 23.9 %, 78 | 23.6 %, 74 | 22.8 %, 78 |
| Health-aware A* | 23.4 %, 82 | 23.8 %, 86 | 23.4 %, 88 | 22.4 %, 80 |
| Shiro 2022 | 21.7 %, 86 | 21.7 %, 86 | 21.7 %, 86 | 21.7 %, 86 |
| A* | 10.8 %, 31 | 10.8 %, 31 | 10.8 %, 31 | 10.8 %, 31 |
| Elfar 2023 (deep RL, rebuilt) | 9.0 %, 2 | 8.9 %, 1 | 9.1 %, 4 | 8.8 %, 3 |
