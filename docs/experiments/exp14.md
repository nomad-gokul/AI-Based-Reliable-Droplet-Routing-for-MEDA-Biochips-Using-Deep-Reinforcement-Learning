# Experiment 14: Published degradation model and published bioassays

[<- Experiment 13](exp13.md) · [All experiments](README.md) · [Experiment 15 ->](exp15.md)

| | |
|---|---|
| **Question** | Does the ranking hold under Elfar et al.'s degradation model and on published bioassays (in-vitro, protein, PCR)? |
| **Result** | Ranking holds and margins grow (30 % blocked: 140 vs 61 on time). Bioassays: most completed runs on every assay, but absolute numbers are small because fixed module sites wear out within a few runs. |
| **Type** | Positive result |
| **When** | 1 Dec 2026 (phase: Realism) |
| **Scripts** | [`experiments/exp14_bioassays.py`](../../experiments/exp14_bioassays.py), [`experiments/exp10_published_baselines.py`](../../experiments/exp10_published_baselines.py), [`experiments/exp11_lifetime_wear.py`](../../experiments/exp11_lifetime_wear.py) |
| **Library code** | [`medaroute/shapes.py`](../../medaroute/shapes.py) (FrontierChip) |
| **Results** | [`results/published_baselines_elfar/`](../../results/published_baselines_elfar/), [`results/lifetime_wear_elfar/`](../../results/lifetime_wear_elfar/), [`results/bioassays/`](../../results/bioassays/) |

## Notes added when the research was frozen (30 Dec 2026)

- The published-degradation part re-runs Experiments 10 and 11 with `--model elfar` (same options otherwise: `--mode soft` and `--mode hard`, `--seed_offset 0 1 2`, then `--summary`; lifetime `--chips 2 ... 11 --tasks 1000`). Results go to `results/published_baselines_elfar/` and `results/lifetime_wear_elfar/`.
- The UCR MFSimStatic assay files are downloaded on first use (academic licence) and are not redistributed in this repository.

## Set-up, results and findings

