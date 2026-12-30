# Experiment 50: Dice against tasks

[<- Experiment 49](exp49.md) · [All experiments](README.md) · [Experiment 51 ->](exp51.md)

| | |
|---|---|
| **In one line** | Dice against tasks |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp50_dice.py`](../../experiments/exp50_dice.py) |
| **Library code** | [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/dice`](../../results/dice), [`results/assay_deadline`](../../results/assay_deadline) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (14): dice against tasks (Experiment 50); the bin-midpoint router on the bioassays

Experiment 50 (our router and health-aware A*, 5 dice seeds per task, medium + hard settings of V-soft and V-hard)
  | track | lead, 1 die | lead, mean of 5 dice | CI width 1 / 5 dice | per-task variance from dice |
  |---|---|---|---|---|
  | V-soft | +9.6 [+7.2, +11.9] | +8.4 [+7.1, +9.6] | 4.7 / 2.5 pts | 90 % |
  | V-hard | +13.9 [+12.2, +15.7] | +14.5 [+13.2, +15.7] | 3.5 / 2.5 pts | 58 % |
- On soft chips almost all of the per-task variance of the lead comes from the move-outcome dice, not from the
  chips: 5 dice per task halve the CI width, which 300 more tasks would not do as cheaply (Exp 40). The lead with 5
  dice (+8.4) lies inside the 1-die interval.
- Benchmark recommendation for v1.1: score each task with several dice seeds (frozen per task, as now), at least on
  the soft tracks; the scorer already pairs per task, so this only changes the runner.

Bioassays with the bin-midpoint router (3-bit sensor, Elfar model): within 0.4 pts of the plain router at every
deadline (PCR 8.8 / 13.7 / 18.7 % against 9.2 / 13.9 / 18.4 %), as expected at 3 bits (Exp 49).

Files: `experiments/exp50_dice.py`, `results/dice/`, `results/assay_deadline/` (updated), `results/benchmark/A-*/hv-reshaping-mid.*`.

## Protocol as documented in the script

`experiments/exp50_dice.py`:

```text
Experiment 50: how much of the benchmark's uncertainty comes from the move-outcome dice?

Each frozen task has one dice seed. Here our router and health-aware A* are run on V-soft and V-hard with
5 dice seeds per task (seed + 1 is the benchmark's own; the others add multiples of 10^7). For the headline
lead we compare the 95 % paired bootstrap CI over tasks with 1 die and with the mean of 5 dice per task,
and split the variance of the per-task lead into a between-task and a within-task (dice) part.

    python experiments/exp50_dice.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp50_dice.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp50_dice.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/dice` (2 files): `SUMMARY.md`, `SUMMARY_design.md`
- `results/assay_deadline` (11 files): `A-invitro-2x_jobs.csv`, `A-invitro-3x_jobs.csv`, `A-invitro_jobs.csv`, `A-pcr-2x_jobs.csv`, `A-pcr-3x_jobs.csv`, `A-pcr_jobs.csv`, `A-protein-2x_jobs.csv`, `A-protein-3x_jobs.csv`, `A-protein_jobs.csv`, `SUMMARY.md`, `runs_per_chip.md`
