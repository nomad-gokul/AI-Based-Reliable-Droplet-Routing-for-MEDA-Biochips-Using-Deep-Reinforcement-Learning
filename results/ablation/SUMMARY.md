# Experiment 35: health x speed x shape ablation (2:1 shapes, v1.0 rules)

## V-soft (3 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 47.1 % |
| x | x |  | health + time, fixed shape | 43.6 % |
| x |  |  | Health-aware A* | 37.6 % |
| x |  | x | health + shape (no speed) | 37.6 % |
|  | x | x | Shiro 2022 | 32.9 % |
|  | x |  | time, fixed shape | 27.2 % |
|  |  |  | A* | 21.2 % |
|  |  | x | Keszocze 2017 | 21.2 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +15.8 | [+13.6, +18.0] |
| speed | +8.3 | [+6.8, +9.8] |
| shape | +2.3 | [+1.6, +3.1] |
| health x speed | -0.5 | [-1.8, +0.7] |
| health x shape | -0.5 | [-1.1, -0.0] |
| speed x shape | +2.3 | [+1.6, +3.1] |
| health x speed x shape | -0.5 | [-1.1, +0.0] |

## V-hard (6 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 52.1 % |
|  | x | x | Shiro 2022 | 48.1 % |
| x |  | x | health + shape (no speed) | 46.2 % |
| x | x |  | health + time, fixed shape | 40.6 % |
| x |  |  | Health-aware A* | 38.2 % |
|  |  | x | Keszocze 2017 | 37.9 % |
|  | x |  | time, fixed shape | 35.9 % |
|  |  |  | A* | 31.1 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +6.0 | [+5.0, +7.0] |
| speed | +5.8 | [+5.0, +6.7] |
| shape | +9.6 | [+8.4, +10.9] |
| health x speed | -1.7 | [-2.3, -1.0] |
| health x shape | +0.1 | [-0.3, +0.6] |
| speed x shape | +2.2 | [+1.7, +2.7] |
| health x speed x shape | -0.5 | [-0.9, -0.2] |

## V-soft-elfar (3 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 46.4 % |
| x | x |  | health + time, fixed shape | 39.8 % |
| x |  |  | Health-aware A* | 37.2 % |
| x |  | x | health + shape (no speed) | 36.6 % |
|  | x | x | Shiro 2022 | 25.4 % |
|  | x |  | time, fixed shape | 16.1 % |
|  |  |  | A* | 6.7 % |
|  |  | x | Keszocze 2017 | 6.7 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +26.3 | [+24.0, +28.7] |
| speed | +10.2 | [+8.7, +11.6] |
| shape | +3.8 | [+2.9, +4.8] |
| health x speed | -3.9 | [-5.3, -2.6] |
| health x shape | -0.8 | [-1.6, -0.1] |
| speed x shape | +4.2 | [+3.4, +5.0] |
| health x speed x shape | -0.5 | [-1.2, +0.2] |

## V-hard-elfar (5 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 30.9 % |
| x |  | x | health + shape (no speed) | 25.9 % |
| x | x |  | health + time, fixed shape | 22.9 % |
| x |  |  | Health-aware A* | 21.9 % |
|  | x | x | Shiro 2022 | 19.5 % |
|  | x |  | time, fixed shape | 12.5 % |
|  |  | x | Keszocze 2017 | 8.7 % |
|  |  |  | A* | 7.1 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +13.4 | [+11.9, +14.8] |
| speed | +5.5 | [+4.6, +6.4] |
| shape | +5.1 | [+4.2, +6.1] |
| health x speed | -2.5 | [-3.4, -1.7] |
| health x shape | +0.8 | [+0.2, +1.5] |
| speed x shape | +2.3 | [+1.8, +2.9] |
| health x speed x shape | -0.3 | [-0.8, +0.2] |

