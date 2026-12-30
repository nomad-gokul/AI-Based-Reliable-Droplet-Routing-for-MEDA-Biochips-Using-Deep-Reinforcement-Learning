# Experiment 47: Bioassay run deadline

[<- Experiment 46](exp46.md) · [All experiments](README.md) · [Experiment 48 ->](exp48.md)

| | |
|---|---|
| **In one line** | Bioassay run deadline |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp47_assay_deadline.py`](../../experiments/exp47_assay_deadline.py) |
| **Library code** | [`medaroute/seq_scoring.py`](../../medaroute/seq_scoring.py) |
| **Results** | [`results/assay_deadline`](../../results/assay_deadline) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (9): bioassay run deadline (Experiment 47)

The three assays again with 2x and 3x run deadlines (tracks A-*-2x, A-*-3x; `Track.slack`), 5 routers, 5 chips.
- PCR: on-time runs rise with the deadline for every router (ours 9.2 / 13.9 / 18.4 %; health-aware A* 8.1 / 12.5 /
  16.9 %), and our lead stays small but significant at every deadline (+1.1, +1.3, +1.5 pts; runs before the first
  late run 13.8 / 20.8 / 27.2 against 11.8 / 18.6 / 25.2).
- In-vitro and protein: few runs succeed even at 3x (ours 13.3 % and 6.7 %); our lead is significant only at 3x
  (+1.3, +1.0). Shiro 2022 and A* fall further behind as the deadline grows (-6.0 to -7.3 at 3x), since a longer
  deadline lets health-aware routers save worn chips that shape-only routing cannot.
- Reading: track A is limited by chip wear, not by the deadline. With Elfar et al.'s degradation parameters
  (tau 0.5-0.7, c 500-800) a 24 x 24 chip carries only about 3 to 27 runs before the first late one for any router.
  For the benchmark, track A should be scored on runs before the first failure (a lifetime measure), with the 1.5x
  on-time share reported alongside; the deadline itself barely changes the order.

Files: `medabench/tracks.py` (Track.slack), `experiments/exp47_assay_deadline.py`, `results/assay_deadline/`.

## Protocol as documented in the script

`experiments/exp47_assay_deadline.py`:

```text
Experiment 47: which run deadline makes the bioassay track discriminate between routers?

At the v1.0 deadline (1.5 x the ideal time of a run) every router meets few runs once the chip has
worn (Exp 34: 3-9 % of PCR runs), so track A sits in the stress tier. As Experiment 24 did for the
multi-droplet track, the assays are run again with 2x and 3x deadlines (tracks A-*-2x, A-*-3x; each run
is cut at its own deadline, the chip keeps wearing) and scored per chip: share of runs on time, runs
before the first late run, paired bootstrap over the 5 chips against health-aware A*.

    python experiments/exp47_assay_deadline.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp47_assay_deadline.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp47_assay_deadline.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/assay_deadline` (11 files): `A-invitro-2x_jobs.csv`, `A-invitro-3x_jobs.csv`, `A-invitro_jobs.csv`, `A-pcr-2x_jobs.csv`, `A-pcr-3x_jobs.csv`, `A-pcr_jobs.csv`, `A-protein-2x_jobs.csv`, `A-protein-3x_jobs.csv`, `A-protein_jobs.csv`, `SUMMARY.md`, `runs_per_chip.md`
