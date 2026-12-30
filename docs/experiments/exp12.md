# Experiment 12: Several shape-changing droplets at once (prioritised)

[<- Experiment 11](exp11.md) · [All experiments](README.md) · [Experiment 13 ->](exp13.md)

| | |
|---|---|
| **Question** | Does the reshaping router keep its advantage with 2-3 droplets planned one after another? |
| **Result** | Yes: 2 droplets, 30 % blocked, 102 vs 67 (Shiro) vs 58 (health-aware A*) on time. Shiro collapses at high blockage with several droplets. |
| **Type** | Positive result |
| **When** | 30 Nov 2026 (phase: Multi-droplet) |
| **Scripts** | [`experiments/exp12_multi_reshaping.py`](../../experiments/exp12_multi_reshaping.py) |
| **Library code** | [`medaroute/multi.py`](../../medaroute/multi.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/multi_reshaping/`](../../results/multi_reshaping/) |

## Set-up, results and findings

[`exp12_multi_reshaping.py`](../../experiments/exp12_multi_reshaping.py): 2 or 3 droplets of Experiment 10 on one 30×30 blockage chip. Droplets keep at least one
free electrode between them (the fluidic constraint of Keszocze et al.); they run on a common clock, wait when a step would bring them too close,
and re-plan around each other after 6 time steps of waiting. All routers use the same prioritised planning; only the step cost differs.
200 tasks per level; a task succeeds when every droplet has arrived.

| Droplets, blocked | Health-aware A\* | Shiro 2022 | **New** |
|---|:---:|:---:|:---:|
| 2 droplets, 30%, deadline met | 58 | 67 | **102** |
| 2 droplets, 40%, deadline met | 24 | 27 | **48** |
| 2 droplets, 80%, all delivered | 167 | 39 | **191** |
| 3 droplets, 20%, deadline met | 69 | 83 | **98** |
| 3 droplets, 40%, deadline met | 15 | 8 | **27** |
| 3 droplets, 80%, all delivered | 142 | 15 | **179** |

<p align="center"><img src="../../results/multi_reshaping/multi_reshaping.png" width="100%" alt="Several shape-changing droplets at once"></p>

- The advantage carries over to several droplets: the new router has the most (or equal most) successes at every level but one (3 droplets, 60% blocked:
  1 deadline success for health-aware A\*, 0 for the others), and is the fastest on the tasks all routers solved.
- Shiro et al.'s health-unaware router collapses at high blockage with several droplets (39 of 200 delivered at 80%), because droplets waiting
  on bad electrodes block each other.
- Planning is still one droplet after another here; Experiment 13 plans them jointly.

## Protocol as documented in the script

`experiments/exp12_multi_reshaping.py`:

```text
Experiment 12 - Several shape-changing droplets at once.

2 or 3 droplets of Experiment 10 (12 electrodes, shapes 3x4/4x3/2x6/6x2, speed
depends on shape) move on the same 30x30 blockage chip. Two droplets must keep at
least one free electrode between them (the fluidic constraint of Keszocze et al.
2017), so they never merge.

Execution runs on a common clock. A droplet that is not busy tries the next step
of its route if the new footprint keeps the spacing to every other droplet
(their current footprint and the one they are moving into); otherwise it waits
one time step. After 6 time steps of waiting it re-plans with the other droplets
as obstacles. Routes are planned one droplet after another (longest first); later
droplets pay extra for passing close to the routes already planned. Every router
uses the same execution and planning order; only its step cost differs.

Routers: Health-aware A* (fixed shape), Velocity-aware routing [Shiro 2022]
(reshaping, health ignored), Health- and velocity-aware reshaping (new).
Deadline: 1.5 x the least possible time of the slowest droplet alone; "eventually" 10x.

  python experiments/exp12_multi_reshaping.py                    (or split: --droplets 2 --levels ... --tag a)
  python experiments/exp12_multi_reshaping.py --summary
Outputs: results/multi_reshaping/
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp12_multi_reshaping.py   # 12: 2–3 shape-changing droplets (~40 min)
#   (then --summary)
python experiments/exp12_multi_reshaping.py                    (or split: --droplets 2 --levels ... --tag a)
python experiments/exp12_multi_reshaping.py --summary
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp12_multi_reshaping.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--levels` | `[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]` | float (nargs +) |  |
| `--droplets` | `[2, 3]` | int (nargs +) |  |
| `--n` | `200` | int |  |
| `--size` | `30` | int |  |
| `--slack` | `1.5` | float |  |
| `--tag` | `"all"` |  | name of this run's result file |
| `--summary` | `flag` |  | combine all result files into the chart |
| `--out` | `os.path.join(HERE, "..", "results", "multi_reshaping")` |  |  |

## Result files in the repository

- `results/multi_reshaping/` (6 files): `multi_reshaping.png`, `multi_reshaping_results.csv`, `results_k2a.csv`, `results_k2b.csv`, `results_k3a.csv`, `results_k3b.csv`