**Published degradation model.** [`medaroute/shapes.py`](../../medaroute/shapes.py) (`FrontierChip`) implements the MEDA model of Elfar et al.
(DATE 2021; IEEE TCAD 2023): electrode health *D* = τ^(*n*/*c*) after *n* actuations, with τ ∈ [0.5, 0.7] and *c* ∈ [500, 800]
(estimated by Elfar et al. from electrode degradation they monitored on PCB-based digital microfluidic chips).
A step succeeds with probability equal to the mean health of its *frontier set*, the electrodes that pull the droplet; a diagonal move needs
both of its frontier sets. The router senses health through a 3-bit sensor. Experiments 10 and 11 were rerun with it
(`--model elfar`; results in [`results/published_baselines_elfar/`](../../results/published_baselines_elfar/) and
[`results/lifetime_wear_elfar/`](../../results/lifetime_wear_elfar/)).

Tasks meeting the deadline / delivered eventually, mean of 3 task sets of 300 (soft blockage):

| Blocked | A\* | Health-aware A\* | Keszocze 2017 | Shiro 2022 | **New** |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 10% | 156 / 294 | 270 / 300 | 156 / 294 | 258 / 298 | **294 / 300** |
| 20% | 42 / 264 | 176 / 300 | 42 / 264 | 146 / 281 | **243 / 300** |
| 30% | 11 / 186 | 77 / 300 | 11 / 186 | 61 / 234 | **140 / 300** |
| 40% | 2 / 106 | 27 / 300 | 2 / 106 | 19 / 164 | **43 / 300** |
| 60% | 0 / 8 | 0 / 276 | 0 / 8 | 1 / 34 | **1 / 297** |
| 80% | 0 / 0 | 0 / 10 | 0 / 0 | 0 / 0 | **0 / 120** |

<p align="center"><img src="../../results/published_baselines_elfar/published_baselines_soft.png" width="100%" alt="Published routers under Elfar et al.'s model"></p>

- The ranking holds, and the margins grow: at 30% blocked 140 vs 61 tasks meet the deadline (Shiro et al.); at 80% blocked 120 tasks are
  delivered against at most 10 for any other router. With walls the new router leads Shiro et al. by 44–72% at 2–12% blocked
  (e.g. 146 vs 85 at 2%, [`published_baselines_hard.png`](../../results/published_baselines_elfar/published_baselines_hard.png)).
- Chip lifetime under this model (10 chips, 1,000 tasks): **29.7%** of tasks meet the deadline with the new router, against 22.4% (Shiro et al.)
  and 21.0% (health-aware A\*); first failure at task 105 vs 85 and 38. Wear anticipation was again worse (26.8%, better on 0 of 10 chips).

**Published bioassays.** [`exp14_bioassays.py`](../../experiments/exp14_bioassays.py) runs the multiplexed in-vitro diagnostics (4 samples × 4
reagents), protein and PCR benchmark assays of the UCR DMFB synthesis simulator ([MFSimStatic](https://github.com/UCRMicrofluidics/MFSimStatic),
downloaded on first use, academic licence) on a 24×24 MEDA chip with the published degradation model. Each assay runs again and again on the
same chip, as in Elfar et al.'s probability-of-success experiments. A run succeeds if it finishes within 1.5× its ideal time. Reservoirs,
mixers and detectors have a fixed layout, and operations run in graph order, one transport at a time, the same for every router.

| Successful runs per chip (mean of 5 chips) | A\* | Health-aware A\* | Keszocze 2017 | Shiro 2022 | **New** |
|---|:---:|:---:|:---:|:---:|:---:|
| In-vitro, 64 transports per run (of 60 runs) | 2.0 | 2.8 | 2.0 | 2.8 | **3.6** |
| Protein, 107 transports per run (of 60 runs) | 1.0 | **2.0** | 1.0 | 1.0 | **2.0** |
| PCR, 14 transports per run (of 150 runs) | 7.2 | 11.8 | 7.2 | 11.0 | **14.8** |

<p align="center"><img src="../../results/bioassays/bioassays.png" width="100%" alt="Published bioassays on a degrading chip"></p>

- The new router completes the most runs on every assay: 25–29% more than the best other router on in-vitro and PCR; on protein it ties health-aware A\*.
- **Realistic caveat:** the absolute numbers are small. Under the published wear rates the large assays wear out the electrodes at the fixed module
  sites within a few runs for every router, because every transport ends at the same few sites. The original benchmark placements are not public,
  so the layout is ours; moving modules between runs would be the obvious remedy and is a synthesis question, not a routing one.

**Paper draft:** [`paper/draft.md`](../../paper/draft.md) summarises Experiments 7–14 as a short paper (problem, gap, method, comparison with
Keszocze 2017 and Shiro 2022, lifetime, multi-droplet and bioassay results, negative results, limitations).

## Protocol as documented in the script

`experiments/exp14_bioassays.py`:

```text
Experiment 14 - Published bioassays on a degrading MEDA chip.

Bioassays: the benchmark sequencing graphs distributed with the UCR DMFB static
synthesis simulator (MFSimStatic, github.com/UCRMicrofluidics), the standard
benchmarks of DMFB/MEDA synthesis papers:
  in-vitro   Multiplexed in-vitro diagnostics, 4 samples x 4 reagents (B2/InVitro_Ex5_4s_4r)
  protein    Protein (Bradford) assay with serial dilution (B3/MixSplit/Protein)
  pcr        PCR mixing tree (B1/MixSplit/PCR)
The files are downloaded into data/assays/ on first use (academic non-commercial
licence; they are not redistributed in this repository).

Chip: Elfar et al.'s degradation model (D = tau ** (n / c), tau in [0.5, 0.7],
c in [500, 800]; frontier-set move success; 3-bit health sensor), 12-electrode
shape-changing droplets with shape-dependent speed (medaroute/shapes.py).

Synthesis (the same for every router): one reservoir per fluid on the chip edge,
4 mixer sites and 2 detector sites inside, one output port; operations run in the
order of the graph, one droplet transport at a time. A MIX merges its two input
droplets at a free mixer, a SPLIT leaves two droplets at its site, DETECT holds
the droplet at a detector, OUTPUT sends it to the output port. Mixing and
detecting take 5 time steps and actuate the module electrodes. All droplets are
routed as 12-electrode droplets (volume changes from mixing are not modelled).

The bioassay is run again and again on the same chip, as in Elfar et al.'s
probability-of-success experiments. A run succeeds if it finishes within
1.5x its ideal time (every transport at its least possible time on a fresh chip,
plus operation times); a transport that cannot finish within 10x its least time
aborts the run.

  python experiments/exp14_bioassays.py --assay invitro --chips 0
  python experiments/exp14_bioassays.py --summary
Outputs: results/bioassays/
```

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
python experiments/exp14_bioassays.py --assay invitro --chips 0   # 14: published bioassays on a degrading chip (~10–15 min per chip)
#   (also protein, pcr --runs 150; then --summary)
python experiments/exp14_bioassays.py --assay invitro --chips 0
python experiments/exp14_bioassays.py --summary
python experiments/exp10_published_baselines.py --mode soft --seed_offset 0   # 10: new router vs published routers (~3 min per run)
#   (then --mode hard, offsets 1 and 2, and --summary)
python experiments/exp10_published_baselines.py --model elfar ...   # 14: Experiments 10 and 11 under Elfar et al.'s degradation model (as above)
#   / exp11_lifetime_wear.py --model elfar ...
python experiments/exp10_published_baselines.py --mode soft --seed_offset 0
python experiments/exp10_published_baselines.py --summary
python experiments/exp11_lifetime_wear.py --chips 2 3 4 5 6 7 8 9 10 11 --tasks 1000 --lam 2   # 11: chip lifetime with reshaping (~3 min per chip)
#   (then --summary)
python experiments/exp11_lifetime_wear.py --chips 0 1      # one window per few chips
python experiments/exp11_lifetime_wear.py --summary
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp14_bioassays.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--assay` | `"invitro"` | list(ASSAYS) |  |
| `--chips` | `[0]` | int (nargs +) |  |
| `--runs` | `60` | int |  |
| `--size` | `24` | int |  |
| `--slack` | `1.5` | float |  |
| `--op_time` | `5` | int |  |
| `--summary` | `flag` |  |  |
| `--out` | `os.path.join(ROOT, "results", "bioassays")` |  |  |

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

- `results/published_baselines_elfar/` (9 files): `published_baselines_hard.png`, `published_baselines_soft.png`, `results_hard_s0.csv`, `results_hard_s1.csv`, `results_hard_s2.csv`, `results_soft_s0.csv`, `results_soft_s1.csv`, `results_soft_s2.csv`, `summary.csv`
- `results/lifetime_wear_elfar/` (22 files): `chip10.csv`, `chip10_curves.npz`, `chip11.csv`, `chip11_curves.npz`, `chip2.csv`, `chip2_curves.npz`, `chip3.csv`, `chip3_curves.npz`, `chip4.csv`, `chip4_curves.npz`, `chip5.csv`, `chip5_curves.npz`, `chip6.csv`, `chip6_curves.npz`, `chip7.csv`, `chip7_curves.npz`, `chip8.csv`, `chip8_curves.npz`, `chip9.csv`, `chip9_curves.npz`, `lifetime_wear.png`, `summary.csv`
- `results/bioassays/` (17 files): `bioassays.png`, `invitro_chip0.csv`, `invitro_chip1.csv`, `invitro_chip2.csv`, `invitro_chip3.csv`, `invitro_chip4.csv`, `pcr_chip0.csv`, `pcr_chip1.csv`, `pcr_chip2.csv`, `pcr_chip3.csv`, `pcr_chip4.csv`, `protein_chip0.csv`, `protein_chip1.csv`, `protein_chip2.csv`, `protein_chip3.csv`, `protein_chip4.csv`, `summary.csv`
