# Experiment 10: Comparison with published MEDA routers, realistic droplet

[<- Experiment 9](exp09.md) · [All experiments](README.md) · [Experiment 11 ->](exp11.md)

| | |
|---|---|
| **Question** | With a volume-preserving droplet and shape-dependent speed, does health- and velocity-aware reshaping beat Keszocze 2017 and Shiro 2022 reimplemented on the same chips? |
| **Result** | Beats both at every blockage level in both chip models on all 3 task sets (40 % blocked: 125 vs 79 Shiro vs 46 Keszocze; health-aware A* 92). Lead over Shiro is only 6-12 % with walls. |
| **Type** | Positive result |
| **When** | 30 Nov 2026 (phase: Reshaping) |
| **Scripts** | [`experiments/exp10_published_baselines.py`](../../experiments/exp10_published_baselines.py) |
| **Library code** | [`medaroute/shapes.py`](../../medaroute/shapes.py), [`medaroute/blockage.py`](../../medaroute/blockage.py) |
| **Results** | [`results/published_baselines/`](../../results/published_baselines/), [`results/published_baselines_elfar/`](../../results/published_baselines_elfar/) |

## Notes added when the research was frozen (30 Dec 2026)

- **Aspect-ratio caveat (Exp 26).** The 12-electrode shape library allows 2x6 and 6x2 (aspect ratio 3). Elfar et al. (TCAD 2022) limit droplets to 2:1. Under 2:1 the reshaping gain roughly halves; see [Experiment 26](exp26.md).

## Set-up, results and findings

[`exp10_published_baselines.py`](../../experiments/exp10_published_baselines.py) and [`medaroute/shapes.py`](../../medaroute/shapes.py) make the droplet model
follow the MEDA literature and compare against two published routers, reimplemented inside our simulator so that all
routers run on exactly the same chips and tasks:

