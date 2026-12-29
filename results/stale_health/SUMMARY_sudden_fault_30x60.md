# Experiment 199: a sensor that fails at job 150 on the 30 x 60 chip (L-elfar-30x60-step, 10 chips x 1,000 jobs)

| router | whole life | jobs 1-150 | jobs 151-200 | jobs 201-250 | jobs 251-300 | jobs 301-400 | jobs 401-1000 |
|---|---|---|---|---|---|---|---|
| ours | 26.4 % | 98.3 % | 72.2 % | 57.8 % | 41.4 % | 21.4 % | 1.6 % |
| ours + self-calibration | 31.6 % | 97.9 % | 84.0 % | 78.6 % | 61.0 % | 36.1 % | 3.5 % |
| ours + self-calibration, window 500 | 31.8 % | 98.2 % | 87.0 % | 79.6 % | 64.0 % | 35.1 % | 3.4 % |
| health-aware A* | 19.1 % | 93.1 % | 50.8 % | 25.6 % | 12.2 % | 5.5 % | 0.2 % |
| ours, sensor always correct (L-elfar-30x60) | 31.5 % | 98.3 % | 88.4 % | 77.6 % | 61.4 % | 34.6 % | 3.2 % |

- ours + self-calibration minus ours, whole life: +5.2 [+4.4, +6.0], ahead on 10/10 chips
- ours + self-calibration, window 500 minus ours, whole life: +5.4 [+4.7, +6.2], ahead on 10/10 chips
