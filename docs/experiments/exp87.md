# Experiment 87: Many M-hard tasks cannot be routed at all

[<- Experiment 86](exp86.md) · [All experiments](README.md) · [Experiment 88 ->](exp88.md)

| | |
|---|---|
| **In one line** | Many M-hard tasks cannot be routed at all |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp87_m_hard_routable.py`](../../experiments/exp87_m_hard_routable.py) |
| **Library code** | [`medabench/tracks.py`](../../medabench/tracks.py), [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/m_hard/SUMMARY_routable.md`](../../results/m_hard/SUMMARY_routable.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (52): many M-hard tasks cannot be routed at all (Experiment 87)

Share of M-hard tasks in which every droplet's goal is reachable from its start with reshaping (walls only):
  | walls | 2 % | 4 % | 6 % | 8 % |
  |---|---|---|---|---|
  | 2 droplets | 100 % | 99 % | 92 % | 49 % |
  | 3 droplets | 100 % | 93 % | 79 % | 43 % |
The headline settings (2 droplets at 8 %, 3 at 6 and 8 %) are 57 % routable, so 43 % of their tasks are failures for
every router. Exp 86's 5-dice results on the routable tasks only:
  | router | all tasks | routable tasks | vs joint planning, routable |
  |---|---|---|---|
  | sequential health-aware A* | 13.9 % | 23.0 % | -64.4 [-70.7, -57.9] |
  | sequential reshaping (ours) | 29.5 % | 52.0 % | -35.4 [-41.5, -29.3] |
  | joint planning, fixed shape | 37.1 % | 63.4 % | -24.0 [-30.1, -17.9] |
  | joint planning (ours) | 50.5 % | 87.4 % | +0.0 |
  | joint-on-time | 52.2 % | 90.5 % | +3.1 [+1.2, +5.3] |

What this says
- Paired differences on all tasks were not wrong (impossible tasks add 0 to both sides) but understated: on the
  tasks a router can do anything about, joint planning delivers 87 % on time and every gap is about 1.7x larger.
- Fixed-shape planners are penalised by design here (routable is defined with reshaping), which is the point of the
  comparison; reading their deficit as "tasks that need reshaping" is fair.
- The v1.1 proposal for M-hard now asks for routable tasks only (proposal 9), as Exp 44 found for V-hard.

Files: `experiments/exp87_m_hard_routable.py`, `results/m_hard/SUMMARY_routable.md`.

## Protocol as documented in the script

`experiments/exp87_m_hard_routable.py`:

```text
Experiment 87: how many M-hard tasks can be routed at all, and the 5-dice results of Experiment 86 on the routable
tasks only (every droplet's goal reachable from its start with reshaping, walls only, others ignored).

    python experiments/exp87_m_hard_routable.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp87_m_hard_routable.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp87_m_hard_routable.py`**

_No command-line options (settings are fixed in the script)._
