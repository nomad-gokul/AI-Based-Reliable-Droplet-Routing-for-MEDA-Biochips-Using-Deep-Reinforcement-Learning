# Experiment 36: deadline sensitivity

## V-soft (reference Health-aware A*)

| Router | headline 1.25x | all 1.25x | headline 1.5x | all 1.5x | headline 2x | all 2x | headline 3x | all 3x |
|---|---|---|---|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 40.7 | 24.4 | 47.1 | 37.7 | 47.0 | 54.4 | 66.5 | 71.0 |
| Health-aware A* | 29.2 | 19.1 | 37.6 | 34.0 | 39.7 | 51.9 | 60.3 | 69.1 |
| Shiro 2022 | 30.7 | 20.2 | 32.9 | 32.0 | 28.5 | 47.9 | 39.7 | 63.1 |
| A* | 16.3 | 12.5 | 21.2 | 25.9 | 19.0 | 42.5 | 30.3 | 59.4 |
| Keszocze 2017 | 16.3 | 12.5 | 21.2 | 25.9 | 19.0 | 42.5 | 30.3 | 59.4 |
| Elfar 2023 (deep RL, rebuilt) | 3.2 | 3.0 | 5.8 | 10.8 | 4.8 | 28.4 | 10.7 | 49.4 |

Order by all-settings on-time is the same at every slack: False. Orders: 1.25x: Health- and velocity-aware reshaping (ours) > Shiro 2022 > Health-aware A*; 1.5x: Health- and velocity-aware reshaping (ours) > Health-aware A* > Shiro 2022; 2x: Health- and velocity-aware reshaping (ours) > Health-aware A* > Shiro 2022; 3x: Health- and velocity-aware reshaping (ours) > Health-aware A* > Shiro 2022

## V-hard (reference Health-aware A*)

| Router | headline 1.25x | all 1.25x | headline 1.5x | all 1.5x | headline 2x | all 2x | headline 3x | all 3x |
|---|---|---|---|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 25.1 | 17.3 | 52.1 | 40.5 | 34.8 | 53.2 | 35.3 | 53.8 |
| Shiro 2022 | 20.8 | 14.6 | 48.1 | 37.5 | 34.5 | 52.5 | 35.3 | 53.8 |
| Keszocze 2017 | 12.7 | 9.3 | 37.9 | 29.5 | 34.0 | 51.0 | 35.3 | 53.8 |
| Health-aware A* | 15.7 | 10.8 | 38.2 | 29.5 | 21.9 | 42.8 | 23.2 | 45.0 |
| A* | 11.6 | 8.2 | 31.1 | 24.1 | 21.7 | 41.5 | 23.2 | 45.0 |
| Elfar 2023 (deep RL, rebuilt) | 2.0 | 1.6 | 6.7 | 5.3 | 10.6 | 20.9 | 14.6 | 30.1 |

Order by all-settings on-time is the same at every slack: False. Orders: 1.25x: Health- and velocity-aware reshaping (ours) > Shiro 2022 > Health-aware A*; 1.5x: Health- and velocity-aware reshaping (ours) > Shiro 2022 > Keszocze 2017; 2x: Health- and velocity-aware reshaping (ours) > Shiro 2022 > Keszocze 2017; 3x: Shiro 2022 > Health- and velocity-aware reshaping (ours) > Keszocze 2017

## V-soft-elfar (reference Health-aware A*)

| Router | headline 1.25x | all 1.25x | headline 1.5x | all 1.5x | headline 2x | all 2x | headline 3x | all 3x |
|---|---|---|---|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 30.3 | 16.7 | 46.4 | 26.6 | 40.5 | 40.7 | 53.5 | 56.4 |
| Health-aware A* | 21.2 | 12.8 | 37.2 | 23.1 | 30.7 | 37.7 | 45.8 | 53.7 |
| Shiro 2022 | 15.7 | 10.2 | 25.4 | 18.3 | 12.0 | 27.1 | 8.8 | 34.9 |
| A* | 2.7 | 2.9 | 6.7 | 8.7 | 2.5 | 17.7 | 0.8 | 25.4 |
| Keszocze 2017 | 2.7 | 2.9 | 6.7 | 8.7 | 2.5 | 17.7 | 0.8 | 25.4 |
| Elfar 2023 (deep RL, rebuilt) | 1.7 | 1.7 | 6.7 | 6.7 | 5.0 | 21.0 | 7.2 | 34.7 |

