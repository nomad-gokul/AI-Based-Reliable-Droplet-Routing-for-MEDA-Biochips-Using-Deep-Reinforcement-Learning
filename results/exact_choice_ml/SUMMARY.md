# Experiment 72: exact on-time plan choice against the learned critic (ML, 8 dice, 1.5 T)

Tasks: 600; rebuilt joint plan equals Exp 42's on 600 of 600.

| method | pooled on time | vs joint plan (pts, 95 % CI) |
|---|---|---|
| Joint plan (Exp 13) | 53.1 % | +0.0 [+0.0, +0.0] |
| Learned plan critic, seed 0 | 56.9 % | +3.8 [+2.4, +5.1] |
| Learned plan critic, seed 1 | 56.6 % | +3.5 [+2.1, +4.9] |
| Learned plan critic, seed 2 | 56.9 % | +3.8 [+2.4, +5.2] |
| Simulation pick (40 runs per plan) | 57.4 % | +4.2 [+3.0, +5.5] |
| Best plan for these dice (bound) | 60.2 % | +7.1 [+5.8, +8.3] |
| Exact on-time choice (this experiment) | 57.2 % | +4.1 [+2.8, +5.4] |
