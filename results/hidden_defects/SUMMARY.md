# Experiment 18 summary (on-time = job delivered within 1.5x its shortest time)

## h0.00

| method | chips | on-time | first 25% of jobs | last 25% | vs counts (95% CI) | flagged | correct | defects on used cells |
|---|---|---|---|---|---|---|---|---|
| oracle | 8 | 68.6% | 99.6% | 26.6% | -0.4 pts (-1.8, +1.0) | 0.0 | 0.0 | 0.0 |
| elfar | 8 | 41.1% | 97.4% | 1.1% | -27.9 pts (-29.6, -26.1) | 0.0 | 0.0 | 0.0 |
| counts | 8 | 69.0% | 99.2% | 26.2% |  | 0.0 | 0.0 | 0.0 |
| blacklist | 8 | 68.9% | 99.2% | 26.4% | -0.1 pts (-0.3, +0.0) | 0.4 | 0.0 | 0.0 |
| ours | 8 | 68.0% | 98.9% | 24.0% | -1.1 pts (-2.8, +0.5) | 0.9 | 0.0 | 0.0 |

## h0.02_c1

| method | chips | on-time | first 25% of jobs | last 25% | vs counts (95% CI) | flagged | correct | defects on used cells |
|---|---|---|---|---|---|---|---|---|
| oracle | 8 | 63.2% | 98.6% | 18.5% | +1.3 pts (+0.1, +2.6) | 0.0 | 0.0 | 14.4 |
| elfar | 8 | 36.9% | 92.5% | 0.6% | -25.0 pts (-26.9, -23.4) | 0.0 | 0.0 | 18.0 |
| counts | 8 | 61.9% | 98.6% | 18.6% |  | 0.0 | 0.0 | 14.8 |
| blacklist | 8 | 61.7% | 98.1% | 18.6% | -0.2 pts (-1.7, +1.1) | 4.2 | 2.1 | 14.6 |
| ours | 8 | 62.0% | 97.6% | 18.6% | +0.1 pts (-0.7, +0.9) | 11.0 | 8.5 | 14.5 |

## h0.05_c1

| method | chips | on-time | first 25% of jobs | last 25% | vs counts (95% CI) | flagged | correct | defects on used cells |
|---|---|---|---|---|---|---|---|---|
| oracle | 8 | 55.1% | 97.1% | 12.5% | +4.0 pts (+2.8, +5.3) | 0.0 | 0.0 | 38.2 |
| elfar | 8 | 30.9% | 84.0% | 0.4% | -20.2 pts (-21.7, -18.8) | 0.0 | 0.0 | 45.0 |
| counts | 8 | 51.1% | 92.4% | 10.6% |  | 0.0 | 0.0 | 38.8 |
| blacklist | 8 | 51.2% | 91.6% | 11.5% | +0.1 pts (-1.3, +1.6) | 19.5 | 8.6 | 39.8 |
| ours | 8 | 53.5% | 94.1% | 12.1% | +2.3 pts (+1.2, +3.4) | 29.8 | 21.9 | 38.9 |

## h0.05_c1_f5e-5

| method | chips | on-time | first 25% of jobs | last 25% | vs counts (95% CI) | flagged | correct | defects on used cells |
|---|---|---|---|---|---|---|---|---|
| oracle | 16 | 52.6% | 96.7% | 9.1% | +3.8 pts (+2.8, +4.9) | 0.0 | 0.0 | 37.1 |
| elfar | 16 | 28.9% | 83.1% | 0.2% | -19.9 pts (-21.4, -18.5) | 0.0 | 0.0 | 45.0 |
| counts | 16 | 48.8% | 91.5% | 8.5% |  | 0.0 | 0.0 | 38.1 |
| blacklist | 16 | 48.7% | 91.9% | 7.9% | -0.1 pts (-1.4, +1.3) | 30.0 | 9.8 | 38.9 |
| ours | 16 | 49.1% | 94.0% | 8.2% | +0.3 pts (-0.6, +1.2) | 32.0 | 20.1 | 37.2 |

## h0.05_c1_prior0.01

| method | chips | on-time | first 25% of jobs | last 25% | vs counts (95% CI) | flagged | correct | defects on used cells |
|---|---|---|---|---|---|---|---|---|
| ours | 8 | 53.8% | 94.0% | 12.4% |  | 29.1 | 21.1 | 39.8 |

