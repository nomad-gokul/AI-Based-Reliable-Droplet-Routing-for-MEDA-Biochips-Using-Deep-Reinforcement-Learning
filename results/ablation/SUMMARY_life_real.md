# Experiment 236: health x speed x shape ablation over chip life on L-elfar-real (10 chips)

| health | speed | shape | router | jobs on time over chip life |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 37.5 % |
|  | x | x | Shiro 2022 | 27.4 % |
| x | x |  | health + time, fixed shape | 22.2 % |
| x |  | x | health + shape (no speed) | 16.6 % |
| x |  |  | Health-aware A* | 14.6 % |
|  | x |  | time, fixed shape | 10.7 % |
|  |  |  | A* | 2.3 % |
|  |  | x | Keszocze 2017 | 2.3 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI | chips > 0 |
|---|---|---|---|
| health | +12.1 | [+11.4, +12.8] | 10/10 |
| speed | +15.5 | [+14.7, +16.4] | 10/10 |
| shape | +8.5 | [+7.8, +9.3] | 10/10 |
| health x speed | -1.2 | [-1.6, -0.8] | 1/10 |
| health x shape | +0.1 | [-0.3, +0.6] | 5/10 |
| speed x shape | +7.5 | [+6.9, +8.2] | 10/10 |
| health x speed x shape | -0.8 | [-1.2, -0.5] | 0/10 |
