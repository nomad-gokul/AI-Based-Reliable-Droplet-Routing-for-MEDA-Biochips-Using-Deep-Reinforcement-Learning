# Experiment 189: several droplets on a 30 x 60 chip, both move models (2 x deadline, mean over settings)

| router | mean-health model | Elfar's model |
|---|---|---|
| Joint-on-time, CBS limit 5 | 97.8 % (+0.8 [-0.5, +2.0]) | 88.7 % (+4.2 [+2.0, +6.7]) |
| Joint planning (ours) | 97.0 % | 84.5 % |
| Sequential reshaping (ours) | 76.5 % (-20.5 [-24.2, -17.0]) | 66.8 % (-17.8 [-22.0, -13.7]) |
| Shiro 2022 (sequential) | 76.0 % (-21.0 [-25.0, -17.2]) | 31.8 % (-52.8 [-57.8, -47.5]) |
| Health-aware A* (sequential) | 55.5 % (-41.5 [-45.8, -37.2]) | 35.5 % (-49.0 [-54.0, -43.8]) |

Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.
