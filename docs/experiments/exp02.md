# Experiment 2: Success rate vs degradation level

[<- Experiment 1](exp01.md) · [All experiments](README.md) · [Experiment 3 ->](exp03.md)

| | |
|---|---|
| **Question** | How does success change as more electrodes are degradable (0-70 %)? |
| **Result** | Health-aware A* wins at every level; at 70 % degradable 49.2 % vs 22.8 % success (2.2x). |
| **Type** | Positive result |
| **When** | Sep 2026 (phase: Foundations) |
| **Scripts** | [`experiments/exp2_degradation_levels.py`](../../experiments/exp2_degradation_levels.py) |
| **Library code** | [`medaroute/env.py`](../../medaroute/env.py), [`medaroute/routers.py`](../../medaroute/routers.py) |
| **Results** | [`results/exp2_results.csv`](../../results/exp2_results.csv), [`results/exp2_success.png`](../../results/exp2_success.png), [`results/exp2_steps.png`](../../results/exp2_steps.png) |

## Set-up, results and findings

500 pre-aged 30×30 chips per level, one random task each; both routers solve identical copies of each chip.

| Degradable electrodes | A\* success | Health-aware A\* success | Gain | A\* time (cycles) | Health-aware A\* time (cycles) |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 0%  | 1.000 | 1.000 | – | 14.6 | 14.6 |
| 10% | 0.994 | **1.000** | +0.6 pts | 15.4 | **14.8** |
| 30% | 0.918 | **0.970** | +5.2 pts | 17.5 | **16.3** |
| 50% | 0.634 | **0.848** | +21.4 pts | 19.2 | **18.6** |
| 70% | 0.228 | **0.492** | **+26.4 pts** | 18.2 | 19.8 |

<p align="center">
  <img src="../../results/exp2_success.png" width="49%" alt="Success rate vs degradation">
  <img src="../../results/exp2_steps.png" width="49%" alt="Routing time vs degradation">
</p>

- Both routers plan paths of almost the same length (14.2–14.6 moves), so the difference comes entirely from *where* the path goes.
- Plain A\* collapses as the chip degrades, from 91.8% success at 30% to 22.8% at 70%.
- At 70%, health-aware A\* looks slightly slower only because it also finishes the harder tasks that A\* fails.

## Protocol as documented in the script

`experiments/exp2_degradation_levels.py`:

```text
Experiment 2 - Baselines across degradation levels.

For each fraction of degradable electrodes, generate N pre-aged chips with
one random routing task each. Both routers solve the SAME chip and task.
A task succeeds if the droplet arrives within `slack` x its shortest-path
length (a bioassay deadline).

Outputs (results/):
  exp2_results.csv, exp2_success.png, exp2_steps.png
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp2_degradation_levels.py   # 2: 500 chips × 5 degradation levels (~15 s)
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp2_degradation_levels.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--levels` | `[0.0, 0.1, 0.3, 0.5, 0.7]` | float (nargs +) |  |
| `--n` | `500` | int | chips (tasks) per level |
| `--size` | `30` | int |  |
| `--pre_age` | `15` | int |  |
| `--slack` | `1.5` | float |  |
| `--out` | `"results"` |  |  |
