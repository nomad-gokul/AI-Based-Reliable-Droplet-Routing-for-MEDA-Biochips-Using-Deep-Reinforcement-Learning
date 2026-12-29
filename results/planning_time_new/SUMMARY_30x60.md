# Experiment 201: planning time per task (ms, one core; 10 tasks per blockage level, tasks with a route)

| board | ours median / p95 / max | Shiro 2022 median / p95 / max | health-aware A* median / p95 / max |
|---|---|---|---|
| V-soft (90 tasks) | 6.5 / 18.1 / 22.6 | 2.1 / 7.7 / 8.7 | 1.6 / 5.7 / 7.2 |
| V-soft-30x60 (90 tasks) | 10.7 / 44.5 / 65.0 | 4.4 / 25.0 / 30.5 | 3.3 / 13.4 / 23.4 |
| V-soft-ds (90 tasks) | 7.5 / 21.2 / 25.1 | 4.0 / 15.7 / 21.3 | 1.7 / 5.8 / 7.3 |
| V-hard (45 tasks) | 2.8 / 10.1 / 13.3 | 1.5 / 5.4 / 7.1 | 0.6 / 2.6 / 4.3 |
| V-hard-30x60 (43 tasks) | 5.5 / 22.8 / 24.2 | 2.6 / 13.3 / 25.7 | 1.4 / 6.6 / 6.9 |
| V-hard-ds (45 tasks) | 3.4 / 12.7 / 14.8 | 2.3 / 9.2 / 10.1 | 0.6 / 2.6 / 4.3 |
| V-soft-elfar-30x60 (90 tasks) | 27.4 / 100.0 / 190.0 | 9.3 / 55.7 / 81.0 | 7.1 / 30.7 / 57.3 |
| V-hard-elfar-30x60 (43 tasks) | 10.4 / 42.5 / 50.4 | 6.1 / 25.2 / 41.7 | 2.7 / 11.3 / 13.5 |
