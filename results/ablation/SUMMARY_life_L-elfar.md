# Experiment 236: health x speed x shape ablation over chip life on L-elfar (10 chips)

| health | speed | shape | router | jobs on time over chip life |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 27.1 % |
| x |  | x | health + shape (no speed) | 24.2 % |
| x |  |  | Health-aware A* | 23.4 % |
| x | x |  | health + time, fixed shape | 23.4 % |
|  | x | x | Shiro 2022 | 21.7 % |
|  | x |  | time, fixed shape | 17.0 % |
|  |  |  | A* | 10.8 % |
|  |  | x | Keszocze 2017 | 10.8 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI | chips > 0 |
|---|---|---|---|
| health | +9.5 | [+8.7, +10.5] | 10/10 |
| speed | +5.0 | [+4.4, +5.6] | 10/10 |
| shape | +2.3 | [+1.8, +2.7] | 10/10 |
| health x speed | -3.5 | [-4.0, -3.0] | 0/10 |
| health x shape | -0.1 | [-0.4, +0.2] | 4/10 |
| speed x shape | +1.9 | [+1.4, +2.3] | 10/10 |
| health x speed x shape | -0.4 | [-0.8, -0.0] | 2/10 |
