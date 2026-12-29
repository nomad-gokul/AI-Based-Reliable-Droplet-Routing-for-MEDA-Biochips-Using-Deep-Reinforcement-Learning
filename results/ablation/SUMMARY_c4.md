# Experiment 213: health x speed x shape ablation with 4 x 4 fault clusters (v1.0 rules)

## V-soft-c4 (4 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 40.9 % |
| x | x |  | health + time, fixed shape | 39.8 % |
| x |  | x | health + shape (no speed) | 38.7 % |
| x |  |  | Health-aware A* | 38.2 % |
|  | x | x | Shiro 2022 | 19.2 % |
|  | x |  | time, fixed shape | 16.8 % |
|  |  |  | A* | 13.7 % |
|  |  | x | Keszocze 2017 | 13.7 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +23.6 | [+21.5, +25.7] |
| speed | +3.1 | [+2.2, +4.0] |
| shape | +1.0 | [+0.5, +1.5] |
| health x speed | -1.2 | [-2.1, -0.4] |
| health x shape | -0.2 | [-0.6, +0.3] |
| speed x shape | +0.8 | [+0.4, +1.2] |
| health x speed x shape | -0.4 | [-0.8, -0.0] |

## V-hard-c4 (8 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 75.8 % |
| x | x |  | health + time, fixed shape | 70.2 % |
|  | x | x | Shiro 2022 | 66.5 % |
| x |  |  | Health-aware A* | 64.6 % |
| x |  | x | health + shape (no speed) | 64.2 % |
|  | x |  | time, fixed shape | 56.9 % |
|  |  | x | Keszocze 2017 | 46.5 % |
|  |  |  | A* | 46.3 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +14.7 | [+13.4, +15.9] |
| speed | +11.9 | [+10.9, +13.0] |
| shape | +3.8 | [+3.2, +4.3] |
| health x speed | -3.4 | [-4.2, -2.6] |
| health x shape | -1.1 | [-1.5, -0.8] |
| speed x shape | +3.9 | [+3.3, +4.4] |
| health x speed x shape | -0.8 | [-1.2, -0.5] |

## V-soft-elfar-c4 (4 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 43.6 % |
| x | x |  | health + time, fixed shape | 40.9 % |
| x |  | x | health + shape (no speed) | 40.6 % |
| x |  |  | Health-aware A* | 40.0 % |
|  | x | x | Shiro 2022 | 18.7 % |
|  | x |  | time, fixed shape | 15.5 % |
|  |  |  | A* | 10.5 % |
|  |  | x | Keszocze 2017 | 10.5 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +27.5 | [+25.4, +29.6] |
| speed | +4.3 | [+3.5, +5.1] |
| shape | +1.6 | [+1.1, +2.1] |
| health x speed | -2.3 | [-3.1, -1.4] |
| health x shape | +0.0 | [-0.5, +0.5] |
| speed x shape | +1.3 | [+0.9, +1.8] |
| health x speed x shape | -0.3 | [-0.7, +0.1] |

## V-hard-elfar-c4 (8 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 44.1 % |
| x | x |  | health + time, fixed shape | 36.0 % |
| x |  |  | Health-aware A* | 34.7 % |
| x |  | x | health + shape (no speed) | 33.9 % |
|  | x | x | Shiro 2022 | 26.6 % |
|  | x |  | time, fixed shape | 17.2 % |
|  |  |  | A* | 8.8 % |
|  |  | x | Keszocze 2017 | 8.8 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +21.9 | [+20.4, +23.4] |
| speed | +9.5 | [+8.6, +10.4] |
| shape | +4.2 | [+3.5, +4.8] |
| health x speed | -3.7 | [-4.5, -2.9] |
| health x shape | -0.5 | [-1.0, +0.0] |
| speed x shape | +4.6 | [+4.0, +5.1] |
| health x speed x shape | -0.1 | [-0.6, +0.4] |

