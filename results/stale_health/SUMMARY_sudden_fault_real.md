# Experiment 229: a sensor that fails at job 150 on the realistic track (L-elfar-real-step, 10 chips x 1,000 jobs)

| router | whole life | jobs 1-150 | jobs 151-200 | jobs 201-250 | jobs 251-300 | jobs 301-400 | jobs 401-1000 |
|---|---|---|---|---|---|---|---|
| ours | 35.6 % | 99.7 % | 97.0 % | 92.2 % | 79.8 % | 51.2 % | 3.5 % |
| ours + self-calibration | 37.3 % | 99.7 % | 97.0 % | 92.4 % | 79.4 % | 56.0 % | 5.5 % |
| ours + self-calibration, window 500 | 37.3 % | 99.7 % | 97.4 % | 93.0 % | 78.4 % | 53.2 % | 6.0 % |
| health-aware A* | 17.8 % | 71.1 % | 54.6 % | 35.6 % | 24.0 % | 10.8 % | 0.6 % |
| ours, sensor always correct (L-elfar-real) | 37.5 % | 99.7 % | 97.2 % | 92.6 % | 79.8 % | 55.2 % | 5.9 % |

- ours + self-calibration minus ours, whole life: +1.7 [+1.2, +2.2], ahead on 10/10 chips
- ours + self-calibration, window 500 minus ours, whole life: +1.7 [+1.4, +2.0], ahead on 10/10 chips