Order by all-settings on-time is the same at every slack: False. Orders: 1.25x: Health- and velocity-aware reshaping (ours) > Health-aware A* > Shiro 2022; 1.5x: Health- and velocity-aware reshaping (ours) > Health-aware A* > Shiro 2022; 2x: Health- and velocity-aware reshaping (ours) > Health-aware A* > Shiro 2022; 3x: Health- and velocity-aware reshaping (ours) > Health-aware A* > Shiro 2022

## V-hard-elfar (reference Health-aware A*)

| Router | headline 1.25x | all 1.25x | headline 1.5x | all 1.5x | headline 2x | all 2x | headline 3x | all 3x |
|---|---|---|---|---|---|---|---|---|
| Health- and velocity-aware reshaping (ours) | 14.3 | 6.8 | 30.9 | 21.3 | 38.8 | 46.8 | 35.1 | 53.6 |
| Health-aware A* | 11.0 | 5.5 | 21.9 | 15.0 | 25.3 | 35.6 | 22.4 | 44.3 |
| Shiro 2022 | 7.3 | 4.8 | 19.5 | 13.8 | 29.1 | 34.2 | 31.9 | 48.5 |
| Keszocze 2017 | 2.0 | 2.3 | 8.7 | 6.8 | 21.5 | 22.1 | 29.4 | 42.1 |
| A* | 2.0 | 2.0 | 7.1 | 5.5 | 15.3 | 17.4 | 18.2 | 33.9 |
| Elfar 2023 (deep RL, rebuilt) | 0.7 | 0.8 | 4.2 | 3.2 | 9.3 | 13.3 | 12.7 | 26.1 |

Order by all-settings on-time is the same at every slack: False. Orders: 1.25x: Health- and velocity-aware reshaping (ours) > Health-aware A* > Shiro 2022; 1.5x: Health- and velocity-aware reshaping (ours) > Health-aware A* > Shiro 2022; 2x: Health- and velocity-aware reshaping (ours) > Health-aware A* > Shiro 2022; 3x: Health- and velocity-aware reshaping (ours) > Shiro 2022 > Health-aware A*

## M (reference Joint planning (ours))

| Router | headline 1.25x | all 1.25x | headline 1.5x | all 1.5x | headline 2x | all 2x | headline 3x | all 3x |
|---|---|---|---|---|---|---|---|---|
| Joint planning (ours) | 41.7 | 19.1 | 50.3 | 34.1 | 45.1 | 53.9 | 51.6 | 75.1 |
| Sequential reshaping (ours) | 30.6 | 14.4 | 37.1 | 26.8 | 33.7 | 45.2 | 41.0 | 69.2 |
| Shiro 2022 (sequential) | 22.8 | 11.3 | 26.2 | 21.9 | 23.3 | 40.1 | 23.1 | 62.7 |
| Health-aware A* (sequential) | 17.1 | 8.8 | 23.6 | 19.8 | 27.9 | 41.1 | 32.5 | 65.4 |
| Liang 2021 (multi-agent RL, rebuilt) | 0.9 | 0.9 | 2.0 | 4.6 | 4.0 | 18.1 | 3.2 | 40.7 |

Order by all-settings on-time is the same at every slack: False. Orders: 1.25x: Joint planning (ours) > Sequential reshaping (ours) > Shiro 2022 (sequential); 1.5x: Joint planning (ours) > Sequential reshaping (ours) > Shiro 2022 (sequential); 2x: Joint planning (ours) > Sequential reshaping (ours) > Health-aware A* (sequential); 3x: Joint planning (ours) > Sequential reshaping (ours) > Health-aware A* (sequential)

