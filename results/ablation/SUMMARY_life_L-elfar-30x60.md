# Experiment 236: health x speed x shape ablation over chip life on L-elfar-30x60 (10 chips)

| health | speed | shape | router | jobs on time over chip life |
|---|---|---|---|---|
| x | x | x | Health- and velocity-aware reshaping (ours) | 31.5 % |
| x |  | x | health + shape (no speed) | 24.9 % |
| x |  |  | Health-aware A* | 22.9 % |
| x | x |  | health + time, fixed shape | 22.5 % |
|  | x | x | Shiro 2022 | 21.3 % |
|  | x |  | time, fixed shape | 14.0 % |
|  |  |  | A* | 10.1 % |
|  |  | x | Keszocze 2017 | 10.1 % |

| effect (points, 2^3 contrast / 4) | estimate | 95 % CI | chips > 0 |
|---|---|---|---|
| health | +11.5 | [+10.8, +12.2] | 10/10 |
| speed | +5.3 | [+5.0, +5.7] | 10/10 |
| shape | +4.6 | [+4.0, +5.2] | 10/10 |
| health x speed | -2.2 | [-2.7, -1.6] | 0/10 |
| health x shape | +0.9 | [+0.5, +1.3] | 9/10 |
| speed x shape | +3.6 | [+3.1, +4.0] | 10/10 |
| health x speed x shape | -0.1 | [-0.3, +0.2] | 5/10 |
