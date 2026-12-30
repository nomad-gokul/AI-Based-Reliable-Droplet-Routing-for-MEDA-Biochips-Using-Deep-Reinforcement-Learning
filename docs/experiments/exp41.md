# Experiment 41: Fresh task sets

[<- Experiment 40](exp40.md) · [All experiments](README.md) · [Experiment 42 ->](exp42.md)

| | |
|---|---|
| **In one line** | Fresh task sets |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp41_fresh_task_sets.py`](../../experiments/exp41_fresh_task_sets.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/sensor_bits`](../../results/sensor_bits), [`results/task_budget`](../../results/task_budget), [`results/fresh_task_sets`](../../results/fresh_task_sets), [`results/published_v1/M-2to1_long.csv`](../../results/published_v1/M-2to1_long.csv) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (3): multi-droplet under 2:1 (Exp 34 M-2to1), sensor precision (Exp 37), tasks per setting (Exp 40), fresh task sets (Exp 41)

Track M with the 2:1 library (M-2to1, same tasks, deadline recomputed with 2:1; 2x slack)
- Joint planning 48.9 % headline; sequential reshaping -10.5 [-12.6, -8.4]; sequential health-aware A* -16.1;
  sequential Shiro 2022 -24.4; Liang 2021 (rebuilt) -44.0. The joint-planning lead is the same as with 3:1
  (-11.4 for sequential reshaping), so the multi-droplet result does not depend on the long shapes.

Experiment 37: health-sensor bits (frontier model; b = 1, 2, 3, exact)
- V-hard-elfar: our lead over health-aware A* +7.3 [+5.5, +8.9] (1 bit), +8.3 (2), +8.9 (3), +8.7 (exact).
- L-elfar (1,000 jobs per chip): +3.8 [+2.8, +4.6] with 2 bits, +3.7 with 3, +3.9 exact, but -1.8 [-3.0, -0.8]
  with a 1-bit sensor. The expected-time cost with a fixed shape collapses more (10.3 % on-time jobs at 1 bit against
  22.0 % at 2 bits). Health-aware routing that weighs move durations needs at least a 2-bit sensor on a wearing chip.
- The rebuilt Elfar 2023 policy does not change with the sensor (4.1-4.4 %, 8.0-9.0 %).

Experiment 40: tasks per setting
- With 100 tasks per setting the 95 % CI of the headline difference between the two best routers is 4.0-8.3 pts
  wide and excludes zero in every one of 200 subsamples on all four tracks tested; with 25 tasks it does so in 54-96 %.
  A quick check with 100 tasks per setting is enough to see a gap of 4 points or more.

Experiment 41: fresh task sets (seed offsets of 1 and 2 million, V-soft and V-hard)
- Kendall tau between the frozen and each fresh ranking: 1.00 on both tracks.
- Our router's lead over the next best: V-soft +9.6, +7.8, +7.4 (all CIs above +5); V-hard +4.0, +4.9, +5.4.
  The leaderboard order is a property of the routers, not of the frozen tasks.

Files: `experiments/exp37_sensor_bits.py`, `exp40_task_budget.py`, `exp41_fresh_task_sets.py`; `results/sensor_bits/`,
`results/task_budget/`, `results/fresh_task_sets/`, `results/published_v1/M-2to1_long.csv`.

Next step: time-aware reward for the Elfar 2023 policy (Exp 38), health-map input for the Liang 2021 policy (Exp 39).

## Protocol as documented in the script

`experiments/exp41_fresh_task_sets.py`:

```text
Experiment 41: is the leaderboard a property of the routers or of the frozen task set?

Two fresh task sets per track (same generator, seed offsets of 1 and 2 million) for V-soft and
V-hard, all six single-droplet routers, scored with the v1.0 protocol (tiers from each set's own
results). Reports each router's headline on every set, the rank order, Kendall's tau between the
frozen and each fresh order, and our router's lead over the second router with its 95 % CI.

    python experiments/exp41_fresh_task_sets.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp41_fresh_task_sets.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp41_fresh_task_sets.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/sensor_bits` (9 files): `L-elfar-b1_jobs.csv`, `L-elfar-b2_jobs.csv`, `L-elfar-exact_jobs.csv`, `L-elfar_jobs.csv`, `SUMMARY.md`, `V-hard-elfar-b1_long.csv`, `V-hard-elfar-b2_long.csv`, `V-hard-elfar-exact_long.csv`, `V-hard-elfar_long.csv`
- `results/task_budget` (1 files): `SUMMARY.md`
- `results/fresh_task_sets` (23 files): `SUMMARY.md`, `SUMMARY_30x60.md`, `SUMMARY_life_real.md`, `SUMMARY_per_setting.md`, `SUMMARY_real.md`, `V-hard-30x60-alt1_long.csv`, `V-hard-30x60_long.csv`, `V-hard-alt1_long.csv`, `V-hard-alt2_long.csv`, `V-hard-elfar-30x60-alt1_long.csv`, `V-hard-elfar-30x60_long.csv`, `V-hard-elfar-real-alt1_long.csv`, `V-hard-elfar-real_long.csv`, `V-hard_long.csv`, `V-soft-30x60-alt1_long.csv`, `V-soft-30x60_long.csv`, `V-soft-alt1_long.csv`, `V-soft-alt2_long.csv`, `V-soft-elfar-30x60-alt1_long.csv`, `V-soft-elfar-30x60_long.csv`, `V-soft-elfar-real-alt1_long.csv`, `V-soft-elfar-real_long.csv`, `V-soft_long.csv`
