# Experiment 72: Exact on-time plan choice against the learned plan critic on track ML

[<- Experiment 71](exp71.md) · [All experiments](README.md) · [Experiment 73 ->](exp73.md)

| | |
|---|---|
| **In one line** | Exact on-time plan choice against the learned plan critic on track ML |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp72_exact_choice_ml.py`](../../experiments/exp72_exact_choice_ml.py) |
| **Library code** | [`medabench/multi.py`](../../medabench/multi.py), [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/exact_choice_ml`](../../results/exact_choice_ml) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (37): exact on-time plan choice against the learned plan critic on track ML (Experiment 72)

Exp 20's 600 ML test tasks (4 droplets on 30 x 30, 3 on 40 x 40, 20-40 % blocked) rebuilt with Exp 20's own code
(same seeds and candidate plans; the rebuilt joint-plan result equals Exp 42's stored one on 600 of 600 tasks),
every candidate run on the same 8 dice, Exp 20 executor, deadline 1.5 T. The new column picks the candidate with the
highest exact on-time probability (`medabench.multi._plan_on_time`), with no learning and no simulation:
  | method | on time | vs joint plan |
  |---|---|---|
  | joint plan (Exp 13) | 53.1 % | 0 |
  | learned plan critic, seeds 0 / 1 / 2 | 56.9 / 56.6 / 56.9 % | +3.8 / +3.5 / +3.8 |
  | simulation pick, 40 runs per plan | 57.4 % | +4.2 [+3.0, +5.5] |
  | exact on-time choice | 57.2 % | +4.1 [+2.8, +5.4] |
  | best plan for these dice (bound) | 60.2 % | +7.1 [+5.8, +8.3] |

What this says
- The exact on-time value matches the learned critic (+4.1 against +3.5 to +3.8) and 40 simulations per plan
  (+4.2), with no training data, no network and a few ms per task.
- This revises Exp 42's reading ("learning pays for choosing among joint plans"): what pays is choosing by on-time
  chance instead of expected time; a closed-form value does it as well as the critic. For the paper, the critic is a
  learned approximation of `_plan_on_time`, and the simpler method should be the reference.

Files: `experiments/exp72_exact_choice_ml.py`, `results/exact_choice_ml/` (SUMMARY.md, rows.jsonl).

## Protocol as documented in the script

`experiments/exp72_exact_choice_ml.py`:

```text
Experiment 72: exact on-time plan choice against the learned plan critic, on track ML (Exp 20 / 42 set-up).

Exp 42 compared the learned plan critic of Exp 20 with the joint plan on the 600 frozen ML test tasks (4 droplets on
30 x 30, 3 droplets on 40 x 40; 20-40 % blocked), 8 dice per task, deadline 1.5 T, Exp 20's executor. Here the same
tasks are rebuilt with Exp 20's own code (same seeds, same candidate plans), every candidate is run on the same 8 dice,
and the candidate with the highest exact on-time probability (medabench.multi._plan_on_time, deadline = the task's
budget) is picked. The rebuilt joint-plan column must equal Exp 42's stored one; the critic and simulation picks are
read from Exp 20's stored test results for the same tasks.

    python experiments/exp72_exact_choice_ml.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp72_exact_choice_ml.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp72_exact_choice_ml.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/exact_choice_ml` (2 files): `SUMMARY.md`, `rows.jsonl`
