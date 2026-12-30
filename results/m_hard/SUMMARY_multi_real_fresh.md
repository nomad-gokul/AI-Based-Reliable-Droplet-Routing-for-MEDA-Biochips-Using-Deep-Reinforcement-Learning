# Experiment 242: several droplets on the realistic board, frozen and fresh task sets (2 x deadline, mean over settings)

| router | frozen set (Exp 222) | fresh set |
|---|---|---|
| Joint planning (ours) | 98.3 % | 98.5 % |
| Sequential reshaping (ours) | 89.8 % (-8.5 [-11.5, -5.8]) | 87.5 % (-11.0 [-14.0, -8.0]) |
| Shiro 2022 (sequential) | 74.2 % (-24.0 [-28.2, -20.0]) | 75.0 % (-23.5 [-27.7, -19.2]) |
| Health-aware A* (sequential) | 45.0 % (-53.2 [-58.2, -48.5]) | 47.0 % (-51.5 [-56.2, -46.7]) |

Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.
