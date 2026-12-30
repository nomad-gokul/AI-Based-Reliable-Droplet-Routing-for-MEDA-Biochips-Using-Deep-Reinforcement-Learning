# Experiment 9: Health-aware droplet reshaping

[<- Experiment 8](exp08.md) · [All experiments](README.md) · [Experiment 10 ->](exp10.md)

| | |
|---|---|
| **Question** | Does letting the planner choose the droplet's shape (3x3, 2x4, 4x2) as well as its route help on worn/blocked chips? |
| **Result** | Largest single gain of the project: 50 % blocked 137 vs 90 on time; 90 % blocked 220 vs 87 delivered; walls at 10 %: 258 vs 71. Reshaping without health gives no gain on soft chips. |
| **Type** | Positive result |
| **When** | Nov 2026 (phase: Reshaping) |
| **Scripts** | [`experiments/exp9_reshaping.py`](../../experiments/exp9_reshaping.py), [`experiments/exp9_summary.py`](../../experiments/exp9_summary.py) |
| **Library code** | [`medaroute/blockage.py`](../../medaroute/blockage.py) |
| **Results** | [`results/reshaping/`](../../results/reshaping/) |

## Notes added when the research was frozen (30 Dec 2026)

- **Novelty correction (8 Dec 2026).** The write-up below says no earlier work combines reshaping and health. A later literature check found that Elfar et al. (DATE 2021; IEEE TCAD 2022, formal synthesis) already include aspect-ratio morphing actions in a model whose move probabilities depend on electrode health, although they never evaluate whether morphing is used. The safe wording is in [`docs/research/novelty_check.md`](../research/novelty_check.md): this is the first work to make droplet shape an explicit, *evaluated* decision for avoiding degraded electrodes under graded health, and to show the gain needs both health and reshaping.
- **Physical caveat (Exp 30).** Exp 9's shapes (3x3, 2x4, 4x2) respect Elfar's 2:1 aspect-ratio rule but do not keep the droplet's volume (9 vs 8 electrodes). Treat Exp 9 as a shape-flexibility stress test; Experiment 10 introduces the volume-keeping droplet.

## Set-up, results and findings

On MEDA the same droplet can occupy a 3×3, 2×4 or 4×2 block of microelectrodes. A thin droplet can pass between blocked electrodes
where a 3×3 droplet cannot, or covers fewer blocked electrodes and so moves more reliably. [`exp9_reshaping.py`](../../experiments/exp9_reshaping.py)
adds the shape to the planner's state: **health-aware reshaping A\*** chooses route *and* shape to minimise expected routing time
(a move costs 1/p of the current footprint, a reshape takes one cycle and costs 1/p of the new footprint), and changes back to 3×3 at the goal.
**Reshaping A\*** may reshape but ignores health (every step costs 1).

Two chip models, 30×30, 300 tasks per level, three independent task sets (numbers are their mean; deadline = 1.5× the shortest route of a
droplet that may reshape, the same for every method):

