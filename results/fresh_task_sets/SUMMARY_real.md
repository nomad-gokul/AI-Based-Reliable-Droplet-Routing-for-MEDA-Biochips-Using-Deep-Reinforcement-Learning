# Experiment 230: fresh task sets on the realistic boards

## V-soft-elfar-real

| router | frozen | fresh |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 48.7 % | 48.7 % |
| Health-aware A* | 13.5 % | 16.2 % |
| Shiro 2022 | 12.7 % | 13.8 % |
| A* | 1.0 % | 0.7 % |
| Keszocze 2017 | 1.0 % | 0.7 % |

Kendall tau frozen vs fresh: 1.00
Lead of our router over the next best: frozen: +35.2 [+31.3, +39.0] vs Health-aware A*; fresh: +32.5 [+29.0, +36.2] vs Health-aware A*

## V-hard-elfar-real

| router | frozen | fresh |
|---|---|---|
| Health- and velocity-aware reshaping (ours) | 50.2 % | 51.0 % |
| Shiro 2022 | 30.1 % | 30.6 % |
| Health-aware A* | 11.4 % | 12.0 % |
| A* | 1.2 % | 1.7 % |
| Keszocze 2017 | 1.2 % | 1.7 % |

Kendall tau frozen vs fresh: 1.00
Lead of our router over the next best: frozen: +20.0 [+18.2, +22.0] vs Shiro 2022; fresh: +20.5 [+18.6, +22.3] vs Shiro 2022

