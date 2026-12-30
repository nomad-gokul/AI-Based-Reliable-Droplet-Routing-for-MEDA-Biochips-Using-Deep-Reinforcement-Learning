# Experiment 3: Chip lifetime (and 3b: why mean health hides the gain)

[<- Experiment 2](exp02.md) · [All experiments](README.md) · [Experiment 4 ->](exp04.md)

| | |
|---|---|
| **Question** | Over 3,000 back-to-back tasks between fixed sites, how long does a chip stay usable with each router? Why does mean chip health look similar? |
| **Result** | Health-aware A*: 397 vs 241 tasks before first failure, 72 % vs 47 % overall success. It spreads wear over ~40 % more electrodes, so chip-wide mean health is slightly lower (0.755 vs 0.79) although dead electrodes are fewer (127 vs 144). Mean health is a poor lifetime metric. |
| **Type** | Positive result |
| **When** | Sep-Oct 2026 (phase: Foundations) |
| **Scripts** | [`experiments/exp3_lifetime.py`](../../experiments/exp3_lifetime.py), [`experiments/exp3_wear_analysis.py`](../../experiments/exp3_wear_analysis.py) |
| **Library code** | [`medaroute/env.py`](../../medaroute/env.py), [`medaroute/routers.py`](../../medaroute/routers.py) |
| **Results** | [`results/exp3_results.csv`](../../results/exp3_results.csv), [`results/exp3_lifetime.png`](../../results/exp3_lifetime.png), [`results/exp3_health.png`](../../results/exp3_health.png), [`results/exp3_wear_analysis/`](../../results/exp3_wear_analysis/) |

## Set-up, results and findings

10 fresh 30×30 chips (50% degradable), each running 3,000 tasks between six fixed
reservoir/mixer sites, as a real bioassay would. Both routers get the same chips and task sequences.

| Router | Tasks before first failure | Overall success |
|---|:---:|:---:|
| A\* | 241 ± 43 | 0.47 ± 0.05 |
| **Health-aware A\*** | **397 ± 110** | **0.72 ± 0.04** |

<p align="center"><img src="../../results/exp3_lifetime.png" width="75%" alt="Rolling success rate over 3000 tasks"></p>
<p align="center"><img src="../../results/exp3_health.png" width="85%" alt="Electrode health after 3000 tasks"></p>

- A\* keeps using the same straight corridors between sites until they die; health-aware A\* spreads the wear over a larger area.
- Health-aware A\* still declines steadily: it reacts to current health but cannot plan for the wear its own routes will cause. **This is the main motivation for a learned (DRL) router.**
- "Tasks before first failure" varies a lot between chips (one unlucky failure ends the count), so overall success is the more stable metric.

### Experiment 3b: why mean health hides the lifetime gain

`exp3_wear_analysis.py` re-runs Experiment 3 with the same chips and task sequences and records
how each router wears the chip. Means over the 10 chips:

| | A\* | Health-aware A\* |
|---|:---:|:---:|
| Overall success | 0.47 | **0.72** |
| Tasks before first failure | 241 | **397** |
| Total actuations (droplet steps) | 60,475 | **57,019** |
| Electrodes used at least once | 472 | 659 |
| Mean health, all 900 electrodes | **0.79** | 0.755 |
| Dead electrodes (health < 0.1) | 144 | **127** |
| Mean health of the electrodes used | 0.60 | **0.67** |

<p align="center"><img src="../../results/exp3_wear_analysis/exp3_wear_analysis.png" width="95%" alt="Wear metrics per router"></p>

- Health-aware A\* has fewer dead electrodes on **all 10 chips**, and needs fewer actuations in total.
- It uses ~40% more electrodes, wearing each one a little instead of wearing out a few corridors completely.
  Because health is multiplicative and floors at zero, that lowers the chip-wide *average* even though
  the chip stays usable much longer.
- So chip-wide mean health is a poor lifetime metric. We now report dead electrodes, health of the used
  electrodes, and success over time.

## Protocol as documented in the script

`experiments/exp3_lifetime.py`:

```text
Experiment 3 - Chip lifetime.

A fresh chip executes a long sequence of routing tasks between a few fixed
sites (reservoirs / mixers), as a real bioassay would. Electrodes wear out as
they are used. Both routers get the same chip and the same task sequence.

Outputs (results/):
  exp3_results.csv    per-chip: tasks before first failure, success rate
  exp3_lifetime.png   rolling success rate vs number of tasks executed
  exp3_health.png     final electrode health for each router (one chip)
```

`experiments/exp3_wear_analysis.py`:

```text
Experiment 3b - Why mean chip health hides the lifetime gain.

Re-runs Experiment 3 (same chips, seeds and task sequences) and records how
each router wears the chip: total actuations, how many electrodes it uses,
how many electrodes die, and the health of the electrodes it actually used.

Outputs (results/exp3_wear_analysis/):
  exp3_wear_analysis.csv   one row per chip and router
  exp3_wear_analysis.png   the key wear metrics side by side

  python experiments/exp3_wear_analysis.py            # 10 chips x 3000 tasks, ~3 min
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp3_lifetime.py   # 3: 10 chips × 3,000 tasks each (~1 min)
python experiments/exp3_wear_analysis.py   # 3b: re-runs Experiment 3 and measures wear per router (~3 min)
python experiments/exp3_wear_analysis.py            # 10 chips x 3000 tasks, ~3 min
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp3_lifetime.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--chips` | `10` | int |  |
| `--tasks` | `3000` | int |  |
| `--size` | `30` | int |  |
| `--frac` | `0.5` | float |  |
| `--ports` | `6` | int |  |
| `--slack` | `1.5` | float |  |
| `--window` | `100` | int |  |
| `--out` | `"results"` |  |  |

**`exp3_wear_analysis.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--chips` | `10` | int |  |
| `--tasks` | `3000` | int |  |
| `--size` | `30` | int |  |
| `--frac` | `0.5` | float |  |
| `--ports` | `6` | int |  |
| `--slack` | `1.5` | float |  |
| `--dead` | `0.1` | float | an electrode is dead below this health |
| `--out` | `os.path.join(HERE, "..", "results", "exp3_wear_analysis")` |  |  |

## Result files in the repository

- `results/exp3_wear_analysis/` (2 files): `exp3_wear_analysis.csv`, `exp3_wear_analysis.png`
