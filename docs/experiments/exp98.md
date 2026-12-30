# Experiment 98: The fast deadline-aware joint planner

[<- Experiment 97](exp97.md) · [All experiments](README.md) · [Experiment 99 ->](exp99.md)

| | |
|---|---|
| **In one line** | The fast deadline-aware joint planner |
| **When** | 2026-12-28 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp98_on_time_fast.py`](../../experiments/exp98_on_time_fast.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/benchmark`](../../results/benchmark) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-28 (63): the fast deadline-aware joint planner (Experiment 98)

`joint-on-time-fast` (`medabench/multi.py`): joint-on-time with a CBS limit of 5 nodes for its CBS candidate. One
die, against joint-on-time:
  | track | joint-on-time-fast | joint-on-time | joint planning | scoring time, fast / full |
  |---|---|---|---|---|
  | M (headline) | 47.2 % (+0.5 [+0.1, +1.0]) | 46.7 % | 45.1 % (-1.6 [-2.7, -0.4]) | 1311 s / 2718 s |
  | M-k4 | 69.7 % (+0.3 [-0.7, +1.3]) | 69.3 % | 66.7 % (-2.7 [-5.7, +0.3]) | 288 s / 682 s |
  | M-hard (routable headline, 2 x) | 92.0 % (+0.0) | 92.0 % | 87.0 % (-5.0 [-8.8, -1.9]) | 599 s / 1171 s |

What this says
- The fast setting is at least as good as the full search on every multi-droplet track (slightly better on M) at
  about half the time; it is the multi-droplet router to recommend: deadline-aware choice among a 5-node CBS plan
  and prioritised plans in each droplet order.

Files: `medabench/multi.py` (JointOnTimeFast; `_candidates` takes the router's node limit),
`experiments/exp98_on_time_fast.py`, `results/benchmark/*/joint-on-time-fast.*`.

## Protocol as documented in the script

`experiments/exp98_on_time_fast.py`:

```text
Experiment 98: joint-on-time with a CBS limit of 5 (joint-on-time-fast) against joint-on-time on M and M-k4
(one die, from results/benchmark). M-hard was compared on routable tasks with the masks of Exp 87 and times as Exp 90.

    python experiments/exp98_on_time_fast.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp98_on_time_fast.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp98_on_time_fast.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/benchmark` (2682 files): `A-invitro/` (14 files), `A-invitro-2x/` (12 files), `A-invitro-30x60/` (12 files), `A-invitro-30x60-bm25/` (4 files), `A-invitro-30x60-ds/` (14 files), `A-invitro-3x/` (12 files), `A-invitro-3x-c20/` (8 files), `A-invitro-c20/` (10 files), `A-invitro-c20-bm25/` (6 files), `A-invitro-real-bm25/` (4 files), `A-invitro-real-mh/` (14 files), `A-invitro-s48/` (8 files), `A-invitro-s48-c20/` (8 files), `A-pcr/` (14 files), `A-pcr-2x/` (12 files), `A-pcr-30x60/` (12 files), `A-pcr-30x60-bm25/` (4 files), `A-pcr-30x60-ds/` (14 files), `A-pcr-3x/` (12 files), `A-pcr-c20/` (10 files), `A-pcr-c20-bm25/` (6 files), `A-pcr-real-bm25/` (4 files), `A-pcr-real-mh/` (14 files), `A-pcr-s48/` (8 files), `A-pcr-s48-c20/` (8 files), `A-protein/` (14 files), `A-protein-2x/` (12 files), `A-protein-30x60/` (12 files), `A-protein-30x60-bm25/` (4 files), `A-protein-30x60-ds/` (14 files), `A-protein-3x/` (12 files), `A-protein-3x-c20/` (8 files), `A-protein-c20/` (10 files), `A-protein-c20-bm25/` (6 files), `A-protein-real-bm25/` (4 files), `A-protein-real-mh/` (14 files), `A-protein-s48/` (8 files), `A-protein-s48-c20/` (8 files), `L-elfar/` (44 files), `L-elfar-30x60/` (20 files) ...
