# Experiment 196: health x speed x shape ablation on a 30 x 60 chip (v1.0 rules)

## V-soft-30x60 (3 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 43.3 % |
| x | x |  | health + time, fixed shape | 33.4 % |
| x |  |  | Health-aware A* | 30.7 % |
| x |  | x | health + shape (no speed) | 30.6 % |
|  | x | x | Shiro 2022 | 27.3 % |
|  | x |  | time, fixed shape | 18.0 % |
|  |  |  | A* | 13.3 % |
|  |  | x | Keszocze 2017 | 13.3 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +16.5 | [+14.5, +18.5] |
| speed | +8.6 | [+7.3, +9.9] |
| shape | +4.8 | [+3.9, +5.7] |
| health x speed | -0.8 | [-1.8, +0.2] |
| health x shape | +0.1 | [-0.6, +0.8] |
| speed x shape | +4.8 | [+3.9, +5.7] |
| health x speed x shape | +0.2 | [-0.5, +0.9] |

## V-hard-30x60 (5 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 57.5 % |
|  | x | x | Shiro 2022 | 49.1 % |
| x |  | x | health + shape (no speed) | 45.5 % |
| x | x |  | health + time, fixed shape | 39.9 % |
| x |  |  | Health-aware A* | 38.1 % |
|  |  | x | Keszocze 2017 | 33.9 % |
|  | x |  | time, fixed shape | 30.0 % |
|  |  |  | A* | 27.8 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +10.1 | [+8.8, +11.3] |
| speed | +7.8 | [+6.8, +8.8] |
| shape | +12.6 | [+11.2, +14.0] |
| health x speed | -0.9 | [-1.6, -0.2] |
| health x shape | -0.1 | [-0.6, +0.5] |
| speed x shape | +5.8 | [+5.1, +6.6] |
| health x speed x shape | -0.7 | [-1.2, -0.2] |

## V-soft-elfar-30x60 (1 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 48.0 % |
| x | x |  | health + time, fixed shape | 29.0 % |
| x |  | x | health + shape (no speed) | 29.0 % |
| x |  |  | Health-aware A* | 26.7 % |
|  | x | x | Shiro 2022 | 14.0 % |
|  | x |  | time, fixed shape | 8.3 % |
|  |  |  | A* | 2.3 % |
|  |  | x | Keszocze 2017 | 2.3 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +26.4 | [+22.7, +30.5] |
| speed | +9.8 | [+7.6, +12.1] |
| shape | +6.8 | [+5.1, +8.5] |
| health x speed | +0.9 | [-1.3, +3.0] |
| health x shape | +3.9 | [+2.3, +5.5] |
| speed x shape | +5.6 | [+3.8, +7.3] |
| health x speed x shape | +2.8 | [+1.2, +4.3] |

## V-hard-elfar-30x60 (5 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 26.1 % |
| x |  | x | health + shape (no speed) | 18.5 % |
| x |  |  | Health-aware A* | 14.8 % |
| x | x |  | health + time, fixed shape | 14.7 % |
|  | x | x | Shiro 2022 | 12.9 % |
|  | x |  | time, fixed shape | 6.8 % |
|  |  | x | Keszocze 2017 | 5.5 % |
|  |  |  | A* | 4.3 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +11.1 | [+9.8, +12.5] |
| speed | +4.3 | [+3.6, +5.1] |
| shape | +5.6 | [+4.8, +6.5] |
| health x speed | -0.6 | [-1.3, +0.1] |
| health x shape | +1.9 | [+1.3, +2.6] |
| speed x shape | +3.1 | [+2.6, +3.7] |
| health x speed x shape | +0.7 | [+0.2, +1.2] |

