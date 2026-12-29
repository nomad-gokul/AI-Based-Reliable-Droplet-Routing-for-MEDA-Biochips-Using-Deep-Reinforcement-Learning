# Experiment 145: late or not delivered, Elfar's move model (30 and 60 pooled)

## V-soft-elfar

| router | route length | on time | late | not delivered |
|---|---|---|---|---|
| A* | T < 80 (1008 tasks) | 30.7 % | 53.6 % | 15.8 % |
| A* | 80-160 (484 tasks) | 19.4 % | 53.7 % | 26.9 % |
| A* | T >= 160 (46 tasks) | 37.0 % | 30.4 % | 32.6 % |
| Health-aware A* | T < 80 (1008 tasks) | 82.4 % | 17.6 % | 0.0 % |
| Health-aware A* | 80-160 (484 tasks) | 81.0 % | 19.0 % | 0.0 % |
| Health-aware A* | T >= 160 (46 tasks) | 82.6 % | 17.4 % | 0.0 % |
| Keszocze 2017 | T < 80 (1008 tasks) | 30.7 % | 53.6 % | 15.8 % |
| Keszocze 2017 | 80-160 (484 tasks) | 19.4 % | 53.7 % | 26.9 % |
| Keszocze 2017 | T >= 160 (46 tasks) | 37.0 % | 30.4 % | 32.6 % |
| Shiro 2022 | T < 80 (1008 tasks) | 64.6 % | 27.6 % | 7.8 % |
| Shiro 2022 | 80-160 (484 tasks) | 52.1 % | 32.2 % | 15.7 % |
| Shiro 2022 | T >= 160 (46 tasks) | 52.2 % | 21.7 % | 26.1 % |
| Health- and velocity-aware reshaping (ours) | T < 80 (1008 tasks) | 93.2 % | 6.8 % | 0.0 % |
| Health- and velocity-aware reshaping (ours) | 80-160 (484 tasks) | 97.7 % | 2.3 % | 0.0 % |
| Health- and velocity-aware reshaping (ours) | T >= 160 (46 tasks) | 100.0 % | 0.0 % | 0.0 % |

## V-hard-elfar

| router | route length | on time | late | not delivered |
|---|---|---|---|---|
| A* | T < 80 (683 tasks) | 22.7 % | 68.7 % | 8.6 % |
| A* | 80-160 (241 tasks) | 3.7 % | 78.8 % | 17.4 % |
| A* | T >= 160 (31 tasks) | 0.0 % | 71.0 % | 29.0 % |
| Health-aware A* | T < 80 (683 tasks) | 63.4 % | 28.8 % | 7.8 % |
| Health-aware A* | 80-160 (241 tasks) | 34.4 % | 49.0 % | 16.6 % |
| Health-aware A* | T >= 160 (31 tasks) | 32.3 % | 41.9 % | 25.8 % |
| Keszocze 2017 | T < 80 (683 tasks) | 28.3 % | 70.7 % | 1.0 % |
| Keszocze 2017 | 80-160 (241 tasks) | 6.6 % | 92.1 % | 1.2 % |
| Keszocze 2017 | T >= 160 (31 tasks) | 0.0 % | 96.8 % | 3.2 % |
| Shiro 2022 | T < 80 (683 tasks) | 58.3 % | 41.3 % | 0.4 % |
| Shiro 2022 | 80-160 (241 tasks) | 27.8 % | 71.8 % | 0.4 % |
| Shiro 2022 | T >= 160 (31 tasks) | 6.5 % | 93.5 % | 0.0 % |
| Health- and velocity-aware reshaping (ours) | T < 80 (683 tasks) | 85.8 % | 14.2 % | 0.0 % |
| Health- and velocity-aware reshaping (ours) | 80-160 (241 tasks) | 89.2 % | 10.8 % | 0.0 % |
| Health- and velocity-aware reshaping (ours) | T >= 160 (31 tasks) | 93.5 % | 6.5 % | 0.0 % |

