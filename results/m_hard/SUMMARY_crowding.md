# Experiment 142: joint planning's lead against crowding

| track | droplets | blocked / walled | crowding (droplet area / free electrodes) | joint minus sequential (pts) | better of the two on time |
|---|---|---|---|---|---|
| M-hard-r-s60 | 2 | 6 % | 0.71 % | +14.0 | 100 % |
| M-hard-r-s60 | 2 | 8 % | 0.72 % | +12.0 | 98 % |
| M-hard-r-s60 | 3 | 6 % | 1.06 % | +16.0 | 100 % |
| M-hard-r-s60 | 3 | 8 % | 1.09 % | +32.0 | 96 % |
| M-hard | 2 | 2 % | 2.72 % | +11.0 | 99 % |
| M-hard-r | 2 | 2 % | 2.72 % | +11.0 | 99 % |
| M-hard | 2 | 4 % | 2.78 % | +15.0 | 96 % |
| M-hard-r | 2 | 4 % | 2.78 % | +15.0 | 97 % |
| M-hard | 2 | 6 % | 2.84 % | +10.0 | 84 % |
| M-hard-r | 2 | 6 % | 2.84 % | +13.0 | 92 % |
| M-hard | 2 | 8 % | 2.90 % | +9.0 | 45 % |
| M-hard-r | 2 | 8 % | 2.90 % | +17.0 | 92 % |
| M-2to1 | 2 | 10 % | 2.96 % | +4.5 | 100 % |
| M-hard-r2 | 2 | 10 % | 2.96 % | +22.0 | 90 % |
| M-hard-r2 | 2 | 12 % | 3.03 % | +23.0 | 86 % |
| M-2to1 | 2 | 20 % | 3.33 % | +7.0 | 100 % |
| M-2to1 | 2 | 30 % | 3.81 % | +10.5 | 98 % |
| M-hard | 3 | 2 % | 4.08 % | +20.0 | 96 % |
| M-hard-r | 3 | 2 % | 4.08 % | +20.0 | 96 % |
| M-hard | 3 | 4 % | 4.17 % | +30.0 | 92 % |
| M-hard-r | 3 | 4 % | 4.17 % | +34.0 | 99 % |
| M-hard | 3 | 6 % | 4.26 % | +38.0 | 73 % |
| M-hard-r | 3 | 6 % | 4.26 % | +48.0 | 94 % |
| M-hard | 3 | 8 % | 4.35 % | +20.0 | 33 % |
| M-hard-r | 3 | 8 % | 4.35 % | +43.0 | 81 % |
| M-2to1 | 2 | 40 % | 4.44 % | +12.0 | 83 % |
| M-2to1 | 3 | 10 % | 4.44 % | +7.0 | 100 % |
| M-hard-r2 | 3 | 10 % | 4.44 % | +36.0 | 75 % |
| M-hard-r2 | 3 | 12 % | 4.55 % | +37.0 | 67 % |
| M-2to1 | 3 | 20 % | 5.00 % | +18.0 | 100 % |
| M-2to1 | 2 | 50 % | 5.33 % | +7.0 | 51 % |
| M-2to1 | 3 | 30 % | 5.71 % | +20.0 | 96 % |
| M-2to1 | 2 | 60 % | 6.67 % | +0.0 | 20 % |
| M-2to1 | 3 | 40 % | 6.67 % | +23.0 | 81 % |
| M-k4 | 4 | 30 % | 7.62 % | +42.0 | 91 % |
| M-2to1 | 3 | 50 % | 8.00 % | +14.5 | 44 % |
| M-2to1 | 2 | 70 % | 8.89 % | -1.0 | 3 % |
| M-k4 | 4 | 40 % | 8.89 % | +38.0 | 74 % |
| M-2to1 | 3 | 60 % | 10.00 % | +6.5 | 15 % |
| M-k4 | 4 | 50 % | 10.67 % | +18.0 | 35 % |
| M-2to1 | 3 | 70 % | 13.33 % | +0.0 | 1 % |
| M-2to1 | 2 | 80 % | 13.33 % | +0.0 | 0 % |
| M-2to1 | 3 | 80 % | 20.00 % | +0.0 | 0 % |

Spearman rho of lead against crowding (95 % bootstrap CI over settings): all 43 settings -0.08 [-0.40, 0.26]; the 38 settings where the better router is on time at least 20 % of the time 0.31 [-0.02, 0.56]

Mean lead by droplets (settings with the better router on time >= 20 %): 2 droplets +11.8 pts (18 settings); 3 droplets +26.9 pts (17 settings); 4 droplets +32.7 pts (3 settings)
Same, walled tracks only (M-hard, -r, -r2 on 30 x 30): 2 droplets +14.6; 3 droplets +32.6; on 60 x 60: 2 droplets +13.0; 3 droplets +24.0
