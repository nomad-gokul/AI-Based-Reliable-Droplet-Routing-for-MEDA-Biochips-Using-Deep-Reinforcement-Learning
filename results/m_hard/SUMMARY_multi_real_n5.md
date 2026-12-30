# Experiment 271: joint planning with a 5-node CBS limit on the realistic board (2 x deadline, mean over settings)

| router | mean-health model | Elfar model (Exp 222) |
|---|---|---|
| Joint planning (ours) | 99.5 % | 98.3 % |
| Joint planning, CBS limit 5 | 98.8 % (-0.8 [-1.8, +0.0]) | 98.2 % (+0.0 [-0.7, +0.8]) |
| Shiro 2022 (sequential) | 91.0 % (-8.5 [-11.2, -6.0]) | 74.2 % (-24.0 [-28.2, -20.0]) |
| Sequential reshaping (ours) | 90.2 % (-9.2 [-12.0, -6.5]) | 89.8 % (-8.5 [-11.5, -5.8]) |
| Health-aware A* (sequential) | 49.0 % (-50.5 [-55.2, -45.5]) | 45.0 % (-53.2 [-58.2, -48.5]) |

Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.
