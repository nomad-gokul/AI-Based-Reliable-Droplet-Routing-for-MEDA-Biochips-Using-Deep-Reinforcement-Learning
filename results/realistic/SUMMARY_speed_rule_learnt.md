# Experiment 300: the speed rule learnt on the chip (headline on time, 1.5 x)

| board | real rule | ours, right rule | ours, v1.0 rule | ours, learnt | learnt minus right | best published | learnt minus it |
|---|---|---|---|---|---|---|---|
| soft | v1.0 | 48.7 % | (same) | 48.7 % | +0.0 [+0.0, +0.0] | Health-aware A* 13.5 % | +35.2 [+31.3, +39.0] |
| soft | +2 steps | 46.2 % | 43.0 % | 46.5 % | +0.3 [+0.0, +0.8] | Health-aware A* 22.7 % | +23.8 [+20.3, +27.5] |
| soft | +6 steps | 39.3 % | 27.2 % | 39.3 % | +0.0 [+0.0, +0.0] | Health-aware A* 28.2 % | +11.2 [+8.0, +14.5] |
| soft | -1 step | 42.4 % | 42.0 % | 42.4 % | +0.0 [+0.0, +0.0] | Shiro 2022 8.6 % | +33.9 [+31.0, +36.7] |
| hard | v1.0 | 50.2 % | (same) | 50.2 % | +0.0 [+0.0, +0.0] | Shiro 2022 30.1 % | +20.0 [+18.2, +22.0] |
| hard | +2 steps | 40.8 % | 37.5 % | 40.6 % | -0.3 [-0.5, +0.0] | Health-aware A* 20.1 % | +20.5 [+18.7, +22.3] |
| hard | +6 steps | 32.6 % | 19.5 % | 32.6 % | +0.0 [-0.2, +0.2] | Health-aware A* 24.0 % | +8.6 [+7.0, +10.2] |
| hard | -1 step | 58.5 % | 57.8 % | 58.5 % | +0.0 [+0.0, +0.0] | Shiro 2022 30.8 % | +27.7 [+25.9, +29.7] |

| chip life | ours, right rule | ours, learnt | learnt minus right | health-aware A* | learnt minus it |
|---|---|---|---|---|---|
| L-elfar-real-o6 | 10.8 % | 10.7 % | -0.1 [-0.2, +0.0] | 9.4 % | +1.3 [+0.8, +1.8] |
| L-elfar-real-s1 | 59.5 % | 59.8 % | +0.3 [-0.2, +0.7] | 13.8 % | +46.0 [+43.5, +48.7] |