*Soft:* the droplet may cover blocked electrodes; a move succeeds with probability = share of good electrodes under it (Experiment 6's model).

| Blocked | A\* deadline | Health-aware A\* deadline | **Health-aware reshaping A\* deadline** | A\* delivered | Health-aware A\* delivered | **Reshaping, delivered** |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 30% | 189 | 259 | **275** | 300 | 300 | 300 |
| 40% | 101 | 179 | **225** | 298 | 300 | 300 |
| 50% | 31 | 90 | **137** | 290 | 299 | 300 |
| 60% | 11 | 31 | **62** | 263 | 295 | 300 |
| 70% | 1 | 5 | **11** | 190 | 289 | 300 |
| 80% | 1 | 0 | 0 | 81 | 248 | **294** |
| 90% | 0 | 0 | 0 | 11 | 87 | **220** |

*Hard:* blocked electrodes are walls the droplet may never cover, and the good electrodes are partly worn (50% degradable, pre-aged).

| Blocked | A\* deadline | Health-aware A\* deadline | Reshaping A\* deadline | **Health-aware reshaping A\* deadline** | 3×3 can reach goal | **Reshaping can reach goal** |
|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| 4% | 179 | 220 | 205 | **274** | 294 | 300 |
| 8% | 99 | 118 | 206 | **268** | 209 | 299 |
| 10% | 61 | 71 | 201 | **258** | 123 | 293 |
| 12% | 45 | 50 | 184 | **230** | 79 | 268 |
| 15% | 18 | 19 | 126 | **165** | 30 | 197 |

<p align="center">
  <img src="../../results/reshaping/reshaping_summary_hard.png" width="100%" alt="Reshaping with blocked electrodes as walls">
</p>
<p align="center">
  <img src="../../results/reshaping/reshaping_example_soft.png" width="45%" alt="Example route with reshaping">
</p>

- **Health-aware reshaping wins at every blockage level in both chip models**, and the result holds on all three task sets
  (the error bars show the lowest and highest) and on a 12×12 chip ([`reshaping_results_soft_12.csv`](../../results/reshaping/reshaping_results_soft_12.csv):
  183 vs 76 delivered at 90% blocked).
- It is also faster on the tasks every method solved (first task set): 20.5 vs 22.1 cycles at 40% blocked, 31.5 vs 38.0 at 70%, 36.5 vs 46.0 at 80% (soft).
- **Health information and reshaping need each other.** In the soft model, reshaping without health never reshapes (it has no reason to) and equals A\*.
  In the hard model, reshaping alone opens routes, but health-aware reshaping meets the deadline on about 25–35% more tasks again.
- The droplet reshapes 3–9 times per task on heavily blocked chips, and almost never on lightly blocked ones (reshaping costs a cycle).

**Position in the literature.** Shape-changing routing on MEDA has been studied for speed (Shape-Dependent Velocity Based Droplet Routing,
IEEE Access 2022; Hamachiyo et al., Biosensors 2025), and health-aware routing for degraded electrodes (Elfar et al., DATE 2021/2022, TCAD 2023), but we
found no work that combines droplet reshaping with electrode health. Limitations of this first model: a 2×4 droplet covers 8 electrodes instead of 9,
the reshape is modelled as one actuation cycle, and droplet speed does not depend on its shape. Experiment 10 removes all three.

## Protocol as documented in the script

`experiments/exp9_reshaping.py`:

```text
Experiment 9 - Health-aware droplet reshaping (prototype).

A MEDA droplet can change its shape: the same liquid can sit on a 3x3, a 2x4
or a 4x2 block of microelectrodes. A thin droplet can slip between blocked
electrodes where a 3x3 droplet cannot. This experiment adds the droplet's
shape to the health-aware planner's state, so it can choose to reshape where
that makes the route faster, and change back to 3x3 before the goal.

Chip: each electrode blocked with probability b (10 ... 90 %), as in Experiment 6.
  soft : a move succeeds with probability = share of good electrodes under the droplet
  hard : the droplet may never cover a blocked electrode; the good electrodes are
         also partly worn (50 % degradable, pre-aged), so a move succeeds with
         probability = mean health under the droplet
Start and goal are 3x3 droplets. Reshaping takes one actuation cycle and
succeeds with probability = mean health of the new footprint.

Methods:
  A*                           3x3 only, shortest route
  Health-aware A*              3x3 only, fastest expected route (cost 1/p)
  Reshaping A*                 may reshape, shortest route (ignores health)
  Health-aware reshaping A*    may reshape, fastest expected route   <- new

Deadline: 1.5 x the shortest route of a droplet that may reshape (the same for
every method); "eventually" uses a 10x budget.

  python experiments/exp9_reshaping.py --mode soft
  python experiments/exp9_reshaping.py --mode hard
```

`experiments/exp9_summary.py`:

```text
Experiment 9 summary: combines the three independent task sets of exp9_reshaping.py
(--seed_offset 0, 1, 2) into one bar chart per chip model. Bars show the mean
number of successful tasks, the error bars the lowest and highest of the three.

  python experiments/exp9_summary.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp9_reshaping.py --mode soft   # 9: health-aware reshaping, 10–90% blocked (add --seed_offset 1 for new tasks) (~3 min)
python experiments/exp9_reshaping.py --mode hard --levels 0.02 0.04 0.06 0.08 0.1 0.12 0.15 0.2   # 9: same with blocked electrodes as walls (~3 min)
python experiments/exp9_reshaping.py --mode soft
python experiments/exp9_reshaping.py --mode hard
python experiments/exp9_summary.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp9_reshaping.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--levels` | `[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]` | float (nargs +) |  |
| `--mode` | `"soft"` | ["soft", "hard"] |  |
| `--n` | `300` | int |  |
| `--size` | `30` | int |  |
| `--slack` | `1.5` | float |  |
| `--seed_offset` | `0` | int | use a different set of chips and tasks |
| `--tag` | `None` |  | file-name tag (default: the mode) |
| `--out` | `os.path.join(HERE, "..", "results", "reshaping")` |  |  |

**`exp9_summary.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/reshaping/` (28 files): `reshaping_count_hard.png`, `reshaping_count_hard_s1.png`, `reshaping_count_hard_s2.png`, `reshaping_count_soft.png`, `reshaping_count_soft_12.png`, `reshaping_count_soft_s1.png`, `reshaping_count_soft_s2.png`, `reshaping_example_soft.png`, `reshaping_example_soft_12.png`, `reshaping_example_soft_s1.png`, `reshaping_example_soft_s2.png`, `reshaping_results_hard.csv`, `reshaping_results_hard_s1.csv`, `reshaping_results_hard_s2.csv`, `reshaping_results_soft.csv`, `reshaping_results_soft_12.csv`, `reshaping_results_soft_s1.csv`, `reshaping_results_soft_s2.csv`, `reshaping_steps_hard.png`, `reshaping_steps_hard_s1.png`, `reshaping_steps_hard_s2.png`, `reshaping_steps_soft.png`, `reshaping_steps_soft_12.png`, `reshaping_steps_soft_s1.png`, `reshaping_steps_soft_s2.png`, `reshaping_summary.csv`, `reshaping_summary_hard.png`, `reshaping_summary_soft.png`
