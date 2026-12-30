# Experiment 75: The windowed space-time planner on the frozen LG board

[<- Experiment 74](exp74.md) · [All experiments](README.md) · [Experiment 76 ->](exp76.md)

| | |
|---|---|
| **In one line** | The windowed space-time planner on the frozen LG board |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp75_lg_board.py`](../../experiments/exp75_lg_board.py) |
| **Library code** | [`medaroute/runner.py`](../../medaroute/runner.py) |
| **Results** | [`results/lg_board/SUMMARY.md`](../../results/lg_board/SUMMARY.md), [`results/lg_board`](../../results/lg_board) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (40): the windowed space-time planner on the frozen LG board (Experiment 75)

LG v1.0 (Liang et al.'s simulator, degrade 0.5, n = 2 / 3 / 4, 5 chips x 2,000 frozen games), v1.0 sequence scoring
against the health-aware planner (per-chip bootstrap). The three Exp 29 routers were re-run and reproduce the
leaderboard exactly (67.9 / 66.8 / 32.0 %). Pooled over the three settings:
  | router | on time (clean success) | vs health-aware planner | usable life (games) | vs ref | dead at end |
  |---|---|---|---|---|---|
  | windowed space-time planner | 74.8 % | +7.0 [+6.5, +7.4] | 1,409 | +223 [+89, +362] | 613 |
  | health-aware planner (Exp 21) | 67.9 % | 0 | 1,186 | 0 | 571 |
  | health-blind planner | 66.8 % | -1.1 [-1.6, -0.6] | 1,085 | -100 | 555 |
  | static router (Liang baseline) | 32.0 % | -35.8 | 326 | -859 | 557 |

What this says
- The windowed planner is the new best router on LG: +7.0 points of clean games and 223 more games of usable chip
  life. The extra dead electrodes at the end (613 against 571) come from the extra games it completes.
- The other two frozen LG wear settings (`DEGRADE=0.0` / `1.0`), pooled over 2-4 droplets:
  degrade 0.0 (no wear): 79.9 % against 69.3 %, +10.7 [+10.2, +11.1] clean games, +477 games of life;
  degrade 1.0 (every electrode wears): 22.9 % against 20.1 %, +2.9 [+2.6, +3.2], +62 games of life.
  The less the wear, the more coordination decides, and the larger the gain. With every electrode wearing,
  health-blind planning falls 4.2 points behind; health and coordination both matter there.
- Per setting (`results/lg_board/SUMMARY.md` and `LG_n*_pooled.csv`): the gain grows with the number of droplets, as in Exp 74.

Files: `medaroute/runner.py` (LG_EXTRA), `experiments/exp75_lg_board.py`, `results/lg_board/`.

## Protocol as documented in the script

`experiments/exp75_lg_board.py`:

```text
Experiment 75: the windowed space-time planner (Exp 74) on the frozen LG board (v1.0 scoring of Exp 29).

LG v1.0 settings n2/n3/n4 at degrade 0.5, 5 chips x 2,000 frozen games; the three Exp 29 routers are read from
Exp 29's chip-run cache, the windowed planner is run. Scored with medaroute.seq_scoring against the health-aware
planner (per-chip bootstrap): on-time (= clean success), usable life, dead electrodes at the end.

    python experiments/exp75_lg_board.py               # degrade 0.5 (the v1.0 board)
    DEGRADE=0.0 python experiments/exp75_lg_board.py   # also 1.0
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp75_lg_board.py               # degrade 0.5 (the v1.0 board)
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp75_lg_board.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/lg_board` (33 files): `LG_n2_d0.0_per_setting.csv`, `LG_n2_d0.0_pooled.csv`, `LG_n2_d0.5_per_setting.csv`, `LG_n2_d0.5_pooled.csv`, `LG_n2_d1.0_per_setting.csv`, `LG_n2_d1.0_pooled.csv`, `LG_n3_d0.0_per_setting.csv`, `LG_n3_d0.0_pooled.csv`, `LG_n3_d0.5_per_setting.csv`, `LG_n3_d0.5_pooled.csv`, `LG_n3_d1.0_per_setting.csv`, `LG_n3_d1.0_pooled.csv`, `LG_n4_d0.0_per_setting.csv`, `LG_n4_d0.0_pooled.csv`, `LG_n4_d0.5_per_setting.csv`, `LG_n4_d0.5_pooled.csv`, `LG_n4_d1.0_per_setting.csv`, `LG_n4_d1.0_pooled.csv`, `LG_pooled_d0.0_per_setting.csv`, `LG_pooled_d0.0_pooled.csv`, `LG_pooled_d1.0_per_setting.csv`, `LG_pooled_d1.0_pooled.csv`, `LG_pooled_per_setting.csv`, `LG_pooled_pooled.csv`, `LG_v1_d0.0_end.csv`, `LG_v1_d0.0_jobs.csv`, `LG_v1_d1.0_end.csv`, `LG_v1_d1.0_jobs.csv`, `LG_v1_end.csv`, `LG_v1_jobs.csv`, `SUMMARY.md`, `SUMMARY_d0.0.md`, `SUMMARY_d1.0.md`
