# Experiment 24: Multi-droplet deadline for the benchmark

[<- Experiment 23](exp23.md) · [All experiments](README.md) · [Experiment 25 ->](exp25.md)

| | |
|---|---|
| **Question** | Which deadline (1.5x-3x) should the multi-droplet track use? |
| **Result** | 2x chosen: halves the stress levels (8 -> 4) and separates routers more. At 2x: joint planning 43 % vs sequential reshaping 33 % vs health-aware A* 24 % vs Shiro 21 % (headline settings). Reproduces Exp 12/13 on 64/64 rows. |
| **Type** | Benchmark method / reproduction step |
| **When** | 18 Dec 2026 (phase: Benchmark) |
| **Scripts** | [`experiments/exp24_multi_deadline.py`](../../experiments/exp24_multi_deadline.py) |
| **Library code** | [`medaroute/multi.py`](../../medaroute/multi.py) |
| **Results** | [`results/multi_deadline/`](../../results/multi_deadline/) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)); laptop paths are where files were written on the project laptop._

### Research log, 2026-12-18: P1b, multi-droplet deadline (Experiment 24)

Backlog item: P1b (done). Decision: the multi-droplet (M) track uses a **2x** deadline.

What was done
- Experiment 24 (`experiments/exp24_multi_deadline.py`): the 4 reference routers of Exp 12/13
  (health-aware A* fixed shape, Shiro 2022 velocity-aware, sequential reshaping, joint planning +
  joint re-planning) re-run on the same 3,200 tasks (2 and 3 droplets, 10-80 % blocked, 200 tasks each,
  same seeds) with only the 10x budget, storing each router's finishing time per task. The routers use
  the budget only as the loop limit, so on-time success at any deadline s*T is read exactly from that
  one run (solved and t < ceil(s*T)). Deadlines 1.5x, 1.75x, 2x, 2.5x, 3x.
- All 10-80 % levels were run (not only 50-80 %), since a longer deadline also moves the lower levels.
- Run: visible window, 15 processes, 1,157 s (19 min) wall time.

Numbers (`results/multi_deadline/`)
- Sanity check: the 1.5x and 10x counts equal the stored Exp 13 table on **64/64 rows** (all 4 routers,
  all 16 settings), so Experiment 24 reproduces Exps 12/13 exactly.
- Tier counts over the 16 M levels (best router's on-time success):
  1.5x easy 3 / medium 3 / hard 2 / stress 8; 1.75x 5/3/2/6; **2x 6/3/3/4**; 2.5x 8/3/2/3; 3x 10/2/2/2.
  No level is excluded at any deadline (eventual success >= 0.985).
- Best on-time success at 2x: 2 droplets 1.000 / 1.000 / 0.950 / 0.780 / 0.410 / 0.170 / 0.035 / 0.000
  (10 ... 80 %); 3 droplets 0.995 / 0.995 / 0.940 / 0.740 / 0.360 / 0.130 / 0.005 / 0.000.
- The longer deadline separates routers more, not less. On-time tasks of 200 (HA* / Shiro / sequential
  reshaping / joint), 3 droplets 40 %: 1.5x 15 / 8 / 27 / 35, 2x 81 / 65 / 88 / 148; 3 droplets 50 %:
  1.5x 1 / 2 / 4 / 7, 2x 23 / 22 / 46 / 72; 2 droplets 50 %: 1.5x 8 / 6 / 9 / 11, 2x 53 / 41 / 74 / 82.
- Why 2x and not 2.5x: 2x halves the stress levels (8 -> 4) and gives 6 medium + hard levels; 2.5x
  makes 8 of 16 levels easy (sanity-only) while removing just one more stress level.

What did not work / caveats
- 70-80 % blocked stay stress even at 3x (best on-time <= 0.045 at 80 %, 0.225-0.335 at 70 % only at
  3x). These levels still separate routers on eventual success (80 %, 3 droplets: Shiro 15, HA* 142,
  sequential reshaping 179, joint 197 of 200), so they remain as stress tier, not excluded.
- The deadline is relative to T = the longest single-droplet least time ignoring the other droplets,
  so part of the 1.5x failure is congestion that no router can avoid; a joint least-time bound (CBS
  with the time cost) would be a fairer T but needs another run. Logged as an open question, not done.
- Tests: no package code was touched (only a new experiment script), so no pytest run.

Files: `experiments/exp24_multi_deadline.py` (new); `results/multi_deadline/` (`per_task.csv` 130 KB,
`on_time_by_deadline.csv`, `tiers_by_deadline.csv`, `sanity_vs_exp13.csv`, `multi_deadline.png`,
`run_log.txt`); `docs/research/benchmark_spec.md` (M deadline set to 2x, open question closed);
`docs/research/backlog.md` (P1b ticked).

Next step: P2 (metric formulas and the scoring script: on-time, eventual, paired time, paired
bootstrap 95 % CIs; can be tested directly on `results/multi_deadline/per_task.csv`).

## Protocol as documented in the script

`experiments/exp24_multi_deadline.py`:

```text
Experiment 24 - Which deadline for the multi-droplet track? (benchmark backlog item P1b)

Same tasks as Experiments 12 and 13 (30x30 chip, 12-electrode shape-changing droplets, 2 and 3
droplets, 10-80 % blocked, 200 tasks per setting, identical seeds). Every reference router is run
once per task with the 10x ("eventually") budget and its finishing time is stored. The routers use
the budget only as the loop limit (nothing in them depends on it), so a task is solved on time at
deadline s*T exactly when it is solved by the 10x run at a time t < ceil(s*T). This gives the
on-time success for several deadlines from one run.

Routers (all from medaroute/multi.py):
  Health-aware A* (fixed shape), sequential    cost "health", no reshaping
  Velocity-aware routing [Shiro 2022], seq.    cost "time", reshaping
  Sequential reshaping (Experiment 12)          cost "health_time", reshaping
  Joint planning + joint re-planning (Exp 13)   CBS + action dependency graph, sequential fallback

Sanity check: the 1.5x counts are compared with the stored Experiment 13 table.

  python experiments/exp24_multi_deadline.py --procs 14
  python experiments/exp24_multi_deadline.py --summary
Outputs: results/multi_deadline/
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp24_multi_deadline.py --procs 14
python experiments/exp24_multi_deadline.py --summary
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp24_multi_deadline.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--procs` | `14` | int |  |
| `--levels` | `[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]` | float (nargs +) |  |
| `--droplets` | `[2, 3]` | int (nargs +) |  |
| `--summary` | `flag` |  |  |

## Result files in the repository

- `results/multi_deadline/` (6 files): `multi_deadline.png`, `on_time_by_deadline.csv`, `per_task.csv`, `run_log.txt`, `sanity_vs_exp13.csv`, `tiers_by_deadline.csv`
