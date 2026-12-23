# Experiment 32: tier rule, best router vs median router

| track | rule | easy | medium | hard | stress | excluded | mean spread of easy settings (pts) |
|---|---|---|---|---|---|---|---|
| B | best | 3 | 7 | 5 | 6 | 6 | 10.1 |
| B | median | 2 | 5 | 6 | 7 | 7 | 3.5 |
| R | best | 8 | 4 | 2 | 3 | 0 | 32.0 |
| R | median | 2 | 7 | 3 | 3 | 2 | 4.8 |
| M | best | 6 | 3 | 3 | 4 | 0 | 17.9 |
| M | median | 3 | 5 | 3 | 5 | 0 | 9.0 |
| ML | best | 5 | 1 | 0 | 0 | 0 | 33.2 |
| ML | median | 1 | 4 | 1 | 0 | 0 | 12.0 |

Settings whose tier changes (best -> median), with best / median / worst on-time:

- B hard_worn_b0.30: medium -> hard (66 / 37 / 9 %)
- B hard_worn_b0.40: medium -> hard (42 / 24 / 6 %)
- B soft_b0.30: easy -> medium (86 / 74 / 63 %)
- B soft_b0.60: hard -> stress (10 / 7 / 4 %)
- B soft_worn_b0.20: medium -> hard (55 / 39 / 23 %)
- B soft_worn_b0.40: hard -> stress (13 / 8 / 4 %)
- B soft_worn_b0.80: stress -> excluded (0 / 0 / 0 %)
- R hard_b0.02: easy -> medium (95 / 83 / 76 %)
- R hard_b0.04: easy -> medium (91 / 70 / 59 %)
- R hard_b0.06: easy -> medium (93 / 67 / 53 %)
- R hard_b0.08: easy -> medium (90 / 54 / 32 %)
- R hard_b0.10: easy -> medium (89 / 46 / 21 %)
- R hard_b0.12: medium -> hard (78 / 39 / 15 %)
- R hard_b0.15: medium -> hard (56 / 24 / 5 %)
- R hard_b0.20: hard -> excluded (20 / 9 / 2 %)
- R soft_b0.30: easy -> medium (92 / 75 / 63 %)
- R soft_b0.50: medium -> hard (45 / 18 / 9 %)
- R soft_b0.60: hard -> stress (24 / 8 / 4 %)
- R soft_b0.90: stress -> excluded (0 / 0 / 0 %)
- M k2_b0.30: easy -> medium (96 / 82 / 77 %)
- M k2_b0.50: medium -> hard (42 / 33 / 24 %)
- M k3_b0.20: easy -> medium (100 / 78 / 74 %)
- M k3_b0.30: easy -> medium (94 / 65 / 57 %)
- M k3_b0.60: hard -> stress (14 / 6 / 0 %)
- ML k3_s40_b0.30: easy -> medium (98 / 80 / 71 %)
- ML k3_s40_b0.40: easy -> medium (86 / 54 / 47 %)
- ML k4_s30_b0.20: easy -> medium (98 / 64 / 61 %)
- ML k4_s30_b0.30: easy -> medium (91 / 48 / 40 %)
- ML k4_s30_b0.40: medium -> hard (74 / 32 / 25 %)

'Easy' settings (best rule) where routers still differ by >= 20 pts: 12 of 22: B soft_b0.30 (23), R hard_b0.04 (32), R hard_b0.06 (40), R hard_b0.08 (59), R hard_b0.10 (68), R soft_b0.30 (29), M k3_b0.20 (25), M k3_b0.30 (37), ML k3_s40_b0.30 (27), ML k3_s40_b0.40 (39), ML k4_s30_b0.20 (37), ML k4_s30_b0.30 (51)
