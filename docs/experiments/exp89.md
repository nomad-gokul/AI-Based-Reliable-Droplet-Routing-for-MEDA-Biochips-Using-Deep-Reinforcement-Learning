# Experiment 89: The single-droplet walled board on routable tasks only

[<- Experiment 88](exp88.md) · [All experiments](README.md) · [Experiment 90 ->](exp90.md)

| | |
|---|---|
| **In one line** | The single-droplet walled board on routable tasks only |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp89_v_hard_routable.py`](../../experiments/exp89_v_hard_routable.py) |
| **Library code** | [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/benchmark/V-hard`](../../results/benchmark/V-hard), [`results/reachable/SUMMARY_v_hard_routable.md`](../../results/reachable/SUMMARY_v_hard_routable.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (54): the single-droplet walled board on routable tasks only (Experiment 89)

V-hard, stored per-task results (one die), tasks whose goal is reachable with reshaping (Exp 44); headline levels
2-15 % walls (the same set either way; tiers by this script's rule, best router on time):
  | router | all tasks | routable | vs health-aware A*, all | vs health-aware A*, routable |
  |---|---|---|---|---|
  | deadline-dp | 46.6 % | 76.0 % | +13.1 [+11.5, +14.7] | +25.6 [+22.1, +29.1] |
  | hv-reshaping (ours) | 46.0 % | 74.8 % | +12.5 [+11.0, +14.1] | +24.4 [+21.0, +27.7] |
  | shiro2022 | 42.6 % | 70.6 % | +9.1 [+7.5, +10.8] | +20.1 [+16.5, +23.8] |
  | keszocze2017 | 33.4 % | 55.9 % | -0.0 [-1.6, +1.5] | +5.4 [+2.2, +8.7] |
  | health-astar | 33.5 % | 50.5 % | +0.0 | +0.0 |
  | astar | 27.3 % | 42.9 % | -6.1 [-7.3, -5.0] | -7.6 [-9.5, -5.8] |
  | elfar2023 | 6.9 % | 12.1 % | -26.6 [-28.3, -24.9] | -38.4 [-41.7, -35.2] |
  | elfar2023-time | 4.5 % | 8.0 % | -29.0 [-30.7, -27.2] | -42.5 [-45.9, -39.0] |

What this says
- As for several droplets (Exp 87), about a third of V-hard's headline tasks cannot be routed by anyone; on the
  rest ours delivers 75 % on time and its lead over health-aware A* doubles (+24.4). The ranking is unchanged.
- Routability is defined with reshaping, so routers that never reshape (health-aware A*, A*) lose tasks a reshaping
  router could do; that is the comparison the paper makes, but the routable numbers should be labelled that way.

Files: `experiments/exp89_v_hard_routable.py`, `results/reachable/SUMMARY_v_hard_routable.md`.

## Protocol as documented in the script

`experiments/exp89_v_hard_routable.py`:

```text
Experiment 89: the single-droplet walled track V-hard scored on routable tasks only (goal reachable with reshaping,
Exp 44), from the stored per-task results in results/benchmark/V-hard/.

    python experiments/exp89_v_hard_routable.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp89_v_hard_routable.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp89_v_hard_routable.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/benchmark/V-hard` (28 files): `abl-health-reshape.json`, `abl-health-reshape.npz`, `abl-health-time.json`, `abl-health-time.npz`, `abl-time.json`, `abl-time.npz`, `astar.json`, `astar.npz`, `deadline-dp.json`, `deadline-dp.npz`, `elfar2023-time.json`, `elfar2023-time.npz`, `elfar2023.json`, `elfar2023.npz`, `health-astar.json`, `health-astar.npz`, `hv-adaptive.json`, `hv-adaptive.npz`, `hv-pick-on-time.json`, `hv-pick-on-time.npz`, `hv-reshaping.die1.json`, `hv-reshaping.die1.npz`, `hv-reshaping.json`, `hv-reshaping.npz`, `keszocze2017.json`, `keszocze2017.npz`, `shiro2022.json`, `shiro2022.npz`
