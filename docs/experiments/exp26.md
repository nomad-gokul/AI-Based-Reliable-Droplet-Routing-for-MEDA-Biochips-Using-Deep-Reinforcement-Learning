# Experiment 26: Reshaping gain under Elfar's 2:1 aspect-ratio limit

[<- Experiment 25](exp25.md) · [All experiments](README.md) · [Experiment 27 ->](exp27.md)

| | |
|---|---|
| **Question** | How much of the reshaping gain survives when thin 2x6/6x2 shapes are forbidden? |
| **Result** | About half (simple wear) to two thirds (Elfar wear) of the gain came from the thin shapes: +15.7 -> +8.3 pts and +8.7 -> +2.9 pts, both still significant. Also found that the stored Exp 11 wear-anticipation rows do not reproduce. |
| **Type** | Negative result |
| **When** | 23 Dec 2026 (phase: Benchmark) |
| **Scripts** | [`experiments/exp26_aspect_ratio.py`](../../experiments/exp26_aspect_ratio.py), [`experiments/exp26_summary.py`](../../experiments/exp26_summary.py) |
| **Library code** | [`medaroute/shapes.py`](../../medaroute/shapes.py) |
| **Results** | [`results/aspect_ratio/`](../../results/aspect_ratio/) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)); laptop paths are where files were written on the project laptop._

### Research log, 2026-12-23 (3): S1b, reshaping under Elfar's 2:1 aspect-ratio limit (Experiment 26)

Backlog item: S1b (done).

What was done
- `experiments/exp26_aspect_ratio.py`: the Experiment 11 lifetime set-up (chips 2-11, 1,000 jobs,
  6 fixed sites, both wear models, all four Exp 11 routers), imported unchanged, with the shape
  library limited to max aspect ratio 3 (Exp 11: 3x4, 4x3, 2x6, 6x2) or 2 (Elfar TCAD 2022: 3x4,
  4x3 only). 240 chip runs, 14 processes, visible window, 922 s.
- **The deadline depends on the shape library.** Exp 11 sets the deadline from the least time of a
  reshaping droplet with the router's own library, so dropping 2x6 / 6x2 also loosens every
  deadline: even fixed-shape A*, which never reshapes, scored 0.81 against 0.98 on a 100-job test.
  `run_chip` is therefore Exp 11's, with the least time computed on a second chip (same health) with
  a separate deadline library. Settings: r3_dl3 (= Exp 11), r2_dl3 (ratio 2, same deadlines: the
  fair comparison), r2_dl2 (ratio 2, own deadlines). Checked: the copy gives Exp 11's per-job flags
  exactly, and fixed-shape A* is identical in r3_dl3 and r2_dl3 on all 20 chip runs.
- `experiments/exp26_summary.py`: means, paired bootstrap CIs over chips, and a check of r3_dl3
  against the stored Exp 11 chip files.

Numbers (`results/aspect_ratio/SUMMARY.md`; on-time share, 10 chips, 95 % CI over chips)

| | simple wear | Elfar wear |
|---|---|---|
| reshaping gain (health- and velocity-aware reshaping - fixed-shape health-aware A*), ratio 3 | +15.7 [+14.3, +17.1] | +8.7 [+7.8, +9.6] |
| same, **ratio 2, same deadlines** | **+8.3 [+7.2, +9.5]** | **+2.9 [+1.9, +3.7]** |
| same, ratio 2, own deadlines | +9.8 [+8.9, +10.8] | +3.7 [+2.9, +4.5] |
| our reshaping router, ratio 2 - ratio 3 (same deadlines) | -7.4 [-8.2, -6.5] | -5.8 [-6.8, -4.8] |
| Shiro 2022, ratio 2 - ratio 3 | -6.8 [-8.2, -5.3] | -2.7 [-3.4, -2.1] |
| deadline from ratio 2 - from ratio 3 (our router, both ratio 2) | +7.2 [+6.3, +8.4] | +3.2 [+2.5, +4.0] |

Absolute on-time, ratio 3 -> ratio 2 (same deadlines): our reshaping 48.9 -> 41.5 % (simple), 29.7 ->
23.9 % (Elfar); fixed-shape health-aware A* 33.2 % and 21.0 % in both.

What this means
- **About half (simple wear) to two thirds (Elfar wear) of our reshaping gain comes from the thin
  2x6 / 6x2 shapes**, which Elfar's 2:1 rule forbids. Under 2:1 the gain is smaller but still
  significant in both wear models (CIs exclude 0). The paper must report the ratio-2 number as the
  realistic one, or argue why 3:1 is safe on a real MEDA chip.
