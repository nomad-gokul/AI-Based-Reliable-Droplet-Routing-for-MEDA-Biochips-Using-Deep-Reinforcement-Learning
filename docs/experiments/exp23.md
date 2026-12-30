# Experiment 23: Benchmark difficulty tiers from stored results

[<- Experiment 22](exp22.md) · [All experiments](README.md) · [Experiment 24 ->](exp24.md)

| | |
|---|---|
| **Question** | Which settings of tracks B and M are easy / medium / hard / stress / excluded under the tier rule? |
| **Result** | Tiers assigned for B (3 sub-tracks) and M; with a 1.5x deadline half of the multi-droplet levels (8 of 16) are stress tier, which led to Experiment 24. |
| **Type** | Benchmark method / reproduction step |
| **When** | 17 Dec 2026 (phase: Benchmark) |
| **Scripts** | [`experiments/exp23_tier_calibration.py`](../../experiments/exp23_tier_calibration.py) |
| **Results** | [`results/benchmark_tiers/tiers.csv`](../../results/benchmark_tiers/tiers.csv), [`docs/research/benchmark_spec.md`](../../docs/research/benchmark_spec.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)); laptop paths are where files were written on the project laptop._

### Research log, 2026-12-17: P1, benchmark spec and difficulty tiers (Experiment 23)

Backlog item: P1 (done). New item P1b split off.

What was done
- `docs/research/benchmark_spec.md` (draft v0.1): design principles (frozen tasks, common random
  numbers, one router API), the common chip/droplet/wear model, 8 tracks each tied to an existing
  protocol (B blockage = Exp 6, R reshaping = Exp 9/10, M multi-droplet = Exp 12/13/20, L lifetime =
  Exp 11/16, S sensing = Exp 17, D hidden defects = Exp 18, A bioassays = Exp 14, LG Liang meda-env
  = Exp 21/22), time budgets (1.5x deadline, 10x eventual, Liang's own step limit for LG), task-set
  sizes and seeds, train/val/test split, and the reference routers already run per track.
- Difficulty tiers defined by a rule on the best reference router's on-time success s* and
  eventual success e*: easy s* >= 0.85, medium 0.40-0.85, hard 0.10-0.40, stress s* < 0.10 with
  e* >= 0.50 (scored on eventual success and time), excluded otherwise.
- Experiment 23 (`experiments/exp23_tier_calibration.py`): applies the rule to the stored Exp 6 and
  Exp 13 result tables. No new simulation (runs in about 1 s), so no visible-window run today.

Numbers (Experiment 23, `results/benchmark_tiers/tiers.csv`; best router is health-aware A* in B,
joint planning in M at most levels)
- B soft 3x3: easy 10-30 % (s* 0.997 / 0.970 / 0.860), medium 40 % (0.617), hard 50-60 %
  (0.277, 0.103), stress 70-80 % (s* 0.023 / 0.003, e* 0.950 / 0.817), excluded 90 % (e* 0.273).
- B soft + worn: no easy level (s* 0.647 at 10 %), medium 10-20 %, hard 30-40 %, stress 50-80 %,
  excluded 90 %.
- B hard walls + worn (1x1): medium 10-40 % (0.837 ... 0.420), hard 50 % (0.167), excluded 60-90 %
  (e* 0.177 at 60 %; only 25 % / 2 % of goals reachable at 60 / 70 %).
- M 2 droplets: easy 10-20 % (0.985, 0.880), medium 30 % (0.610), hard 40 % (0.260), stress 50-80 %.
- M 3 droplets: easy 10 % (0.945), medium 20-30 % (0.810, 0.515), hard 40 % (0.175), stress 50-80 %.

What did not work / issues found
- The 1.5x deadline makes half of the multi-droplet levels (8 of 16) stress tier: on-time success
  <= 0.055 for every router while every droplet is eventually delivered on >= 98.5 % of tasks. As it
  stands these levels cannot separate routers on on-time success. Split off as P1b.
- The easy tier leaves only 0.003-0.14 on-time success to gain, so the headline leaderboard number
  is set to the mean over medium + hard.
- Tiers for tracks L, S, D, A and LG could not be computed: their stored summaries do not have the
  per-setting best-router rows needed (and the Exp 21 per-game CSVs are not in this worktree). Left
  for R2.

Files: `docs/research/benchmark_spec.md` (new), `experiments/exp23_tier_calibration.py` (new),
`results/benchmark_tiers/tiers.csv` (new), `docs/research/backlog.md` (P1 ticked, P1b added).
No package code touched, so no tests were run.

Next step: P1b (multi-droplet deadline: re-run the Exp 13 reference routers on 50-80 % blocked with a
2x deadline, about 1 hour on 14 processes), then P2 (metric formulas and the scoring script).

## Protocol as documented in the script

`experiments/exp23_tier_calibration.py`:

```text
Experiment 23 - Difficulty tiers for the MEDA routing benchmark, from stored reference results.

No new simulation. Reads the stored result tables of Experiment 6 (blockage sweep, single
droplet) and Experiment 13 (joint planning, 2 and 3 droplets) and assigns every setting a
difficulty tier from the on-time success s* of the BEST reference router in that setting:

  easy     s* >= 0.85
  medium   0.40 <= s* < 0.85
  hard     0.10 <= s* < 0.40
  stress   s* < 0.10 and best eventual success (10x budget) >= 0.50
           (scored on eventual success and routing time only)
  excluded s* < 0.10 and best eventual success < 0.50 (mostly infeasible tasks)

The rule is defined in docs/research/benchmark_spec.md (section "Difficulty tiers").

  python experiments/exp23_tier_calibration.py
Output: results/benchmark_tiers/tiers.csv
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp23_tier_calibration.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp23_tier_calibration.py`**

_No command-line options (settings are fixed in the script)._
