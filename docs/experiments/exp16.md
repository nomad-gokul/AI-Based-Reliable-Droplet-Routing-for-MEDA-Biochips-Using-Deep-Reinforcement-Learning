# Experiment 16: Chip-lifetime benchmark and wear-aware A*

[<- Experiment 15](exp15.md) · [All experiments](README.md) · [Experiment 17 ->](exp17.md)

| | |
|---|---|
| **Question** | Can a router keep the chip usable longer by planning for the wear its own routes cause? |
| **Result** | Wear-aware A* matches health-aware A* (0.715 vs 0.716); even knowing the true decay factors gains < 1 pt. 57 % of the lost success is at the fixed sites' own electrodes, which no route can avoid. Negative for routing; the lever is moving the sites. |
| **Type** | Negative result |
| **When** | 1 Dec 2026 (phase: Lifetime) |
| **Scripts** | [`experiments/exp16_lifetime_benchmark.py`](../../experiments/exp16_lifetime_benchmark.py) |
| **Library code** | [`medaroute/lifetime.py`](../../medaroute/lifetime.py), [`medaroute/routers.py`](../../medaroute/routers.py) |
| **Results** | [`results/exp16/`](../../results/exp16/) |

## Notes added when the research was frozen (30 Dec 2026)

- First called "Experiment 8" on a separate branch; renumbered to 16 (PR #13). Results moved from `results/exp8/` to `results/exp16/`.

## Set-up, results and findings

Can a router keep the chip usable for longer by planning for the wear its own routes cause? A fresh 30×30 chip
(50% degradable) runs 3,000 tasks between 6 fixed sites with a 1.5× deadline: the same 10 chips and task sequences
as Experiment 3, now run through the reusable benchmark in [`medaroute/lifetime.py`](../../medaroute/lifetime.py).
"Usable life" is the number of tasks until the rolling success rate over 100 tasks first drops below 70%.

**Wear-aware A\*** ([`medaroute/routers.py`](../../medaroute/routers.py)) charges each position for the wear the droplet
will cause there as well as for its expected time. The controller drives every electrode, so it knows how often each
one has been actuated; after k wear events an electrode's health is decay^k, so its decay factor can be estimated as
health^(1/k). Electrodes that are still at full health after a wear event are recognised as never degrading, and
routes are steered onto them. A time budget lets it detour only when the deadline leaves slack. Its settings were
chosen on 4 separate validation chips.

| Router (10 chips × 3,000 tasks) | Overall success | Usable life (tasks) | Blocked electrodes at the end |
|---|:---:|:---:|:---:|
| A\* | 0.472 ± 0.050 | 682 | 15.9% |
| Health-aware A\* | 0.716 ± 0.037 | 1324 | 14.1% |
| **Wear-aware A\*** | 0.715 ± 0.041 | 1396 | 13.9% |
| Wear-aware A\* with the true decay factors (analysis only) | 0.722 ± 0.039 | 1411 | 13.5% |

<p align="center"><img src="../../results/exp16/exp16_routers.png" width="95%" alt="Lifetime: rolling success and blocked electrodes over time"></p>

- **Wear-aware routing barely changes chip life.** Wear-aware A\* matches health-aware A\* (0.715 vs 0.716), and even
  the version that knows every electrode's true decay factor gains less than 1 point (0.722). The blocked percentage
  grows almost identically for all three (right).

**Why: the chip wears out where no router can avoid it.** Every task starts and ends on one of the 6 sites, so the
electrodes at and around the sites are used by every route. Making them wear-free shows how much of the lost
lifetime they account for (health-aware A\*, same chips):

| Electrodes made wear-free | Overall success | Usable life (tasks) |
|---|:---:|:---:|
| None (normal chip) | 0.716 | 1324 |
| The sites' own electrodes (within 1 cell) | 0.879 | 2655 |
| Within 2 cells of each site | 0.956 | 3000 |
| Within 4 cells of each site | 0.998 | 3000 |

<p align="center"><img src="../../results/exp16/exp16_sites.png" width="80%" alt="Lifetime vs electrodes made wear-free around the sites"></p>

- Of the success health-aware A\* loses over 3,000 tasks (1 − 0.716), the sites' own electrodes (r = 1), which no
  route can avoid, account for 57%, and the ring around them (r = 2), which routes could at most spread over,
  for another 27%.
- So on this benchmark a better *router* has little room. The lever is *where the sites are*: on a MEDA chip
  mixing can happen anywhere, so moving mixer sites off worn electrodes is a scheduling decision that routing
  cannot make.

**The learned agents of Experiment 15** (trained on single tasks, not for lifetime), on a 12×12 version of the
benchmark with 4 sites (10 chips × 1,000 tasks):

| Router | Overall success | Usable life (tasks) |
|---|:---:|:---:|
| A\* | 0.670 | 487 |
| Health-aware A\* | 0.782 | 674 |
| Wear-aware A\* | 0.783 | 696 |
| PPO, Experiment 4 recipe | 0.632 | 446 |
| Imitation + fine-tuning, **with** health map (2 seeds) | 0.738 | 591 |
| Imitation + fine-tuning, without health map (2 seeds) | 0.633 | 442 |

<p align="center"><img src="../../results/exp16/exp16_agents.png" width="60%" alt="Experiment 15 agents on the lifetime benchmark"></p>

- The ranking of Experiment 15 carries over to a wearing chip: the agent that sees the health map stays about
  10 points ahead of the same agent without it, and about 4 points behind health-aware A\*.

## Protocol as documented in the script

`experiments/exp16_lifetime_benchmark.py`:

```text
Experiment 16 - Chip-lifetime benchmark: can a router keep the chip usable for longer?

A fresh chip runs 3,000 tasks between 6 fixed sites (Experiment 3's chips and task
sequences) and wears out as it is used. Parts (--part):

  routers : A*, health-aware A*, wear-aware A* (charges routes for the wear they cause,
            estimated from actuation counts and observed health) and, for analysis only,
            wear-aware A* that knows the true decay factors (an optimistic bound for
            wear-aware routing). Records success and how the chip wears over time.
  sites   : the same chips with the electrodes within r cells of the fixed sites made
            wear-free (r = 0, 1, 2, 4): how much of the lost lifetime comes from the
            sites, which every task must start and end on?
  agents  : the trained PPO agents of Experiment 15 on a 12x12 lifetime benchmark with 4 sites (needs
            their models in results/exp15/runs/, which are not committed).

Wear-aware A*'s settings (lam = 1, budget 0.3) were chosen on separate validation chips
(seeds 900-903), not on these test chips.

  python experiments/exp16_lifetime_benchmark.py --part routers      # ~4 min on 4 cores
  python experiments/exp16_lifetime_benchmark.py --part sites        # ~4 min
  python experiments/exp16_lifetime_benchmark.py --part agents       # ~5 min
Outputs: results/exp16/
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp16_lifetime_benchmark.py --part routers   # 16: A, health-aware A, wear-aware A (10 chips × 3,000 tasks) (~4 min)
python experiments/exp16_lifetime_benchmark.py --part sites   # 16: how much lifetime is lost at the fixed sites (~4 min)
python experiments/exp16_lifetime_benchmark.py --part agents   # 16: Experiment 15's agents on a 12×12 lifetime benchmark (needs their models) (~5 min)
python experiments/exp16_lifetime_benchmark.py --part routers      # ~4 min on 4 cores
python experiments/exp16_lifetime_benchmark.py --part sites        # ~4 min
python experiments/exp16_lifetime_benchmark.py --part agents       # ~5 min
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp16_lifetime_benchmark.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--part` | `"routers"` | ["routers", "sites", "agents"] |  |
| `--chips` | `10` | int |  |
| `--tasks` | `None` | int | default 3000 (30x30) or 1000 (agents, 12x12) |
| `--slack` | `1.5` | float |  |
| `--workers` | `4` | int |  |
| `--window` | `100` | int |  |
| `--out` | `os.path.join(HERE, "..", "results", "exp16")` |  |  |

## Result files in the repository

- `results/exp16/` (9 files): `exp16_agents.csv`, `exp16_agents.png`, `exp16_agents_summary.csv`, `exp16_routers.csv`, `exp16_routers.png`, `exp16_routers_summary.csv`, `exp16_sites.csv`, `exp16_sites.png`, `exp16_sites_summary.csv`
