# Experiment 32: Tier rule: best router vs median router

[<- Experiment 31](exp31.md) · [All experiments](README.md) · [Experiment 33 ->](exp33.md)

| | |
|---|---|
| **Question** | Should tiers come from the best or the median reference router? |
| **Result** | Under the best-router rule 12 of 22 'easy' settings still separate routers by >= 20 pts. Proposal: tiers from the median reference router, exclusion from the best router, frozen in the manifest. Not applied yet. |
| **Type** | Benchmark method / reproduction step |
| **When** | 23 Dec 2026 (phase: Benchmark) |
| **Scripts** | [`experiments/exp32_tier_rule.py`](../../experiments/exp32_tier_rule.py) |
| **Results** | [`results/tier_rule/`](../../results/tier_rule/) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)); laptop paths are where files were written on the project laptop._

### Research log, 2026-12-23 (14): Q2c, tier rule: best router vs median router (Experiment 32)

Backlog item: Q2c (analysis done; a proposal for v1.0, not yet applied to the leaderboard).

What was done
- `experiments/exp32_tier_rule.py`: from the stored runner results of B, R, M (2x) and ML (2x), the
  tier of every setting under the v1.0 rule (thresholds on the BEST reference router's on-time) and
  under a median rule (same thresholds on the MEDIAN reference router), plus how well each setting
  separates routers (spread = best - worst on-time). Analysis only, a few seconds.

Numbers (`results/tier_rule/SUMMARY.md`)

| track | rule | easy | medium | hard | stress | excluded | mean spread of the easy settings |
|---|---|---|---|---|---|---|---|
| B | best / median | 3 / 2 | 7 / 5 | 5 / 6 | 6 / 7 | 6 / 7 | 10.1 / 3.5 pts |
| R | best / median | 8 / 2 | 4 / 7 | 2 / 3 | 3 / 3 | 0 / 2 | 32.0 / 4.8 pts |
| M | best / median | 6 / 3 | 3 / 5 | 3 / 3 | 4 / 5 | 0 / 0 | 17.9 / 9.0 pts |
| ML | best / median | 5 / 1 | 1 / 4 | 0 / 1 | 0 / 0 | 0 / 0 | 33.2 / 12.0 pts |

- Under the best rule, **12 of the 22 "easy" settings still separate the routers by >= 20 pts**
  (largest: R hard 10 %, 68 pts; ML k4 30 %, 51 pts). The headline (medium + hard only) therefore
  throws away many of the settings where routers differ most.
- Under the median rule, the easy settings really are easy (mean spread 3.5-12 pts), and ML gets 4
  medium settings instead of 1.

What did not work / caveats
- The median rule also moves 3 settings to "excluded" (B soft_worn 80 %, R soft 90 % and R hard 20 %)
  because the MEDIAN router's eventual success is below 0.5, although the best router delivers.
  "Excluded" is meant for infeasible tasks, so feasibility should stay with the best router.
- A median depends on which routers are in the reference set. Tiers must therefore be computed once,
  on the frozen v1.0 reference set, and never updated when new routers are added (the spec's current
  text says tiers are recomputed when a new router beats s*; that would change with the median rule).

Proposal for v1.0 (to confirm with Gokul): tier = thresholds on the median on-time of the frozen
reference routers; "excluded" only if the best reference router's eventual success < 0.5; tiers
frozen in the task-set manifest. Not applied to `LEADERBOARD.md` yet.

Files: `experiments/exp32_tier_rule.py`, `results/tier_rule/` (per_setting.csv, SUMMARY.md).

Next step: if the proposal is accepted, write the tiers into the manifest and rebuild the leaderboard;
then R1 (learned routers) and T1 (submission guide).

## Protocol as documented in the script

`experiments/exp32_tier_rule.py`:

```text
Experiment 32 - Which tier rule? (backlog Q2c). Analysis of stored runner results only.

The v1.0 tier of a setting comes from the BEST reference router's on-time share s* (easy >= 0.85,
medium 0.40-0.85, hard 0.10-0.40, stress < 0.10 with eventual >= 0.5, else excluded). Exp 31 showed
that this labels 5 of 6 ML settings easy although three of the four routers are at 25-67 % there.
This compares, on every per-task track (B, R, M at 2x, ML at 2x), the best-router rule with a
median-router rule (same thresholds on the median reference router), and measures how well each
setting separates routers (spread = best - worst on-time).

  python experiments/exp32_tier_rule.py
Outputs: results/tier_rule/ (per-setting CSV, SUMMARY.md)
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp32_tier_rule.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp32_tier_rule.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/tier_rule/` (2 files): `SUMMARY.md`, `per_setting.csv`
