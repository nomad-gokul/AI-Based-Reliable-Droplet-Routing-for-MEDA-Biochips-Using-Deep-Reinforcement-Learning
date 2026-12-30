# Experiment 13: Joint planning of several droplets (CBS + dependency graph)

[<- Experiment 12](exp12.md) · [All experiments](README.md) · [Experiment 14 ->](exp14.md)

| | |
|---|---|
| **Question** | Does planning all droplets jointly (Conflict-Based Search, executed with an action dependency graph) beat sequential planning? |
| **Result** | Largest multi-droplet gain: with 3 droplets +41-65 % on-time tasks over sequential planning at 10-30 % blocked (20 % blocked: 162 vs 98), and 12-20 % faster. |
| **Type** | Positive result |
| **When** | 30 Nov - 1 Dec 2026 (phase: Multi-droplet) |
| **Scripts** | [`experiments/exp13_joint_multi.py`](../../experiments/exp13_joint_multi.py) |
| **Library code** | [`medaroute/multi.py`](../../medaroute/multi.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/joint_multi/`](../../results/joint_multi/) |

## Set-up, results and findings

[`exp13_joint_multi.py`](../../experiments/exp13_joint_multi.py) and [`medaroute/multi.py`](../../medaroute/multi.py) plan all droplets **together**:

- **Conflict-Based Search** (Sharon et al., AIJ 2015) in space and time, with the health- and velocity-aware step cost of Experiment 10
  and the droplets' changing shapes. Time in the plan is the expected time of each step, ⌈duration ÷ p⌉. A conflict is two droplets
  closer than one free electrode at overlapping times. If the search does not finish within 120 nodes, it falls back to prioritised
  planning in space and time, trying every planning order (a droplet resting at its goal can cut off a later droplet in one order but not
  in another). Only if no order works are the droplets routed one after another as in Experiment 12.
- **Execution with an action dependency graph** (Hönig et al., 2019): a droplet starts a step only after every step of another droplet that the plan
  put earlier at a conflicting place has finished. Moves fail at random, so the plan's timing is never exact; the dependency graph keeps its
  *order*, which is what avoids collisions and blocking. If no droplet can start a step for 12 time steps, all droplets are re-planned jointly
  from where they are.

Same chips, droplets and random streams as Experiment 12 (200 tasks per level). Tasks meeting the deadline:

| Droplets, blocked | Health-aware A\* | Shiro 2022 | Sequential reshaping (Exp. 12) | **Joint planning** |
|---|:---:|:---:|:---:|:---:|
| 2 droplets, 10% | 152 | 163 | 171 | **197** |
| 2 droplets, 20% | 115 | 141 | 156 | **176** |
| 2 droplets, 30% | 58 | 67 | 102 | **122** |
| 2 droplets, 40% | 24 | 27 | 48 | **52** |
| 3 droplets, 10% | 109 | 130 | 134 | **189** |
| 3 droplets, 20% | 69 | 83 | 98 | **162** |
| 3 droplets, 30% | 48 | 52 | 66 | **103** |
| 3 droplets, 40% | 15 | 8 | 27 | **35** |

<p align="center"><img src="../../results/joint_multi/joint_multi.png" width="100%" alt="Joint vs sequential planning of several droplets"></p>

- **Joint planning gives the largest multi-droplet gain**: with 3 droplets it meets the deadline on 41–65% more tasks than sequential
  planning at 10–30% blocked, and on the tasks both solved it is 12–20% faster at every level from 10% to 80% (e.g. 94.4 vs 114.7 time steps at 30%).
  With 2 droplets the gain is smaller (+8–20% deadline successes at 10–40%, 6–10% faster).
- **Every droplet is delivered** on all 200 tasks at every level up to 70% blocked, as with sequential planning, and on more tasks at 80%
  (3 droplets: 197 vs 179; 2 droplets: 197 vs 191). A first version failed on up to 5% of 3-droplet tasks because, after the search hit its
  node limit, the fallback tried only one planning order and found no plan; trying every order removed all of these failures.
- The joint re-planning step never triggered in these runs (the dependency graph never stalled), so a run without it gave identical
  results (kept in [`joint_multi_results.csv`](../../results/joint_multi/joint_multi_results.csv)). It is a safeguard, not the source of the gain.
- **Cost:** planning takes 1.7–5 s per task with 2 droplets and 5–19 s with 3 droplets in Python, growing with blockage. Conflict-based search
  finished within its node limit on 76–86% of the 3-droplet tasks and 95–100% of the 2-droplet tasks; the rest used the fallback.
- At 50% blocked and above almost no task meets the deadline with several droplets for any router; there joint planning mainly makes routing faster.

## Protocol as documented in the script

`experiments/exp13_joint_multi.py`:

```text
Experiment 13 - Joint planning of several shape-changing droplets.

Same tasks as Experiment 12 (identical chips, droplets and random streams).
Compares, with the health- and velocity-aware step cost:
  Sequential (Experiment 12)   one droplet after another, wait and re-plan locally
  Joint, no re-planning        Conflict-Based Search over space and time for all
                               droplets together, executed with an action
                               dependency graph so the planned order survives
                               failed moves (see medaroute/multi.py)
  Joint + re-planning (new)    the same, and all droplets are re-planned jointly
                               from where they are when none could start a step
                               for 12 time steps; if no joint plan is found at all,
                               the droplets are routed sequentially
The summary also shows Experiment 12's health-aware A* and Shiro et al. rows.

  python experiments/exp13_joint_multi.py --droplets 2 --levels 0.1 0.2 0.3 0.4 --tag k2a
  python experiments/exp13_joint_multi.py --summary
Outputs: results/joint_multi/
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp13_joint_multi.py --droplets 3 --levels 0.3 --tag k3_3   # 13: joint planning of several droplets (~1.5 h in 10 windows)
#   (one window per level, then --summary)
python experiments/exp13_joint_multi.py --droplets 2 --levels 0.1 0.2 0.3 0.4 --tag k2a
python experiments/exp13_joint_multi.py --summary
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp13_joint_multi.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--levels` | `[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]` | float (nargs +) |  |
| `--droplets` | `[2, 3]` | int (nargs +) |  |
| `--n` | `200` | int |  |
| `--size` | `30` | int |  |
| `--slack` | `1.5` | float |  |
| `--tag` | `"all"` |  |  |
| `--summary` | `flag` |  |  |
| `--out` | `os.path.join(HERE, "..", "results", "joint_multi")` |  |  |

## Result files in the repository

- `results/joint_multi/` (12 files): `joint_multi.png`, `joint_multi_results.csv`, `results_k2a.csv`, `results_k2b.csv`, `results_k3_1.csv`, `results_k3_2.csv`, `results_k3_3.csv`, `results_k3_4.csv`, `results_k3_5.csv`, `results_k3_6.csv`, `results_k3_7.csv`, `results_k3_8.csv`
