# Experiment 11: Chip lifetime with reshaping; wear anticipation (negative)

[<- Experiment 10](exp10.md) · [All experiments](README.md) · [Experiment 12 ->](exp12.md)

| | |
|---|---|
| **Question** | Over 1,000 back-to-back tasks on a wearing chip, does reshaping extend useful life, and does anticipating future wear help? |
| **Result** | Reshaping: 49 % of tasks on time vs 38 % (Shiro) vs 33 % (health-aware A*). Wear anticipation gave no gain (47 %); negative result. |
| **Type** | Positive and negative results |
| **When** | 30 Nov 2026 (phase: Reshaping) |
| **Scripts** | [`experiments/exp11_lifetime_wear.py`](../../experiments/exp11_lifetime_wear.py) |
| **Library code** | [`medaroute/shapes.py`](../../medaroute/shapes.py), [`medaroute/lifetime_wear.py`](../../medaroute/lifetime_wear.py) |
| **Results** | [`results/lifetime_wear/`](../../results/lifetime_wear/), [`results/lifetime_wear_elfar/`](../../results/lifetime_wear_elfar/) |

## Notes added when the research was frozen (30 Dec 2026)

- **Reproducibility note (Exp 26, 23 Dec 2026).** The stored wear-anticipation rows do not reproduce with the current code (Elfar wear: stored mean 26.8 %, re-run 21.5 %); every other router reproduces exactly. With the current code, wear anticipation under Elfar wear is no better than fixed-shape health-aware A*. Wear anticipation is dropped as a contribution (also worse on the benchmark track L, Exp 29).
- **Aspect-ratio caveat (Exp 26).** Under Elfar's 2:1 rule the reshaping gain over fixed-shape health-aware A* falls from +15.7 to +8.3 pts (simple wear) and from +8.7 to +2.9 pts (Elfar wear); still significant.

## Set-up, results and findings

[`exp11_lifetime_wear.py`](../../experiments/exp11_lifetime_wear.py): 10 fresh 30×30 chips (50% degradable electrodes) each run 1,000 back-to-back
tasks between 6 fixed sites, with the 12-electrode droplet of Experiment 10. Every time step a droplet spends on a move actuates (wears) the electrodes under it.
We also tested a **wear-anticipating** router: the controller estimates each electrode's decay factor from the health it senses and the number
of decay events its own actuations have caused, and adds a cost for using electrodes that are likely to wear fast (λ = 2, tuned on a separate chip).

| Router | Tasks meeting the deadline | Tasks before first failure | Success in the last 500 tasks |
|---|:---:|:---:|:---:|
| Health-aware A\* (fixed shape) | 33% | 26 | 18% |
| Velocity-aware routing [Shiro 2022] | 38% | 71 | 20% |
| **Health- and velocity-aware reshaping** | **49%** | 92 | **29%** |
| + wear anticipation | 47% | **95** | 28% |

<p align="center"><img src="../../results/lifetime_wear/lifetime_wear.png" width="95%" alt="Chip lifetime with reshaping"></p>

- Over a chip's life, health- and velocity-aware reshaping completes **47% more tasks than health-aware A\*** and 29% more than Shiro et al.
- **Wear anticipation did not help**: it beat the reactive router on only 3 of 10 chips, and is 1.5 points lower on average (within the spread).
  With fixed sites, most traffic must cross the same regions, and reacting to the sensed health already steers droplets away from worn electrodes.
  We report this as a negative result: anticipating wear needs either more freedom of where to route (e.g. moving the sites) or a better wear model.

## Protocol as documented in the script

`experiments/exp11_lifetime_wear.py`:

```text
Experiment 11 - Chip lifetime with reshaping, and wear-anticipating routing.

One chip runs many back-to-back tasks between 6 fixed sites (as in Experiment 3)
and wears out with use: half of the electrodes are degradable, each with a decay
factor in [0.6, 1.0]; every 50 actuation time steps its health is multiplied by
that factor. Droplets are the 12-electrode, shape-changing droplets of
Experiment 10 (speed depends on shape; see medaroute/shapes.py). A droplet
actuates the electrodes under it for every time step it spends on a move.

Routers:
  Health-aware A* (fixed shape)          reacts to the current health
  Velocity-aware routing [Shiro 2022]    reshaping, ignores health
  Health- and velocity-aware reshaping   Experiment 10's router
  + wear anticipation (new)              also avoids electrodes that are likely to
                                         wear fast. The controller estimates each
                                         electrode's decay factor from its own
                                         actuation history and the sensed health
                                         (d = health ** (1 / decay events so far)),
                                         and multiplies a step's cost by
                                         1 + lambda * mean(1 - d) over the footprint.

A task succeeds if the droplet arrives within 1.5x the least possible time.

  python experiments/exp11_lifetime_wear.py --chips 0 1      # one window per few chips
  python experiments/exp11_lifetime_wear.py --summary
Outputs: results/lifetime_wear/
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp11_lifetime_wear.py --chips 2 3 4 5 6 7 8 9 10 11 --tasks 1000 --lam 2   # 11: chip lifetime with reshaping (~3 min per chip)
#   (then --summary)
python experiments/exp11_lifetime_wear.py --chips 0 1      # one window per few chips
python experiments/exp11_lifetime_wear.py --summary
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp11_lifetime_wear.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--chips` | `[0]` | int (nargs +) |  |
| `--tasks` | `1500` | int |  |
| `--size` | `30` | int |  |
| `--lam` | `5.0` | float |  |
| `--slack` | `1.5` | float |  |
| `--summary` | `flag` |  |  |
| `--model` | `"simple"` | ["simple", "elfar"] | simple: this repo's decay model; elfar: D = tau ** (n / c) with Elfar et al.'s measured                      "parameters, frontier-set move success and a 3-bit health sensor (results_wear_elfar/) |
| `--out` | `None` |  |  |

## Result files in the repository

- `results/lifetime_wear/` (22 files): `chip10.csv`, `chip10_curves.npz`, `chip11.csv`, `chip11_curves.npz`, `chip2.csv`, `chip2_curves.npz`, `chip3.csv`, `chip3_curves.npz`, `chip4.csv`, `chip4_curves.npz`, `chip5.csv`, `chip5_curves.npz`, `chip6.csv`, `chip6_curves.npz`, `chip7.csv`, `chip7_curves.npz`, `chip8.csv`, `chip8_curves.npz`, `chip9.csv`, `chip9_curves.npz`, `lifetime_wear.png`, `summary.csv`
- `results/lifetime_wear_elfar/` (22 files): `chip10.csv`, `chip10_curves.npz`, `chip11.csv`, `chip11_curves.npz`, `chip2.csv`, `chip2_curves.npz`, `chip3.csv`, `chip3_curves.npz`, `chip4.csv`, `chip4_curves.npz`, `chip5.csv`, `chip5_curves.npz`, `chip6.csv`, `chip6_curves.npz`, `chip7.csv`, `chip7_curves.npz`, `chip8.csv`, `chip8_curves.npz`, `chip9.csv`, `chip9_curves.npz`, `lifetime_wear.png`, `summary.csv`
