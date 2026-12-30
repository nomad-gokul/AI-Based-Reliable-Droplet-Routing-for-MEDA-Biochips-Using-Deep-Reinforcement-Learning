# Experiment 77: Health against coordination in Liang et al.'s simulator

[<- Experiment 76](exp76.md) · [All experiments](README.md) · [Experiment 78 ->](exp78.md)

| | |
|---|---|
| **In one line** | Health against coordination in Liang et al.'s simulator |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp77_windowed_blind.py`](../../experiments/exp77_windowed_blind.py) |
| **Results** | [`results/liang_windowed/SUMMARY_blind.md`](../../results/liang_windowed/SUMMARY_blind.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (42): health against coordination in Liang et al.'s simulator (Experiment 77)

The windowed space-time planner with health ignored when planning (`WindowedPlanner(health_aware=False)`), against
the health-aware windowed planner and the Exp 21 health-aware planner; all droplets arrived, 5 chips x 2,000 games:
  | degrade | droplets | Exp 21 planner (health-aware) | windowed, health-blind | windowed, health-aware |
  |---|---|---|---|---|
  | 0.5 | 2 | 95.9 % | 99.1 % | 98.5 % |
  | 0.5 | 4 | 71.9 % | 81.4 % | 81.2 % |
  | 1.0 | 2 | 43.6 % | 35.5 % | 46.3 % |
  | 1.0 | 4 | 9.2 % | 8.3 % | 11.2 % |

What this says
- With half the electrodes degradable, the windowed planner's whole gain is coordination: ignoring health costs
  nothing (it is even 0.2-0.6 points ahead, within noise).
- With every electrode degradable, health is indispensable: the health-blind windowed planner falls below the plain
  health-aware planner (35.5 % against 43.6 % with 2 droplets), and only both together give the best result.
- So each ingredient matters in the regime it is built for, the same pattern as on our tracks (health and speed on
  soft chips, shape on walls, coordination with several droplets).

Files: `medaroute/liang_env.py` (health_aware option), `experiments/exp77_windowed_blind.py`,
`results/liang_windowed/SUMMARY_blind.md`.

## Protocol as documented in the script

`experiments/exp77_windowed_blind.py`:

```text
Experiment 77: how much of the windowed planner's gain in Liang et al.'s simulator is health-awareness?

The windowed space-time planner with health ignored (every move cost 1, move probability taken as 1 when planning)
against the health-aware windowed planner and the Exp 21 health-aware planner, 2 and 4 droplets, degrade 0.5 and
1.0, chips 0-4, 2,000 games in a row each (Exp 74 protocol; its windowed / planner results are re-run here).

    python experiments/exp77_windowed_blind.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp77_windowed_blind.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp77_windowed_blind.py`**

_No command-line options (settings are fixed in the script)._
