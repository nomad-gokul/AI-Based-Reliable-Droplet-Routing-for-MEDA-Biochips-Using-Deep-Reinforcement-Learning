# Experiment 232: realistic-board ablation on fresh task sets (v1.0 rules)

## V-soft-elfar-real-alt1 (2 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 48.7 % |
| x | x |  | health + time, fixed shape | 32.3 % |
| x |  | x | health + shape (no speed) | 16.7 % |
| x |  |  | Health-aware A* | 16.2 % |
|  | x | x | Shiro 2022 | 13.8 % |
|  | x |  | time, fixed shape | 6.3 % |
|  |  |  | A* | 0.7 % |
|  |  | x | Keszocze 2017 | 0.7 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +23.1 | [+20.8, +25.4] |
| speed | +16.8 | [+15.0, +18.6] |
| shape | +6.1 | [+5.0, +7.2] |
| health x speed | +7.3 | [+5.5, +9.0] |
| health x shape | +2.3 | [+1.3, +3.4] |
| speed x shape | +5.8 | [+4.8, +7.0] |
| health x speed x shape | +2.1 | [+1.1, +3.1] |

## V-hard-elfar-real-alt1 (8 medium + hard settings)

| health | speed | shape | router | headline on-time |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 51.0 % |
|  | x | x | Shiro 2022 | 30.6 % |
| x | x |  | health + time, fixed shape | 28.4 % |
| x |  | x | health + shape (no speed) | 13.4 % |
| x |  |  | Health-aware A* | 12.0 % |
|  | x |  | time, fixed shape | 6.2 % |
|  |  |  | A* | 1.7 % |
|  |  | x | Keszocze 2017 | 1.7 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI |
|---|---|---|
| health | +16.2 | [+15.2, +17.1] |
| speed | +21.9 | [+20.9, +23.0] |
| shape | +12.1 | [+11.4, +12.8] |
| health x speed | +5.2 | [+4.3, +6.0] |
| health x shape | -0.1 | [-0.7, +0.5] |
| speed x shape | +11.4 | [+10.7, +12.1] |
| health x speed x shape | -0.8 | [-1.4, -0.1] |

