# Experiment 173: a sensor that fails at job 150 (L-elfar-step, 10 chips x 1,000 jobs)

| router | whole life | jobs 1-150 | jobs 151-200 | jobs 201-250 | jobs 251-300 | jobs 301-400 | jobs 401-1000 |
|---|---|---|---|---|---|---|---|
| ours | 22.8 % | 97.4 % | 55.6 % | 41.2 % | 24.2 % | 15.5 % | 0.9 % |
| ours + self-calibration | 27.2 % | 97.6 % | 70.2 % | 63.6 % | 42.2 % | 26.0 % | 2.0 % |
| ours + self-calibration, window 500 | 28.0 % | 98.1 % | 79.0 % | 68.0 % | 44.0 % | 25.5 % | 2.0 % |
| health-aware A* | 19.9 % | 94.5 % | 52.2 % | 27.4 % | 15.0 % | 7.7 % | 0.4 % |
| ours, sensor always correct (L-elfar) | 27.1 % | 97.4 % | 80.4 % | 62.0 % | 39.0 % | 22.9 % | 1.9 % |

- ours + self-calibration minus ours, whole life: +4.5 [+3.8, +5.1], ahead on 10/10 chips
- ours + self-calibration, window 500 minus ours, whole life: +5.3 [+4.6, +6.1], ahead on 10/10 chips
