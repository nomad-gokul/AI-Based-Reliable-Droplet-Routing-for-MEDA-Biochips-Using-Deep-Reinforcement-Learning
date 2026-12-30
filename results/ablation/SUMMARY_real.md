# Experiment 231: health x speed x shape ablation on the most realistic boards (v1.0 rules)

## V-soft-elfar-real (2 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 48.7 % |
| x | x |  | health + time, fixed shape | 30.7 % |
| x |  |  | Health-aware A* | 13.5 % |
| x |  | x | health + shape (no speed) | 13.3 % |
|  | x | x | Shiro 2022 | 12.7 % |
|  | x |  | time, fixed shape | 4.8 % |
|  |  |  | A* | 1.0 % |
|  |  | x | Keszocze 2017 | 1.0 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +21.7 | [+19.4, +24.0] |
| speed | +17.0 | [+15.2, +18.8] |
| shape | +6.4 | [+5.3, +7.6] |
| health x speed | +9.2 | [+7.6, +11.0] |
| health x shape | +2.5 | [+1.4, +3.6] |
| speed x shape | +6.5 | [+5.4, +7.6] |
| health x speed x shape | +2.6 | [+1.5, +3.7] |

## V-hard-elfar-real (8 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 50.2 % |
|  | x | x | Shiro 2022 | 30.1 % |
| x | x |  | health + time, fixed shape | 25.3 % |
| x |  | x | health + shape (no speed) | 13.1 % |
| x |  |  | Health-aware A* | 11.4 % |
|  | x |  | time, fixed shape | 6.5 % |
|  |  |  | A* | 1.2 % |
|  |  | x | Keszocze 2017 | 1.2 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +15.3 | [+14.3, +16.3] |
| speed | +21.3 | [+20.3, +22.3] |
| shape | +12.6 | [+11.9, +13.3] |
| health x speed | +4.2 | [+3.4, +5.0] |
| health x shape | +0.7 | [+0.1, +1.3] |
| speed x shape | +11.7 | [+11.0, +12.4] |
| health x speed x shape | -0.1 | [-0.8, +0.5] |

