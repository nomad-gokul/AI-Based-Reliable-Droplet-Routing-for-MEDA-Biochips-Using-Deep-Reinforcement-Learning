# Experiment 245: ours against Elfar et al.'s synthesis objective with morphing (min expected cycles)

| board | stand-in for Elfar et al. | ours | ours minus it (95 % CI) |
|---|---|---|---|
| V-soft | 37.6 % | 47.1 % | +9.6 [+7.1, +12.0] |
| V-hard | 46.2 % | 52.1 % | +5.8 [+4.5, +7.2] |
| V-soft-elfar | 36.6 % | 46.4 % | +9.9 [+7.4, +12.3] |
| V-hard-elfar | 25.9 % | 30.9 % | +5.0 [+3.3, +6.7] |
| V-soft-30x60 | 30.6 % | 43.3 % | +12.8 [+10.3, +15.3] |
| V-hard-30x60 | 45.5 % | 57.5 % | +12.0 [+10.2, +13.8] |
| V-soft-elfar-30x60 | 29.0 % | 48.0 % | +19.0 [+13.7, +24.7] |
| V-hard-elfar-30x60 | 18.5 % | 26.1 % | +7.6 [+5.9, +9.4] |
| V-soft-ds | 10.6 % | 47.9 % | +37.3 [+34.4, +40.3] |
| V-hard-ds | 18.9 % | 47.3 % | +28.4 [+26.6, +30.3] |
| V-soft-elfar-ds | 14.3 % | 49.0 % | +34.7 [+30.7, +38.7] |
| V-hard-elfar-ds | 19.4 % | 41.7 % | +22.3 [+20.3, +24.4] |
| V-soft-c4 | 38.7 % | 40.9 % | +2.2 [+1.2, +3.3] |
| V-hard-c4 | 64.2 % | 75.8 % | +11.6 [+10.1, +13.0] |
| V-soft-elfar-c4 | 40.6 % | 43.6 % | +3.0 [+1.7, +4.3] |
| V-hard-elfar-c4 | 33.9 % | 44.1 % | +10.2 [+8.5, +12.0] |
| V-soft-elfar-real | 13.3 % | 48.7 % | +35.3 [+31.5, +39.2] |
| V-hard-elfar-real | 13.1 % | 50.2 % | +37.0 [+35.0, +39.0] |
| V-soft-elfar-real-alt1 | 16.7 % | 48.7 % | +32.0 [+28.3, +35.8] |
| V-hard-elfar-real-alt1 | 13.4 % | 51.0 % | +37.7 [+35.7, +39.7] |

Chip life (share of jobs on time; bootstrap over 10 chips; chips where ours is ahead):

| track | stand-in | ours | ours minus it | chips ahead |
|---|---|---|---|---|
| L-elfar | 24.2 % | 27.1 % | +2.9 [+2.1, +3.9] | 10/10 |
| L-elfar-ds | 16.7 % | 32.0 % | +15.3 [+14.4, +16.2] | 10/10 |
| L-elfar-30x60 | 24.9 % | 31.5 % | +6.6 [+5.8, +7.6] | 10/10 |
| L-elfar-real | 16.6 % | 37.5 % | +20.9 [+19.8, +22.3] | 10/10 |

At looser deadlines (tiers from the five planners at that deadline):

| board | deadline | stand-in | ours | ours minus it (95 % CI) |
|---|---|---|---|---|
| V-soft-elfar | 2 T | 33.3 % | 40.5 % | +7.2 [+4.3, +10.0] |
| V-soft-elfar | 3 T | 48.3 % | 53.5 % | +5.2 [+2.5, +8.0] |
| V-hard-elfar | 2 T | 37.5 % | 38.8 % | +1.3 [+0.5, +2.3] |
| V-hard-elfar | 3 T | 34.9 % | 35.1 % | +0.2 [+0.0, +0.4] |
| V-soft-elfar-real | 2 T | 19.6 % | 42.9 % | +23.3 [+20.7, +26.2] |
| V-soft-elfar-real | 3 T | 40.3 % | 55.7 % | +15.3 [+12.3, +18.3] |
| V-hard-elfar-real | 2 T | 35.1 % | 50.4 % | +15.3 [+13.0, +17.7] |
| V-hard-elfar-real | 3 T | 51.2 % | 52.0 % | +0.8 [+0.2, +1.4] |
