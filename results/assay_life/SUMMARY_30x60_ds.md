# Experiment 193: bioassays on a 30 x 60 chip with Shiro et al.'s diagonal rule (runs before the first late run)

| assay | chip | ours | health-aware A* | Shiro 2022 | A* | ours minus the next best (runs, 95 % CI over chips) | successful runs, ours / next best |
|---|---|---|---|---|---|---|---|
| A-pcr | 30 x 60, diagonal max(h, w) | 19.2 | 13.4 | 13.1 | 6.8 | +5.8 [+4.9, +6.5] vs health-aware A*, ahead on 20/20 | 19.6 / 13.8 |
| A-pcr | 30 x 60, diagonal h + w | 21.6 | 7.7 | 10.2 | 0.0 | +11.4 [+10.8, +12.0] vs Shiro 2022, ahead on 20/20 | 22.1 / 10.2 |
| A-invitro | 30 x 60, diagonal max(h, w) | 5.0 | 3.8 | 3.0 | 2.0 | +1.2 [+1.1, +1.4] vs health-aware A*, ahead on 20/20 | 5.0 / 3.8 |
| A-invitro | 30 x 60, diagonal h + w | 6.0 | 2.0 | 3.0 | 0.0 | +3.0 [+3.0, +3.0] vs Shiro 2022, ahead on 20/20 | 6.0 / 3.0 |
| A-protein | 30 x 60, diagonal max(h, w) | 2.9 | 2.0 | 2.0 | 1.0 | +0.8 [+0.7, +1.0] vs health-aware A*, ahead on 17/20 | 2.9 / 2.0 |
| A-protein | 30 x 60, diagonal h + w | 3.0 | 1.0 | 2.0 | 0.0 | +1.0 [+1.0, +1.0] vs Shiro 2022, ahead on 20/20 | 3.0 / 2.0 |
