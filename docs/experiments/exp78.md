# Experiment 78: Planning window of the windowed planner

[<- Experiment 77](exp77.md) · [All experiments](README.md) · [Experiment 79 ->](exp79.md)

| | |
|---|---|
| **In one line** | Planning window of the windowed planner |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp78_window_size.py`](../../experiments/exp78_window_size.py) |
| **Results** | [`results/liang_windowed/SUMMARY_window.md`](../../results/liang_windowed/SUMMARY_window.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (43): planning window of the windowed planner (Experiment 78)

4 droplets, degrade 0.5, chips 0-4, first 500 games each:
  | window (steps) | all arrived | clean | seconds per game |
  |---|---|---|---|
  | 4 | 76.4 % | 53.3 % | 0.07 |
  | 8 (Exp 74) | 81.7 % | 56.5 % | 0.20 |
  | 16 | 83.3 % | 58.4 % | 0.66 |
(Exp 21 planner on the same games: about 71-72 %.) Every window beats the Exp 21 planner; the gain saturates past 8
steps (+1.6 points for 3.3 x the time), so 8 is a reasonable default and 16 is the choice where time allows.

Files: `experiments/exp78_window_size.py`, `results/liang_windowed/SUMMARY_window.md`.

## Protocol as documented in the script

`experiments/exp78_window_size.py`:

```text
Experiment 78: sensitivity of the windowed planner to its window (Liang et al.'s simulator, degrade 0.5, 4 droplets,
chips 0-4, first 500 games each): window 4, 8 (Exp 74's choice) and 16 time steps.

    python experiments/exp78_window_size.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp78_window_size.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp78_window_size.py`**

_No command-line options (settings are fixed in the script)._