| Model element | Source |
|---|---|
| The droplet keeps its volume: 12 electrodes as 3×4, 4×3, 2×6 or 6×2 (aspect ratio ≤ 3) | shape library of Keszocze et al. (ASP-DAC 2017), volume conservation of Shiro et al. |
| One step moves every edge of the droplet by at most one electrode, so a reshape can also shift it | Keszocze et al. 2017, constraint (1) |
| Speed depends on shape: a horizontal move takes *w* time steps, a vertical one *h*, a diagonal one max(*w*, *h*) | Shiro et al. (IEEE Access 2022), formula 10 of the Biosensors 2025 follow-up |
| A reshape takes max(*w′*, *h′*) time steps of the new shape | our conservative choice (the papers' morph formula is ambiguous) |
| A move succeeds with probability = mean health under the droplet; a failed attempt costs its full time | this project / Elfar et al. |

Routers (each is solved *exactly* for its own cost model with A\*, so the published methods are given their best possible result):

| Router | Reshaping | Shape-dependent speed | Electrode health |
|---|:---:|:---:|:---:|
| A\* (fixed 3×4 shape) | | | |
| Health-aware A\* (fixed shape) | | | ✓ |
| **Exact MEDA routing** (Keszocze et al., ASP-DAC 2017): fewest steps | ✓ | | |
| **Velocity-aware routing** (Shiro et al., IEEE Access 2022): least time | ✓ | ✓ | |
| **Health- and velocity-aware reshaping (new)**: least expected time, duration ÷ p | ✓ | ✓ | ✓ |

Deadline: 1.5× the least possible time on that chip (ignoring health), the same for every router. 30×30 chips, 300 tasks per level,
mean of 3 independent task sets. Tasks meeting the deadline (soft blockage) / delivered eventually:

| Blocked | A\* | Health-aware A\* | Keszocze 2017 | Shiro 2022 | **New** |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 20% | 189 / 300 | 240 / 300 | 189 / 300 | 265 / 300 | **283** / 300 |
| 30% | 111 / 300 | 166 / 300 | 111 / 300 | 179 / 300 | **226** / 300 |
| 40% | 46 / 300 | 92 / 300 | 46 / 300 | 79 / 300 | **125** / 300 |
| 50% | 19 / 299 | 36 / 300 | 19 / 299 | 31 / 299 | **50** / 300 |
| 70% | 0 / 244 | 2 / 292 | 0 / 244 | 0 / 247 | **3 / 299** |
| 80% | 0 / 131 | 1 / 278 | 0 / 131 | 0 / 129 | **1 / 294** |
| 90% | 0 / 12 | 0 / 104 | 0 / 12 | 0 / 17 | **0 / 162** |

With blocked electrodes as walls (good electrodes partly worn), tasks meeting the deadline:

| Blocked | A\* | Health-aware A\* | Keszocze 2017 | Shiro 2022 | **New** |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 2% | 138 | 186 | 140 | 204 | **228** |
| 6% | 103 | 124 | 140 | 202 | **218** |
| 10% | 42 | 49 | 111 | 154 | **165** |
| 15% | 12 | 14 | 37 | 50 | **53** |

<p align="center"><img src="../../results/published_baselines/published_baselines_soft.png" width="100%" alt="New router vs published MEDA routers, soft blockage"></p>
<p align="center"><img src="../../results/published_baselines/published_baselines_hard.png" width="100%" alt="New router vs published MEDA routers, walls"></p>

- **The new router beats both published routers at every blockage level, in both chip models, on all three task sets**, and it is the
  fastest on the tasks every router solved (e.g. 74.8 vs 83.6 time steps for Shiro et al. at 40% blocked, soft).
- With the realistic droplet the gains are smaller than in Experiment 9, because Shiro et al.'s router already exploits shape-dependent
  speed. The gain over it is largest where health matters: +58% deadline successes at 40% blocked (soft), 9.5× more deliveries at 90%.
  With walls, where geometry dominates, it is 6–12% over Shiro et al.
- On soft chips Keszocze et al.'s fewest-steps router never reshapes (it has no reason to) and equals A\*.
- Reimplementation notes: the published methods are re-solved exactly (A\*/Dijkstra) for one droplet, which gives the same optimum as their
  SMT / integer-programming formulations; Keszocze et al.'s safety margin around blockages is set to 0, because our blockages are single
  scattered electrodes rather than rectangular modules. Results of their original benchmarks are not reproduced here.

## Protocol as documented in the script

`experiments/exp10_published_baselines.py`:

```text
Experiment 10 - Health-aware reshaping vs published MEDA routers, with a
volume-preserving droplet whose speed depends on its shape.

Droplet: 12 electrodes; shapes 3x4, 4x3, 2x6, 6x2 (same volume, aspect ratio <= 3).
One step moves every edge by at most one electrode (Keszocze et al., ASP-DAC 2017).
Speed (Shiro et al., IEEE Access 2022): a horizontal move takes w time steps, a
vertical one h, a diagonal one max(w, h); a reshape max(w', h').
A move succeeds with probability = mean health under the droplet.
See medaroute/shapes.py for the details.

Routers (each is the exact optimum of its own cost model, found with A*/Dijkstra):
  A* (fixed shape)                     fewest steps, 3x4 only
  Health-aware A* (fixed shape)        least expected steps (1/p), 3x4 only
  Exact MEDA routing [Keszocze 2017]   fewest steps, with reshaping; health and speed ignored
  Velocity-aware routing [Shiro 2022]  least time with reshaping and shape-dependent speed; health ignored
  Health- and velocity-aware reshaping least expected time: duration / p   <- new

Chips as in Experiment 9 (30x30): soft (blocked electrodes have health 0 but may be
covered) or hard (blocked electrodes are walls; good ones partly worn).
Deadline: 1.5 x the least possible time on the chip (velocity model, health
ignored), the same for every router; "eventually" uses 10x.

  python experiments/exp10_published_baselines.py --mode soft --seed_offset 0
  python experiments/exp10_published_baselines.py --summary
Outputs: results/published_baselines/
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp10_published_baselines.py --mode soft --seed_offset 0   # 10: new router vs published routers (~3 min per run)
#   (then --mode hard, offsets 1 and 2, and --summary)
python experiments/exp10_published_baselines.py --model elfar ...   # 14: Experiments 10 and 11 under Elfar et al.'s degradation model (as above)
#   / exp11_lifetime_wear.py --model elfar ...
python experiments/exp10_published_baselines.py --mode soft --seed_offset 0
python experiments/exp10_published_baselines.py --summary
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp10_published_baselines.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--mode` | `"soft"` | ["soft", "hard"] |  |
| `--levels` | `None` | float (nargs +) |  |
| `--n` | `300` | int |  |
| `--size` | `30` | int |  |
| `--volume` | `12` | int |  |
| `--slack` | `1.5` | float |  |
| `--seed_offset` | `0` | int |  |
| `--summary` | `flag` |  | combine finished runs into charts |
| `--model` | `"mean"` | ["mean", "elfar"] | move success: mean health under the droplet, or Elfar et al.'s frontier-set model                      "with a 3-bit health sensor (results go to results/published_baselines_elfar/) |
| `--out` | `None` |  |  |

## Result files in the repository

- `results/published_baselines/` (9 files): `published_baselines_hard.png`, `published_baselines_soft.png`, `results_hard_s0.csv`, `results_hard_s1.csv`, `results_hard_s2.csv`, `results_soft_s0.csv`, `results_soft_s1.csv`, `results_soft_s2.csv`, `summary.csv`
- `results/published_baselines_elfar/` (9 files): `published_baselines_hard.png`, `published_baselines_soft.png`, `results_hard_s0.csv`, `results_hard_s1.csv`, `results_hard_s2.csv`, `results_soft_s0.csv`, `results_soft_s1.csv`, `results_soft_s2.csv`, `summary.csv`
