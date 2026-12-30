# Experiment 85: The plan choice at other deadlines

[<- Experiment 84](exp84.md) · [All experiments](README.md) · [Experiment 86 ->](exp86.md)

| | |
|---|---|
| **In one line** | The plan choice at other deadlines |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp85_plan_choice_slack.py`](../../experiments/exp85_plan_choice_slack.py) |
| **Library code** | [`medabench/multi.py`](../../medabench/multi.py), [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/plan_choice_slack`](../../results/plan_choice_slack) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (50): the plan choice at other deadlines (Experiment 85)

Exact on-time values (no dice) of joint planning's CBS plan and of the best candidate plan (joint-on-time's choice
for that deadline), M headline settings:
  | deadline | CBS plan | best candidate | gain |
  |---|---|---|---|
  | 1.5 x | 10.6 % | 11.4 % | +0.8 |
  | 2 x (v1.0) | 48.3 % | 50.2 % | +1.9 |
  | 3 x | 91.6 % | 92.4 % | +0.8 |

What this says
- The choice helps at every deadline, most where on-time chances are in the middle (2 x), where a different droplet
  order shifts the most probability across the deadline; at 1.5 x almost no plan is on time, at 3 x almost every
  plan is. It also supports v1.0's 2 x deadline for M: that is where coordination choices are visible.
- The 2 x exact gain (+1.9) matches the measured +1.6 (Exps 61, 70).

Files: `experiments/exp85_plan_choice_slack.py`, `results/plan_choice_slack/`.

## Protocol as documented in the script

`experiments/exp85_plan_choice_slack.py`:

```text
Experiment 85: does the deadline-aware plan choice help at other deadlines? (track M, exact values, no dice)

For every task of M's headline settings: the candidate joint plans of joint-on-time (CBS and prioritised plans in
every droplet order), and for deadlines of 1.5, 2 (v1.0) and 3 x the least time, the exact on-time value of the CBS
plan (joint planning's choice) and of the best candidate (the plan choice for that deadline).

    python experiments/exp85_plan_choice_slack.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp85_plan_choice_slack.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp85_plan_choice_slack.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/plan_choice_slack` (2 files): `SUMMARY.md`, `exact.npy`
