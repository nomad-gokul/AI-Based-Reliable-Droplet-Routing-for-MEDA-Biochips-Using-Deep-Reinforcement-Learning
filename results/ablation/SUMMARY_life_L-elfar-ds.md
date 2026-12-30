# Experiment 236: health x speed x shape ablation over chip life on L-elfar-ds (10 chips)

| health | speed | shape | router | jobs on time over chip life |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 32.0 % |
|  | x | x | Shiro 2022 | 25.2 % |
| x | x |  | health + time, fixed shape | 23.4 % |
| x |  | x | health + shape (no speed) | 16.7 % |
| x |  |  | Health-aware A* | 16.1 % |
|  | x |  | time, fixed shape | 12.2 % |
|  |  |  | A* | 2.8 % |
|  |  | x | Keszocze 2017 | 2.8 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI | chips > 0 |
|---|---|---|---|
| health | +11.3 | [+10.7, +12.1] | 10/10 |
| speed | +13.6 | [+12.9, +14.3] | 10/10 |
| shape | +5.6 | [+5.0, +6.0] | 10/10 |
| health x speed | -2.3 | [-2.8, -1.8] | 0/10 |
| health x shape | -0.9 | [-1.3, -0.6] | 0/10 |
| speed x shape | +5.3 | [+4.8, +5.7] | 10/10 |
| health x speed x shape | -1.2 | [-1.5, -1.0] | 0/10 |
