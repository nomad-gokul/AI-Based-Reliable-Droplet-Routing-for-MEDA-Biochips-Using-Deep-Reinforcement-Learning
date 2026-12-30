# Experiment 1: The two baselines on one task

[All experiments](README.md) · [Experiment 2 ->](exp02.md)

| | |
|---|---|
| **Question** | Do A* and health-aware A* take different routes on a partly worn chip, and what does that change? |
| **Result** | Same path length (23 moves), but health-aware A* curves around weak electrodes: expected routing time ~33 -> ~29 cycles (about 12 % faster). |
| **Type** | Positive result |
| **When** | Sep 2026 (phase: Foundations) |
| **Scripts** | [`experiments/exp1_visualize.py`](../../experiments/exp1_visualize.py) |
| **Library code** | [`medaroute/env.py`](../../medaroute/env.py), [`medaroute/routers.py`](../../medaroute/routers.py) |
| **Results** | [`results/exp1_paths.png`](../../results/exp1_paths.png) |

## Set-up, results and findings

<p align="center"><img src="../../results/exp1_paths.png" width="520" alt="Paths of A* and health-aware A*"></p>

A 30×30 chip where half the electrodes can degrade (red = worn, green = healthy).
Both routers need **23 moves**, but A\* (dashed) goes straight through weak electrodes
while health-aware A\* (solid) curves around them. Expected routing time drops from
**~33 to ~29 cycles (about 12% faster)** without a longer path.

## Protocol as documented in the script

`experiments/exp1_visualize.py`:

```text
Experiment 1 - Environment demonstration.

Shows a partly worn MEDA chip (electrode health heatmap) with one routing
task, and the paths chosen by plain A* and health-aware A*.

Output: results/exp1_paths.png
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp1_visualize.py   # 1: draws both routers' paths on one worn chip (~2 s)
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp1_visualize.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--size` | `30` | int |  |
| `--frac` | `0.5` | float |  |
| `--pre_age` | `15` | int |  |
| `--seed` | `7` | int |  |
| `--out` | `"results"` |  |  |
