# Experiment 204: several droplets on a 30 x 60 chip, frozen and fresh task sets (M-hard-r-30x60, 2 x deadline, mean over settings)

| router | frozen | fresh |
|---|---|---|
| Joint planning (ours) | 97.0 % | 98.0 % |
| Sequential reshaping (ours) | 76.5 % (-20.5 [-24.2, -17.0]) | 79.5 % (-18.5 [-22.0, -15.2]) |
| Shiro 2022 (sequential) | 76.0 % (-21.0 [-25.0, -17.2]) | 79.0 % (-19.0 [-22.5, -15.5]) |
| Health-aware A* (sequential) | 55.5 % (-41.5 [-45.8, -37.2]) | 58.8 % (-39.2 [-43.0, -35.5]) |

Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.
