# Experiment 200: deadline sensitivity on the 30 x 60 chip and under Shiro et al.'s diagonal rule

Headline = mean on-time over the medium and hard settings at that slack; all = over all settings.

| board | slack | ours, headline | best other, headline | ours minus best other (95 % CI) | ours, all | best other, all |
|---|---|---|---|---|---|---|
| V-soft-30x60 | 1.25x | 53.5 % | Shiro 2022: 34.3 % | +19.2 [+15.8, +22.3] | 23.2 % | Shiro 2022: 17.9 % |
| V-soft-30x60 | 1.5x | 43.3 % | Health-aware A*: 30.7 % | +12.7 [+10.4, +15.1] | 36.6 % | Health-aware A*: 31.6 % |
| V-soft-30x60 | 2x | 46.3 % | Health-aware A*: 36.8 % | +9.5 [+6.3, +12.8] | 54.1 % | Health-aware A*: 51.2 % |
| V-soft-30x60 | 3x | 55.7 % | Health-aware A*: 43.3 % | +12.3 [+7.7, +17.0] | 71.8 % | Health-aware A*: 69.4 % |
| V-hard-30x60 | 1.25x | 18.6 % | Shiro 2022: 13.5 % | +5.1 [+3.8, +6.4] | 12.5 % | Shiro 2022: 9.1 % |
| V-hard-30x60 | 1.5x | 57.5 % | Shiro 2022: 49.1 % | +8.4 [+6.8, +10.0] | 37.4 % | Shiro 2022: 32.0 % |
| V-hard-30x60 | 2x | 32.1 % | Shiro 2022: 31.7 % | +0.4 [+0.1, +0.9] | 48.5 % | Shiro 2022: 47.9 % |
| V-hard-30x60 | 3x | 32.2 % | Keszocze 2017: 32.2 % | +0.0 [+0.0, +0.0] | 48.9 % | Shiro 2022: 48.9 % |
| V-soft-elfar-30x60 | 1.25x | 29.3 % | Shiro 2022: 14.3 % | +15.0 [+12.0, +18.2] | 17.0 % | Shiro 2022: 10.8 % |
| V-soft-elfar-30x60 | 1.5x | 48.0 % | Health-aware A*: 26.7 % | +21.3 [+16.0, +26.7] | 27.4 % | Health-aware A*: 21.9 % |
| V-soft-elfar-30x60 | 2x | 39.7 % | Health-aware A*: 20.7 % | +19.0 [+15.7, +22.3] | 41.5 % | Health-aware A*: 36.0 % |
| V-soft-elfar-30x60 | 3x | 58.5 % | Health-aware A*: 44.7 % | +13.8 [+10.8, +17.3] | 57.4 % | Health-aware A*: 53.9 % |
| V-hard-elfar-30x60 | 1.25x | 10.0 % | Health-aware A*: 6.3 % | +3.7 [+1.3, +6.0] | 3.9 % | Health-aware A*: 2.9 % |
| V-hard-elfar-30x60 | 1.5x | 26.1 % | Health-aware A*: 14.8 % | +11.3 [+9.5, +13.3] | 17.2 % | Health-aware A*: 9.7 % |
| V-hard-elfar-30x60 | 2x | 50.3 % | Shiro 2022: 33.1 % | +17.2 [+14.8, +19.8] | 43.6 % | Health-aware A*: 32.4 % |
| V-hard-elfar-30x60 | 3x | 42.8 % | Shiro 2022: 39.0 % | +3.8 [+2.3, +5.3] | 48.6 % | Shiro 2022: 44.0 % |
| V-soft-ds | 1.25x | 41.0 % | Shiro 2022: 28.2 % | +12.8 [+10.3, +15.2] | 24.7 % | Shiro 2022: 19.4 % |
| V-soft-ds | 1.5x | 47.9 % | Shiro 2022: 29.4 % | +18.4 [+15.8, +21.2] | 38.1 % | Shiro 2022: 31.1 % |
| V-soft-ds | 2x | 45.5 % | Shiro 2022: 22.8 % | +22.7 [+19.2, +26.5] | 54.1 % | Shiro 2022: 46.9 % |
| V-soft-ds | 3x | 50.7 % | Health-aware A*: 17.0 % | +33.7 [+28.0, +39.7] | 71.4 % | Shiro 2022: 61.9 % |
| V-hard-ds | 1.25x | 23.4 % | Shiro 2022: 18.9 % | +4.5 [+2.9, +6.1] | 16.5 % | Shiro 2022: 13.2 % |
| V-hard-ds | 1.5x | 47.3 % | Shiro 2022: 41.6 % | +5.7 [+4.4, +7.0] | 41.6 % | Shiro 2022: 36.6 % |
| V-hard-ds | 2x | 35.0 % | Shiro 2022: 34.3 % | +0.7 [+0.3, +1.2] | 53.3 % | Shiro 2022: 52.6 % |
| V-hard-ds | 3x | 35.3 % | Shiro 2022: 35.3 % | +0.0 [+0.0, +0.0] | 53.8 % | Shiro 2022: 53.8 % |
| V-soft-elfar-ds | 1.25x | 44.0 % | Shiro 2022: 24.7 % | +19.3 [+15.7, +23.3] | 20.9 % | Shiro 2022: 14.4 % |
| V-soft-elfar-ds | 1.5x | 49.0 % | Shiro 2022: 22.7 % | +26.3 [+22.5, +30.2] | 32.9 % | Shiro 2022: 24.6 % |
| V-soft-elfar-ds | 2x | 62.0 % | Health-aware A*: 26.8 % | +35.2 [+31.0, +39.3] | 47.2 % | Shiro 2022: 34.7 % |
| V-soft-elfar-ds | 3x | 35.3 % | Health-aware A*: 15.2 % | +20.2 [+17.0, +23.7] | 61.9 % | Health-aware A*: 53.0 % |
| V-hard-elfar-ds | 1.25x | 18.2 % | Shiro 2022: 10.8 % | +7.5 [+5.7, +9.3] | 11.3 % | Shiro 2022: 7.1 % |
| V-hard-elfar-ds | 1.5x | 41.7 % | Shiro 2022: 27.7 % | +14.0 [+12.1, +16.0] | 32.4 % | Shiro 2022: 21.9 % |
| V-hard-elfar-ds | 2x | 43.0 % | Shiro 2022: 35.5 % | +7.5 [+6.1, +8.8] | 51.3 % | Shiro 2022: 43.5 % |
| V-hard-elfar-ds | 3x | 35.2 % | Shiro 2022: 33.1 % | +2.2 [+1.4, +3.1] | 53.8 % | Shiro 2022: 51.2 % |
