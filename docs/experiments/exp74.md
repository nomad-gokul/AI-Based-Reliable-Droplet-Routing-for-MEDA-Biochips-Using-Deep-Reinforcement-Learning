# Experiment 74: Windowed space-time planning in Liang et al.'s simulator

[<- Experiment 73](exp73.md) · [All experiments](README.md) · [Experiment 75 ->](exp75.md)

| | |
|---|---|
| **In one line** | Windowed space-time planning in Liang et al.'s simulator |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp74_liang_windowed.py`](../../experiments/exp74_liang_windowed.py) |
| **Results** | [`results/liang_windowed`](../../results/liang_windowed) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (39): windowed space-time planning in Liang et al.'s simulator (Experiment 74)

New `liang_env.WindowedPlanner`: every step, unfinished droplets plan in a fixed priority order (longest expected
route first) with a space-time A* over the next 8 steps (their 8 moves, cost 1 / p; no state within their
contamination distance of a higher-priority droplet's planned position, of a droplet resting at its goal, or, at the
next step, of where any other droplet is now, since a failed move leaves it there); beyond the window the cost-to-go,
recomputed with resting droplets as obstacles when one arrives. Their rules unchanged: no wait action (a droplet
that must give way steps aside and back). Degrade 0.5, chips 0-4, 2,000 games in a row each:
  | droplets | arrived: planner / windowed | gain | clean (no too-close step): planner / windowed | gain |
  |---|---|---|---|---|
  | 2 | 95.9 / 98.5 % | +2.6 +- 0.6 | 89.4 / 93.0 % | +3.6 +- 0.6 |
  | 3 | 85.9 / 92.8 % | +6.9 +- 1.5 | 68.6 / 76.4 % | +7.9 +- 1.5 |
  | 4 | 71.9 / 81.2 % | +9.3 +- 1.3 | 45.6 / 55.1 % | +9.4 +- 1.7 |
(+- is a 95 % t interval over the 5 chips; steps per game also fall, 42.2 -> 37.2 with 4 droplets)

What this says
- Coordinating in space and time removes much of the "4-droplet collapse" of Exp 73: +9.3 points of games where
  every droplet arrives and +9.4 of clean games with 4 droplets, with gains growing with the number of droplets.
- Degrade 1.0 (every electrode degradable; `DEGRADE=1.0`): arrived 43.6 / 46.3 % (+2.7 +- 1.2), 19.1 / 21.3 % (+2.1 +- 0.6),
  9.2 / 11.2 % (+2.1 +- 0.4) with 2 / 3 / 4 droplets; clean +3.3, +3.0, +2.3. Smaller but significant gains: here the
  chips wear out within a few hundred games and wear, not coordination, limits every planner.
- It confirms on a second, independent simulator what M showed (Exps 60, 61): with several droplets the headroom
  is coordination. It also gives the LG compatibility track (backlog Q4) a stronger reference router than Exp 21's.

Files: `medaroute/liang_env.py` (WindowedPlanner), `tests/test_liang_reshape.py` (1 test),
`experiments/exp74_liang_windowed.py`, `results/liang_windowed/`.

## Protocol as documented in the script

`experiments/exp74_liang_windowed.py`:

```text
Experiment 74: windowed space-time planning in Liang et al.'s simulator (fixing the deadlocks of Exp 73).

`liang_env.WindowedPlanner` against the Experiment 21 health-aware PlannerAgent, under their unchanged rules (no
wait action; too-close steps are contamination events), 2 / 3 / 4 droplets, degrade 0.5, chips 0-4, 2,000 games in a
row per chip (each method wears its own copy of the chip). Reported: all droplets arrived, clean (arrived with no
too-close step), steps; mean over chips with a t interval (4 df).

    python experiments/exp74_liang_windowed.py              # degrade 0.5
    DEGRADE=1.0 python experiments/exp74_liang_windowed.py  # every electrode degradable
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp74_liang_windowed.py              # degrade 0.5
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp74_liang_windowed.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/liang_windowed` (6 files): `SUMMARY.md`, `SUMMARY_blind.md`, `SUMMARY_degrade1.md`, `SUMMARY_window.md`, `per_chip.csv`, `per_chip_degrade1.csv`