- Our router keeps its lead over Shiro 2022 under ratio 2 (41.5 vs 31.2 %, simple; 23.9 vs 19.7 %,
  Elfar).
- **Benchmark consequence:** a deadline computed from a reshaping droplet's least time changes when
  the shape library changes (+5 to +7 pts for every router, simple wear). v1.0 must fix ONE shape
  library for the deadline of each track (decided per track in Q1b), independent of the router's
  library.

What did not work
- **The stored Exp 11 "wear anticipation" results do not reproduce with today's code.** In r3_dl3,
  30 of 40 chip x router rows per wear model match the stored Exp 11 files exactly; all 20 that do
  not are the wear-anticipation router (simple wear: within -1.4 / +2.7 pts per chip; Elfar wear:
  every chip lower, 0.245-0.301 stored, 0.191-0.237 now, mean 26.8 -> 21.5 %). Running
  `exp11_lifetime_wear.py`'s own `run_chip`, unchanged, gives the new value (chip 3: 0.215), so it is
  not the copy. Most likely the code changed after the Exp 11 Elfar runs (git history only shows the
  30 Nov commits; not resolved). With today's code, wear anticipation under Elfar wear is **no better
  than fixed-shape A*** (21.5 vs 21.0 %). Together with P2b (-1.4 / -2.9 pts vs reshaping), wear
  anticipation should be dropped as a contribution.

Files: `experiments/exp26_aspect_ratio.py`, `experiments/exp26_summary.py`;
`results/aspect_ratio/` (runs.jsonl, SUMMARY.md, summary.csv, run_log.txt, per-job curves, 0.3 MB).

Next step: Q1 (build and commit the frozen task sets: `medaroute/tasksets.py` and
`experiments/build_tasksets_v1.py` are ready, tests in `tests/test_tasksets.py`).

## Protocol as documented in the script

`experiments/exp26_aspect_ratio.py`:

```text
Experiment 26 - Does the reshaping gain survive Elfar's 2:1 aspect-ratio limit? (backlog S1b)

Elfar et al. (IEEE TCAD 2022, Sec. V.B) limit a MEDA droplet's aspect ratio to 2:1 "to avoid
unintentional splitting". Our volume-12 shape library allows 3:1 (3x4, 4x3, 2x6, 6x2); under 2:1
only 3x4 and 4x3 are left. This re-runs the Experiment 11 lifetime set-up (one chip, 1,000 jobs
between 6 fixed sites, the same chips 2-11, the same seeds, both wear models) with the shape
library limited to max aspect ratio 3 (as Exp 11) and 2, for all four Exp 11 routers.
experiments/exp11_lifetime_wear.py is imported unchanged (its argv is set before the import).

The deadline matters: Exp 11 sets each job's deadline to 1.5x the least time of a reshaping
droplet *with the router's own shape library*, so removing 2x6 / 6x2 also loosens every deadline
(even the fixed-shape router, which never reshapes, changes score). `run_chip` below is Exp 11's,
except that the least time is computed on a second chip (same health map) with a separate
deadline library. Settings, as "library / deadline library":
  r3_dl3  Exp 11 as published (max ratio 3, deadline from ratio 3)
  r2_dl3  max ratio 2, the SAME deadlines as r3_dl3   <- the fair comparison
  r2_dl2  max ratio 2, deadline from ratio 2 (what a benchmark with a 2:1 rule would use)

  python experiments/exp26_aspect_ratio.py [--workers 14] [--chips 2 3 ...] [--tasks 1000]
Outputs: results/aspect_ratio/runs.jsonl (one line per model, setting, chip, router), curves/*.npz
```

`experiments/exp26_summary.py`:

```text
Summarise Experiment 26 (aspect ratio 2 vs 3).  python experiments/exp26_summary.py
Writes results/aspect_ratio/SUMMARY.md and summary.csv.
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp26_aspect_ratio.py [--workers 14] [--chips 2 3 ...] [--tasks 1000]
python experiments/exp26_summary.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp26_aspect_ratio.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--workers` | `14` | int |  |
| `--chips` | `list(range(2, 12))` | int (nargs +) |  |
| `--tasks` | `1000` | int |  |
| `--settings` | `list(SETTINGS)` | (nargs +) |  |
| `--models` | `["simple", "elfar"]` | (nargs +) |  |

**`exp26_summary.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/aspect_ratio/` (244 files): `SUMMARY.md`, `curves/` (240 files), `run_log.txt`, `runs.jsonl`, `summary.csv`
