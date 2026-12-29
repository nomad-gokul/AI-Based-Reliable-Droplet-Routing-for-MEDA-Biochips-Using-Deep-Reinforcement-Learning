# Experiment 131: late or not delivered (30, 60 and 90 pooled)

## V-soft

| router | route length | on time | late | not delivered | median t/T when late |
|---|---|---|---|---|---|
| A* | T < 80 | 64.1 % | 35.9 % | 0.0 % | 1.75 |
| A* | 80-160 | 53.0 % | 47.0 % | 0.0 % | 1.74 |
| A* | T >= 160 | 51.5 % | 48.5 % | 0.0 % | 1.73 |
| Health-aware A* | T < 80 | 86.6 % | 13.4 % | 0.0 % | 1.61 |
| Health-aware A* | 80-160 | 85.5 % | 14.5 % | 0.0 % | 1.61 |
| Health-aware A* | T >= 160 | 84.4 % | 15.6 % | 0.0 % | 1.59 |
| Keszocze 2017 | T < 80 | 64.1 % | 35.9 % | 0.0 % | 1.75 |
| Keszocze 2017 | 80-160 | 53.0 % | 47.0 % | 0.0 % | 1.74 |
| Keszocze 2017 | T >= 160 | 51.5 % | 48.5 % | 0.0 % | 1.73 |
| Shiro 2022 | T < 80 | 81.1 % | 18.8 % | 0.1 % | 1.69 |
| Shiro 2022 | 80-160 | 77.8 % | 22.2 % | 0.0 % | 1.64 |
| Shiro 2022 | T >= 160 | 76.5 % | 23.5 % | 0.0 % | 1.64 |
| Health- and velocity-aware reshaping (ours) | T < 80 | 95.7 % | 4.3 % | 0.0 % | 1.59 |
| Health- and velocity-aware reshaping (ours) | 80-160 | 97.7 % | 2.3 % | 0.0 % | 1.55 |
| Health- and velocity-aware reshaping (ours) | T >= 160 | 98.8 % | 1.2 % | 0.0 % | 1.52 |

## V-hard

| router | route length | on time | late | not delivered | median t/T when late |
|---|---|---|---|---|---|
| A* | T < 80 | 59.2 % | 31.7 % | 9.1 % | 1.68 |
| A* | 80-160 | 35.2 % | 48.1 % | 16.8 % | 1.68 |
| A* | T >= 160 | 16.7 % | 54.3 % | 29.0 % | 1.68 |
| Health-aware A* | T < 80 | 73.7 % | 17.2 % | 9.1 % | 1.61 |
| Health-aware A* | 80-160 | 54.5 % | 28.7 % | 16.8 % | 1.59 |
| Health-aware A* | T >= 160 | 35.9 % | 35.1 % | 29.0 % | 1.63 |
| Keszocze 2017 | T < 80 | 67.8 % | 32.2 % | 0.0 % | 1.64 |
| Keszocze 2017 | 80-160 | 51.7 % | 48.3 % | 0.0 % | 1.63 |
| Keszocze 2017 | T >= 160 | 35.5 % | 64.5 % | 0.0 % | 1.61 |
| Shiro 2022 | T < 80 | 87.8 % | 12.2 % | 0.0 % | 1.61 |
| Shiro 2022 | 80-160 | 81.6 % | 18.4 % | 0.0 % | 1.59 |
| Shiro 2022 | T >= 160 | 77.3 % | 22.7 % | 0.0 % | 1.56 |
| Health- and velocity-aware reshaping (ours) | T < 80 | 95.4 % | 4.6 % | 0.0 % | 1.58 |
| Health- and velocity-aware reshaping (ours) | 80-160 | 95.7 % | 4.3 % | 0.0 % | 1.53 |
| Health- and velocity-aware reshaping (ours) | T >= 160 | 97.4 % | 2.6 % | 0.0 % | 1.52 |