## h0.05_c1_prior0.20

| method | chips | on-time | first 25% of jobs | last 25% | vs counts (95% CI) | flagged | correct | defects on used cells |
|---|---|---|---|---|---|---|---|---|
| ours | 8 | 50.8% | 92.6% | 11.0% |  | 32.9 | 23.1 | 36.8 |

## h0.05_c2

| method | chips | on-time | first 25% of jobs | last 25% | vs counts (95% CI) | flagged | correct | defects on used cells |
|---|---|---|---|---|---|---|---|---|
| oracle | 8 | 55.4% | 96.4% | 12.3% | +7.4 pts (+6.0, +8.9) | 0.0 | 0.0 | 39.2 |
| elfar | 8 | 29.8% | 79.5% | 0.0% | -18.2 pts (-20.4, -15.7) | 0.0 | 0.0 | 44.4 |
| counts | 8 | 48.1% | 84.2% | 10.9% |  | 0.0 | 0.0 | 41.2 |
| blacklist | 8 | 51.0% | 90.0% | 11.2% | +2.9 pts (+2.2, +3.6) | 31.0 | 20.2 | 42.0 |
| ours | 8 | 54.5% | 92.6% | 13.8% | +6.5 pts (+5.0, +7.8) | 33.9 | 28.2 | 41.1 |

## h0.05_c2_f5e-5

| method | chips | on-time | first 25% of jobs | last 25% | vs counts (95% CI) | flagged | correct | defects on used cells |
|---|---|---|---|---|---|---|---|---|
| oracle | 12 | 52.7% | 95.9% | 8.8% | +7.1 pts (+5.7, +8.3) | 0.0 | 0.0 | 38.1 |
| elfar | 12 | 28.1% | 77.6% | 0.2% | -17.6 pts (-18.9, -16.2) | 0.0 | 0.0 | 45.2 |
| counts | 12 | 45.6% | 85.0% | 7.6% |  | 0.0 | 0.0 | 40.4 |
| blacklist | 12 | 46.8% | 88.2% | 5.4% | +1.2 pts (-0.1, +2.3) | 45.3 | 23.0 | 42.4 |
| ours | 12 | 50.7% | 93.0% | 9.0% | +5.1 pts (+3.8, +6.3) | 38.8 | 28.9 | 40.8 |

## h0.10_c1

| method | chips | on-time | first 25% of jobs | last 25% | vs counts (95% CI) | flagged | correct | defects on used cells |
|---|---|---|---|---|---|---|---|---|
| oracle | 8 | 43.9% | 90.5% | 4.9% | +8.7 pts (+7.2, +9.9) | 0.0 | 0.0 | 76.9 |
| elfar | 8 | 22.4% | 67.5% | 0.2% | -12.8 pts (-14.9, -10.8) | 0.0 | 0.0 | 90.0 |
| counts | 8 | 35.2% | 76.1% | 5.4% |  | 0.0 | 0.0 | 77.9 |
| blacklist | 8 | 35.3% | 77.6% | 2.9% | +0.1 pts (-2.7, +2.4) | 65.5 | 29.1 | 83.5 |
| ours | 8 | 38.9% | 83.6% | 4.5% | +3.7 pts (+2.0, +5.2) | 62.2 | 46.1 | 81.0 |

## h0.10_c2

| method | chips | on-time | first 25% of jobs | last 25% | vs counts (95% CI) | flagged | correct | defects on used cells |
|---|---|---|---|---|---|---|---|---|
| oracle | 8 | 44.2% | 89.0% | 6.8% | +9.3 pts (+7.7, +10.9) | 0.0 | 0.0 | 71.2 |
| elfar | 8 | 21.0% | 63.1% | 0.5% | -13.8 pts (-15.7, -12.4) | 0.0 | 0.0 | 89.2 |
| counts | 8 | 34.9% | 69.8% | 5.1% |  | 0.0 | 0.0 | 80.4 |
| blacklist | 8 | 38.4% | 78.1% | 5.1% | +3.6 pts (+1.9, +5.3) | 87.5 | 51.1 | 80.6 |
| ours | 8 | 42.2% | 84.2% | 6.2% | +7.3 pts (+5.7, +8.8) | 65.4 | 55.2 | 79.9 |
