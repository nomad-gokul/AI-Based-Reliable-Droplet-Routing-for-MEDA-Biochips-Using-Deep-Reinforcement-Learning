# Experiment 45: Chip size

[<- Experiment 44](exp44.md) · [All experiments](README.md) · [Experiment 46 ->](exp46.md)

| | |
|---|---|
| **In one line** | Chip size |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp45_chip_size.py`](../../experiments/exp45_chip_size.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/chip_size`](../../results/chip_size) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (7): chip size (Experiment 45)

The V generator on 20 x 20 and 45 x 45 chips (new tracks V-soft-s20/-s45, V-hard-s20/-s45, not scored tracks),
the five planners, v1.0 protocol with each set's own tiers.
- Our router is first at every size. Its lead over the next router grows with the chip: V-soft +4.5 [+2.9, +6.1]
  (20 x 20), +9.6 (30 x 30), +10.7 [+8.3, +13.1] (45 x 45) over health-aware A*; V-hard +3.0, +4.0, +8.7 over
  Shiro 2022. Longer routes leave more moves where shape and timing can be chosen well.
- Rank order: Kendall tau 1.00 against 30 x 30 in three of four cases; on 20 x 20 walls Keszocze 2017 and
  health-aware A* swap (39.3 % against 38.0 %).
- The rebuilt Elfar 2023 policy takes chips up to 30 x 30 only (its fixed 30 x 30 observation), so it is left out;
  a benchmark track on larger chips would exclude fixed-canvas learned routers, which is worth stating in the rules.

Files: `medabench/tracks.py` (Track.size), `experiments/exp45_chip_size.py`, `results/chip_size/`.

## Protocol as documented in the script

`experiments/exp45_chip_size.py`:

```text
Experiment 45: does the leaderboard depend on chip size? (20 x 20 and 45 x 45 against the frozen 30 x 30)

The same generator on 20 x 20 and 45 x 45 chips for V-soft and V-hard, the five planners (the
learned Elfar 2023 policy only takes chips up to 30 x 30), scored with the v1.0 protocol (tiers from
each set's own results). Same report as Experiment 41.

    python experiments/exp45_chip_size.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp45_chip_size.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp45_chip_size.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/chip_size` (84 files): `SUMMARY.md`, `SUMMARY_30x60.md`, `SUMMARY_deadline.md`, `SUMMARY_deadline_elfar.md`, `SUMMARY_deadline_headline.md`, `SUMMARY_diagonal_rule.md`, `SUMMARY_elfar_s60.md`, `SUMMARY_large.md`, `SUMMARY_late_or_lost.md`, `SUMMARY_late_or_lost_elfar.md`, `SUMMARY_life_30x60.md`, `SUMMARY_optimum.md`, `SUMMARY_optimum_30x60.md`, `SUMMARY_optimum_ds.md`, `SUMMARY_reshape_anchor.md`, `SUMMARY_reshape_one.md`, `SUMMARY_reshapes.md`, `SUMMARY_route_length.md`, `SUMMARY_scaling.md`, `SUMMARY_size_vs_length.md`, `V-hard-30x60_exact.npy`, `V-hard-30x60_rc_long.csv`, `V-hard-ds_ds_long.csv`, `V-hard-ds_exact.npy`, `V-hard-elfar-30x60_rc_long.csv`, `V-hard-elfar-ds_ds_long.csv`, `V-hard-elfar-r1_r1_long.csv`, `V-hard-elfar-ra_ra_long.csv`, `V-hard-elfar-s60_long.csv`, `V-hard-elfar_ds_long.csv`, `V-hard-elfar_long.csv`, `V-hard-elfar_r1_long.csv`, `V-hard-elfar_ra_long.csv`, `V-hard-elfar_rc_long.csv`, `V-hard-r1_r1_long.csv`, `V-hard-ra_ra_long.csv`, `V-hard-s20_long.csv`, `V-hard-s20_size_long.csv`, `V-hard-s45_long.csv`, `V-hard-s45_size_long.csv` ...
