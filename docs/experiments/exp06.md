# Experiment 6: Routing vs blockage percentage (supervisor's main axis)

[<- Experiment 4](exp04.md) · [All experiments](README.md) · [Experiment 7 ->](exp07.md)

| | |
|---|---|
| **Question** | How do A*, health-aware A* and PPO perform as 10-90 % of electrodes are blocked? |
| **Result** | Health-aware A* wins at every blockage level (40 % blocked: 62 % vs 31 % on time; 80 %: 82 % vs 29 % delivered eventually). PPO performs about like plain A*. |
| **Type** | Positive result |
| **When** | Sep 30 - Oct 2026 (phase: Foundations) |
| **Scripts** | [`experiments/exp6_blockage_sweep.py`](../../experiments/exp6_blockage_sweep.py) |
| **Library code** | [`medaroute/blockage.py`](../../medaroute/blockage.py), [`medaroute/env.py`](../../medaroute/env.py), [`medaroute/routers.py`](../../medaroute/routers.py) |
| **Results** | [`results/blockage_sweep/`](../../results/blockage_sweep/) |

## Set-up, results and findings

Each electrode is independently **blocked** (health 0) with probability *b*, otherwise **good** (health 1),
so chip health = 1 − *b*. *b* is swept from 10% to 90%, with 300 random chips (one task each) per level;
every method gets the same chip and task. Success is measured two ways: within the bioassay deadline
(1.5× the shortest path), and with no real deadline (10× budget).

**Main setting** (30×30 chip, 3×3 droplet; the droplet may sit on blocked electrodes and a move succeeds
with probability = share of good electrodes under it, the same physics as the rest of the simulator):

| Blocked | A\* (deadline) | Health-aware A\* (deadline) | A\* (no deadline) | Health-aware A\* (no deadline) |
|:---:|:---:|:---:|:---:|:---:|
| 10% | 0.99 | **1.00** | 1.00 | 1.00 |
| 20% | 0.90 | **0.97** | 1.00 | 1.00 |
| 30% | 0.63 | **0.86** | 1.00 | 1.00 |
| 40% | 0.31 | **0.62** | 1.00 | 1.00 |
| 50% | 0.11 | **0.28** | 0.97 | **1.00** |
| 60% | 0.04 | **0.10** | 0.86 | **0.99** |
| 70% | 0.01 | **0.02** | 0.66 | **0.95** |
| 80% | 0.00 | 0.00 | 0.29 | **0.82** |
| 90% | 0.00 | 0.00 | 0.03 | **0.27** |

<p align="center">
  <img src="../../results/blockage_sweep/blockage_success_soft_30.png" width="49%" alt="Deadline success vs blockage">
  <img src="../../results/blockage_sweep/blockage_steps_soft_30.png" width="49%" alt="Routing time vs blockage">
</p>

Number of successful tasks out of the same 300 tasks per level, within the deadline (left) and eventually (right):

<p align="center"><img src="../../results/blockage_sweep/blockage_count_soft_30.png" width="100%" alt="Successful tasks per blockage level"></p>

**With PPO** (12×12 chip; one PPO agent trained for 500k steps on chips with random 0–90% blockage,
observing the blockage map). Deadline success:

| Blocked | 10% | 20% | 30% | 40% | 50% | 60% | 70% | 80% | 90% |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| A\* | 0.96 | 0.91 | 0.66 | 0.52 | 0.31 | 0.15 | 0.06 | 0.03 | 0.02 |
| **Health-aware A\*** | **0.98** | **0.94** | **0.76** | **0.65** | **0.40** | **0.21** | **0.11** | **0.05** | **0.02** |
| PPO | 0.94 | 0.89 | 0.65 | 0.49 | 0.28 | 0.11 | 0.06 | 0.03 | 0.00 |

<p align="center"><img src="../../results/blockage_sweep/blockage_success_soft_12_ppo.png" width="60%" alt="A*, health-aware A* and PPO vs blockage"></p>

- **Health-aware A\* wins at every blockage level.** Its advantage is largest between 20% and 50% blocked
  when a deadline applies, and between 60% and 90% when it does not.
- **Health-aware A\* is also faster at every blockage level.** Routing time is compared on the same tasks:
  only tasks that every method solved count (the `n` under each point). Averaging each method over its own
  successes would be misleading, because health-aware A\* also completes long, hard tasks that A\* fails.
  On the same tasks it needs 6% fewer steps at 10% blocked, 17% at 40%, 27% at 70% and 21% at 80%, and it is
  the faster router on 45–78% of tasks, against 0–6% for A\* (the rest are ties).
- **PPO performs about like plain A\*** and stays below health-aware A\*, the same picture as Experiment 4.
- Two further chip models are in [`results/blockage_sweep/`](../../results/blockage_sweep/):
  `*_soft_30_worn` (blocked electrodes plus partly worn good ones: same ranking, larger gaps) and
  `*_hard_30_worn` (blocked electrodes are walls a 1×1 droplet cannot cross: health-aware A\* meets the
  deadline on 84% of tasks at 10% blocked vs 10% for A\*; above ~60% blocked most goals are cut off
  entirely, see the `reachable_tasks` column, so no router can succeed).
