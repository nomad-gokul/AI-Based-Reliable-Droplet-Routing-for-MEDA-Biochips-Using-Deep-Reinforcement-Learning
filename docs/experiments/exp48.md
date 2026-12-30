# Experiment 48: Where the lead comes from, level by level

[<- Experiment 47](exp47.md) · [All experiments](README.md) · [Experiment 49 ->](exp49.md)

| | |
|---|---|
| **In one line** | Where the lead comes from, level by level |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp48_gain_by_level.py`](../../experiments/exp48_gain_by_level.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/gain_by_level/SUMMARY.md`](../../results/gain_by_level/SUMMARY.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (10): where the lead comes from, level by level (Experiment 48)

Per blockage level, on-time difference with 95 % paired bootstrap over 300 tasks (stored Exp 34 results).
- V-soft: the on-time lead over health-aware A* is largest at 20-40 % blocked (+12 to +14 pts) and not significant
  from 50 % on, where no router meets the deadline; there the lead moves to delivery (eventual +4.0 at 80 %, +17.0
  at 90 %).
- V-hard (walls): over health-aware A* the lead peaks at 4-8 % walls (+17.7 to +19.7), matching the reachability
  gap of Exp 44; over Shiro 2022 it is significant only at 2-6 % walls (+3.7 to +9.0) and vanishes from 8 % on.
  Where walls are dense, reachability decides and both shape-changing routers reach the same goals; health matters
  where most of the chip is usable but worn.
- V-soft-elfar and V-hard-elfar show the same pattern under Elfar's move model.

Files: `experiments/exp48_gain_by_level.py`, `results/gain_by_level/SUMMARY.md`.

## Protocol as documented in the script

`experiments/exp48_gain_by_level.py`:

```text
Experiment 48: at which blockage levels does the reshaping router gain?

Per blockage level, the on-time difference between our router and health-aware A* (and Shiro 2022), with
a 95 % paired bootstrap over the 300 tasks, on the four 2:1 V tracks (stored Exp 34 results), plus the
eventual-success difference. No new runs.

    python experiments/exp48_gain_by_level.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp48_gain_by_level.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp48_gain_by_level.py`**

_No command-line options (settings are fixed in the script)._
