# Experiment 41: fresh task sets

## V-soft

| router | frozen | fresh 1 | fresh 2 |
|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 47.1 % | 46.6 % | 47.9 % |
| Health-aware A* | 37.6 % | 38.8 % | 40.4 % |
| Shiro 2022 | 32.9 % | 32.8 % | 33.9 % |
| A* | 21.2 % | 22.4 % | 21.3 % |
| Keszocze 2017 | 21.2 % | 22.4 % | 21.3 % |
| Elfar 2023 (deep RL, rebuilt) | 5.8 % | 5.6 % | 5.4 % |

Kendall tau frozen vs fresh: 1.00, 1.00
Lead of our router over the next best: frozen: +9.6 [+7.2, +11.9] vs Health-aware A*; fresh 1: +7.8 [+5.7, +10.0] vs Health-aware A*; fresh 2: +7.4 [+5.2, +9.9] vs Health-aware A*

## V-hard

| router | frozen | fresh 1 | fresh 2 |
|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 52.1 % | 50.3 % | 52.6 % |
| Shiro 2022 | 48.1 % | 45.4 % | 47.2 % |
| Health-aware A* | 38.2 % | 36.4 % | 38.3 % |
| Keszocze 2017 | 37.9 % | 34.4 % | 38.2 % |
| A* | 31.1 % | 27.6 % | 30.8 % |
| Elfar 2023 (deep RL, rebuilt) | 6.7 % | 6.5 % | 6.4 % |

Kendall tau frozen vs fresh: 1.00, 1.00
Lead of our router over the next best: frozen: +4.0 [+2.8, +5.2] vs Shiro 2022; fresh 1: +4.9 [+3.7, +6.1] vs Shiro 2022; fresh 2: +5.4 [+4.2, +6.7] vs Shiro 2022

