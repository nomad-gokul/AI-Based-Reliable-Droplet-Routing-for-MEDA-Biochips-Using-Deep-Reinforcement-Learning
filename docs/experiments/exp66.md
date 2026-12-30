# Experiment 66: The bioassay track as chip life with 20 chips

[<- Experiment 65](exp65.md) · [All experiments](README.md) · [Experiment 67 ->](exp67.md)

| | |
|---|---|
| **In one line** | The bioassay track as chip life with 20 chips |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp66_assay_life.py`](../../experiments/exp66_assay_life.py) |
| **Results** | [`results/assay_life`](../../results/assay_life) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (31): the bioassay track as chip life with 20 chips (Experiment 66)

New variants A-pcr-c20 (30 runs), A-invitro-c20 and A-protein-c20 (10 runs): v1.0 assays and deadline on chips 0-19
(chips 0-4 reproduce the v1.0 board exactly). Runs before the first late run, mean over 20 chips:
  | track | ours | health-aware A* | Shiro 2022 | A* | ours minus health-aware A* (95 % CI over chips) | ratio |
  |---|---|---|---|---|---|---|
  | A-pcr | 13.2 | 11.5 | 9.8 | 7.7 | +1.70 [+1.10, +2.30] runs | 1.15 |
  | A-invitro | 3.0 | 3.0 | 2.5 | 1.9 | +0.05 [+0.00, +0.15] | 1.02 |
  | A-protein | 2.0 | 2.0 | 1.0 | 1.0 | +0.00 | 1.00 |
  | A-invitro-3x | 8.0 | 7.0 | 3.8 | 3.0 | +0.95 [+0.85, +1.00] runs | 1.13 |
  | A-protein-3x | 4.0 | 3.7 | 1.9 | 1.7 | +0.25 [+0.05, +0.45] runs | 1.07 |

What this says
- Scored as chip life with 20 chips, PCR separates the routers clearly: ours keeps the chip in service 15 % longer
  than health-aware A* (+1.7 runs), 35 % longer than Shiro 2022 and 71 % longer than A*.
- In-vitro and protein assays at the 1.5 x deadline wear the chip out after 2-3 runs for every health-aware router,
  so they cannot separate them; at 3 x (Exp 47) ours lasts 8.0 against 7.2 runs (in vitro) and 4.0 against 3.4
  (protein). With 20 chips at 3 x (A-*-3x-c20, 20 runs) both separate significantly: in vitro +0.95 runs (13 %),
  protein +0.25 runs (7 %). Proposal for v1.1: score track A as chip life over 20 chips, PCR at 1.5 x, the other
  two at 3 x.

Files: `medabench/tracks.py` (A-*-c20), `medabench/tasks/A-*-c20.json`, `experiments/exp66_assay_life.py`,
`results/assay_life/`, `results/benchmark/A-*-c20/`.

## Protocol as documented in the script

`experiments/exp66_assay_life.py`:

```text
Experiment 66: the bioassay track scored as chip life, with 20 chips.

A-pcr-c20 (30 runs), A-invitro-c20 and A-protein-c20 (10 runs each), and A-invitro-3x-c20 / A-protein-3x-c20
(3 x deadline, 20 runs): the v1.0 assays and deadline (1.5 x the ideal time, or 3 x) on 20 chips instead of 5, the schedule cut near the longest chip life of Exp 47. Metric: runs
before the first late run per chip; paired bootstrap over chips of our router against health-aware A*.
Chips 0-4 are the frozen A chips, so their numbers must equal the v1.0 board's.

    python experiments/exp66_assay_life.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp66_assay_life.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp66_assay_life.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/assay_life` (8 files): `SUMMARY.md`, `SUMMARY_30x60.md`, `SUMMARY_30x60_ds.md`, `SUMMARY_prior_objective.md`, `SUMMARY_prior_ties.md`, `SUMMARY_real_meanhealth.md`, `SUMMARY_s48.md`, `SUMMARY_ties_wear_off.md`
