# Experiment 197: health x speed x shape ablation under Shiro et al.'s diagonal rule (v1.0 rules)

## V-soft-ds (3 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 47.9 % |
| x | x |  | health + time, fixed shape | 32.0 % |
|  | x | x | Shiro 2022 | 29.4 % |
|  | x |  | time, fixed shape | 18.8 % |
| x |  | x | health + shape (no speed) | 10.6 % |
| x |  |  | Health-aware A* | 10.1 % |
|  |  |  | A* | 5.4 % |
|  |  | x | Keszocze 2017 | 5.4 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +10.4 | [+9.0, +11.8] |
| speed | +24.1 | [+22.2, +26.0] |
| shape | +6.8 | [+5.7, +7.8] |
| health x speed | +5.5 | [+4.2, +6.9] |
| health x shape | +1.4 | [+0.6, +2.2] |
| speed x shape | +6.5 | [+5.5, +7.6] |
| health x speed x shape | +1.2 | [+0.4, +2.0] |

## V-hard-ds (7 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 47.3 % |
|  | x | x | Shiro 2022 | 41.6 % |
| x | x |  | health + time, fixed shape | 30.4 % |
|  | x |  | time, fixed shape | 25.0 % |
| x |  | x | health + shape (no speed) | 18.9 % |
|  |  | x | Keszocze 2017 | 14.8 % |
| x |  |  | Health-aware A* | 14.1 % |
|  |  |  | A* | 10.9 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +4.6 | [+3.8, +5.4] |
| speed | +21.4 | [+20.1, +22.7] |
| shape | +10.5 | [+9.5, +11.5] |
| health x speed | +0.9 | [+0.2, +1.7] |
| health x shape | +0.3 | [-0.2, +0.7] |
| speed x shape | +6.2 | [+5.5, +6.9] |
| health x speed x shape | -0.1 | [-0.5, +0.3] |

## V-soft-elfar-ds (2 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 49.0 % |
| x | x |  | health + time, fixed shape | 36.2 % |
|  | x | x | Shiro 2022 | 22.7 % |
| x |  | x | health + shape (no speed) | 14.3 % |
| x |  |  | Health-aware A* | 13.5 % |
|  | x |  | time, fixed shape | 7.8 % |
|  |  |  | A* | 0.7 % |
|  |  | x | Keszocze 2017 | 0.7 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +20.3 | [+18.1, +22.5] |
| speed | +21.6 | [+19.5, +23.8] |
| shape | +7.1 | [+5.8, +8.5] |
| health x speed | +7.0 | [+5.2, +8.9] |
| health x shape | -0.3 | [-1.4, +0.7] |
| speed x shape | +6.7 | [+5.4, +8.0] |
| health x speed x shape | -0.7 | [-1.8, +0.3] |

## V-hard-elfar-ds (6 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 41.7 % |
| x | x |  | health + time, fixed shape | 27.8 % |
|  | x | x | Shiro 2022 | 27.7 % |
| x |  | x | health + shape (no speed) | 19.4 % |
| x |  |  | Health-aware A* | 14.7 % |
|  | x |  | time, fixed shape | 10.8 % |
|  |  | x | Keszocze 2017 | 3.9 % |
|  |  |  | A* | 3.0 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +14.6 | [+13.4, +15.7] |
| speed | +16.8 | [+15.7, +17.9] |
| shape | +9.1 | [+8.1, +10.0] |
| health x speed | +1.0 | [-0.1, +1.9] |
| health x shape | +0.2 | [-0.5, +0.9] |
| speed x shape | +6.3 | [+5.6, +7.0] |
| health x speed x shape | -1.7 | [-2.3, -1.1] |

