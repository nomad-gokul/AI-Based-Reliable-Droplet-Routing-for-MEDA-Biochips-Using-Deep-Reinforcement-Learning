# Experiment 134: chip life over 3,000 jobs (10 chips)

| track | jobs | hv-reshaping | health-astar | shiro2022 | astar |
|---|---|---|---|---|---|
| L-simple | 1-1000 | 48.7 % | 38.9 % (+9.8 [+8.9, +10.8], 10/10) | 36.4 % (+12.3 [+11.0, +13.5], 10/10) | 20.6 % (+28.2 [+25.6, +30.6], 10/10) |
| L-simple | 1001-2000 | 23.0 % | 16.9 % (+6.2 [+5.0, +7.4], 10/10) | 13.8 % (+9.2 [+7.5, +11.1], 10/10) | 6.3 % (+16.7 [+13.7, +20.2], 10/10) |
| L-simple | 2001-3000 | 20.6 % | 14.7 % (+5.9 [+5.0, +6.9], 10/10) | 12.1 % (+8.4 [+7.0, +10.1], 10/10) | 5.5 % (+15.1 [+12.3, +18.3], 10/10) |
| L-simple | first block equals the base track | True | | | |
| L-simple | successful jobs in 3,000 (mean index of the last success) | 923 jobs, last at 2996 | 704 jobs, last at 2988 (ours x 1.33, range 1.22-1.54) | 624 jobs, last at 2993 (ours x 1.48, range 1.39-1.56) | 324 jobs, last at 2980 (ours x 3.04, range 2.15-4.10) |
| L-elfar | 1-1000 | 27.1 % | 23.4 % (+3.7 [+2.9, +4.5], 10/10) | 21.7 % (+5.5 [+4.7, +6.2], 10/10) | 10.8 % (+16.3 [+14.9, +17.9], 10/10) |
| L-elfar | 1001-2000 | 0.0 % | 0.0 % (+0.0 [+0.0, +0.0], 0/10) | 0.0 % (+0.0 [+0.0, +0.0], 0/10) | 0.0 % (+0.0 [+0.0, +0.0], 0/10) |
| L-elfar | 2001-3000 | 0.0 % | 0.0 % (+0.0 [+0.0, +0.0], 0/10) | 0.0 % (+0.0 [+0.0, +0.0], 0/10) | 0.0 % (+0.0 [+0.0, +0.0], 0/10) |
| L-elfar | first block equals the base track | True | | | |
| L-elfar | successful jobs in 3,000 (mean index of the last success) | 271 jobs, last at 694 | 234 jobs, last at 611 (ours x 1.16, range 1.05-1.26) | 217 jobs, last at 648 (ours x 1.25, range 1.18-1.37) | 108 jobs, last at 325 (ours x 2.56, range 1.93-3.39) |
