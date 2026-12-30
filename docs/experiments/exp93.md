# Experiment 93: Joint planning delivers all but one of the M-hard tasks known to be solvable

[<- Experiment 92](exp92.md) · [All experiments](README.md) · [Experiment 94 ->](exp94.md)

| | |
|---|---|
| **In one line** | Joint planning delivers all but one of the M-hard tasks known to be solvable |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp93_serial_routable.py`](../../experiments/exp93_serial_routable.py) |
| **Library code** | [`medabench/multi.py`](../../medabench/multi.py), [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/m_hard/SUMMARY_serial.md`](../../results/m_hard/SUMMARY_serial.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (58): joint planning delivers all but one of the M-hard tasks known to be solvable (Experiment 93)

A task is serially routable when some order of moving the droplets one at a time, the others parked at their starts
or goals with one free electrode between droplets, reaches every goal: then it is certainly solvable. Headline
settings of M-hard (one die):
  | setting | routable (each droplet alone) | serially routable | joint planning delivers, of those |
  |---|---|---|---|
  | 2 droplets, 8 % walls | 49 | 48 | 48 |
  | 3 droplets, 6 % walls | 79 | 76 | 75 |
  | 3 droplets, 8 % walls | 43 | 33 | 33 |
Joint planning (joint-hv-reshaping) delivers 156 of the 157 serially routable tasks, and 10 of the 14 routable tasks
that have no serial order (it passes droplets where parking would block). The one miss is a task where CBS returns
no plan; `joint-on-time-serial` (`medabench/multi.py`), which falls back to the serial plan, delivers it (late).
The other 4 residual failures have no serial order and CBS finds no plan with a 16x larger node limit on the first
of them (Exp 92 note); they may be unsolvable.

What this says
- On walled multi-droplet chips joint planning delivers 99.4 % of the tasks known to be solvable; the remaining
  failures of Exp 91 are, with one exception, tasks where the droplets' own starts and goals block each other.
- For v1.1, "every droplet's goal reachable" (proposal 9) is the right cheap filter; "serially routable" is a
  stricter one that drops 8 % more tasks and leaves joint planning almost nothing to fail on.
- A check written earlier in this experiment wrongly treated high-cost paths as blocked; the numbers above use
  parked droplets as walls (`_parked`).

Files: `medabench/multi.py` (`_parked`, `_serial_plan`, JointOnTimeSerial), `experiments/exp93_serial_routable.py`,
`results/m_hard/SUMMARY_serial.md`.

## Protocol as documented in the script

`experiments/exp93_serial_routable.py`:

```text
Experiment 93: M-hard tasks that can be routed one droplet at a time (the others parked at their starts or goals,
one free electrode between droplets), and the residual failures of joint planning. A task with such an order is
certainly solvable; one without may still be solvable by parking a droplet elsewhere.

    python experiments/exp93_serial_routable.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp93_serial_routable.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp93_serial_routable.py`**

_No command-line options (settings are fixed in the script)._
