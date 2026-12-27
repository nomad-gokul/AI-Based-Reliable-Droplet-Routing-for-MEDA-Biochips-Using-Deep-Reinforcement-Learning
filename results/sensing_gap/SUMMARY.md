# Experiment 57: what the 3-bit sensor costs (exact, true move probabilities)

## V-hard-elfar (headline settings: 2%, 4%, 6%, 8%, 10%)

| router | expected headline on time | share of the oracle optimum |
|---|---|---|
| oracle optimum (perfect sensor + DP) | 32.6 % | 100 % |
| DP on sensed health | 32.5 % | 100 % |
| ours + bin-midpoint estimate | 30.9 % | 95 % |
| ours, perfect sensor | 30.9 % | 95 % |
| Health- and velocity-aware reshaping (ours) | 30.4 % | 93 % |
| Health-aware A* | 21.1 % | 65 % |
| Shiro 2022 | 19.1 % | 59 % |

## V-soft-elfar (headline settings: 20%, 30%, 40%)

| router | expected headline on time | share of the oracle optimum |
|---|---|---|
| DP on sensed health | 48.2 % | 100 % |
| oracle optimum (perfect sensor + DP) | 48.2 % | 100 % |
| ours + bin-midpoint estimate | 46.2 % | 96 % |
| Health- and velocity-aware reshaping (ours) | 46.0 % | 95 % |
| ours, perfect sensor | 46.0 % | 95 % |
| Health-aware A* | 37.4 % | 77 % |
| Shiro 2022 | 25.3 % | 52 % |