- With walls and no partial wear, A\* and health-aware A\* would plan identical routes: health-awareness
  pays off only when electrode health is graded, not purely good/blocked.

## Protocol as documented in the script

`experiments/exp6_blockage_sweep.py`:

```text
Experiment 6 - Routing performance vs. blockage percentage.

Chip model (the professor's definition):
  * every microelectrode is either GOOD (health 1) or BLOCKED (health 0)
  * blockage b = (# blocked electrodes) / (# all electrodes), swept 10 ... 90 %
  * chip health = (# good electrodes) / (# all electrodes) = 1 - b
    (with binary cells this equals the mean electrode health)

Two ways a blocked electrode can affect the droplet (--mode):
  soft : the droplet may sit on blocked electrodes; a move succeeds with
         probability = fraction of good electrodes under the droplet
         (the repo's MEDA model, Liang et al. 2021)
  hard : the droplet may never cover a blocked electrode (a wall); a task whose
         goal is cut off counts as a failure (see column reachable_tasks)
With --worn, the good electrodes are also partly worn as in exp2 (50 %
degradable, pre-aged), so their health is between 0 and 1.

Methods: A*, health-aware A*, and (with --ppo) a PPO agent trained on chips
with random blockage 0-90 % that sees the blockage map.

A task succeeds if the droplet arrives within `slack` x the shortest possible
path (the bioassay deadline). "Success (no deadline)" uses a 10x budget.

Outputs in --out (file names end with the mode, chip size and options):
  blockage_results_*.csv, blockage_success_*.png,
  blockage_success_nodeadline_*.png, blockage_count_*.png (successful tasks as bars),
  blockage_steps_*.png (routing time on the
  tasks every method solved, so all methods are timed on the same tasks), blockage_example_*.png

  python experiments/exp6_blockage_sweep.py --mode soft
  python experiments/exp6_blockage_sweep.py --mode hard --worn
  python experiments/exp6_blockage_sweep.py --size 12 --ppo --ppo_steps 500000
Outputs go to results/blockage_sweep/ by default.
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp6_blockage_sweep.py --mode soft   # 6: A vs health-aware A, 10–90% blocked, 30×30 (~3 min)
python experiments/exp6_blockage_sweep.py --mode soft --worn   # 6: same, with the good electrodes also partly worn (~3 min)
python experiments/exp6_blockage_sweep.py --mode hard --worn   # 6: blocked electrodes are walls the droplet cannot cross (~2 min)
python experiments/exp6_blockage_sweep.py --size 12 --ppo --ppo_steps 500000   # 6: adds a PPO agent (12×12 chip) (~20 min)
python experiments/exp6_blockage_sweep.py --mode soft
python experiments/exp6_blockage_sweep.py --mode hard --worn
python experiments/exp6_blockage_sweep.py --size 12 --ppo --ppo_steps 500000
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp6_blockage_sweep.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--levels` | `[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]` | float (nargs +) |  |
| `--mode` | `"soft"` | ["soft", "hard"] |  |
| `--n` | `300` | int | chips (one task each) per level |
| `--size` | `30` | int |  |
| `--radius` | `None` | int | droplet radius (default 1 soft, 0 hard) |
| `--slack` | `1.5` | float |  |
| `--worn` | `flag` |  | good electrodes are also partly worn (50%% degradable, pre-aged 15) |
| `--ppo` | `flag` |  |  |
| `--ppo_steps` | `500_000` | int |  |
| `--out` | `os.path.join(HERE, "..", "results", "blockage_sweep")` |  |  |

## Result files in the repository

- `results/blockage_sweep/` (24 files): `blockage_count_hard_30_worn.png`, `blockage_count_soft_12_ppo.png`, `blockage_count_soft_30.png`, `blockage_count_soft_30_worn.png`, `blockage_example_hard_30_worn.png`, `blockage_example_soft_12_ppo.png`, `blockage_example_soft_30.png`, `blockage_example_soft_30_worn.png`, `blockage_results_hard_30_worn.csv`, `blockage_results_soft_12_ppo.csv`, `blockage_results_soft_30.csv`, `blockage_results_soft_30_worn.csv`, `blockage_steps_hard_30_worn.png`, `blockage_steps_soft_12_ppo.png`, `blockage_steps_soft_30.png`, `blockage_steps_soft_30_worn.png`, `blockage_success_hard_30_worn.png`, `blockage_success_nodeadline_hard_30_worn.png`, `blockage_success_nodeadline_soft_12_ppo.png`, `blockage_success_nodeadline_soft_30.png`, `blockage_success_nodeadline_soft_30_worn.png`, `blockage_success_soft_12_ppo.png`, `blockage_success_soft_30.png`, `blockage_success_soft_30_worn.png`
