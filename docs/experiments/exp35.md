# Experiment 35: Ablation health x speed x shape

[<- Experiment 34](exp34.md) · [All experiments](README.md) · [Experiment 36 ->](exp36.md)

| | |
|---|---|
| **In one line** | Ablation health x speed x shape |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp35_ablation.py`](../../experiments/exp35_ablation.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/ablation`](../../results/ablation), [`results/deadline_sensitivity`](../../results/deadline_sensitivity) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (2): ablation health x speed x shape (Experiment 35); deadline sensitivity (Experiment 36)

Experiment 35. All eight combinations of three switches of the planner (health in the step cost, shape-dependent
duration in the step cost, reshaping allowed) on the four 2:1 V tracks, scored on the frozen Exp 34 tiers.
Three new ablation routers in `medabench/routers.py` (abl-time, abl-health-time, abl-health-reshape).
- The full router is first on all four tracks.
- V-soft: health +15.8 [+13.6, +18.0] pts, speed +8.3, shape +2.3, speed x shape +2.3 (2^3 contrasts / 4).
  Adding only the speed term to health-aware A* (fixed shape) gives 43.6 % against 37.6 %; letting it also reshape
  gives 47.1 %. Reshaping with health but without the speed term gives no gain at all (37.6 %).
- V-hard (walls): shape +9.6 is the largest effect, health +6.0, speed +5.8.
- V-soft-elfar: health +26.3, speed +10.2, shape +3.8, speed x shape +4.2. V-hard-elfar: health +13.4, speed +5.5,
  shape +5.1.
- Reading: under the 2:1 limit, reshaping pays only together with the speed model (positive speed x shape
  interaction on every track); its own share of the lead is about a third on soft chips and the largest single part
  on chips with walls.

Experiment 36. The stored Exp 34 results rescored with deadlines 1.25x, 1.5x, 2x and 3x.
- The reshaping router is first by mean on-time over all settings at every slack on V-soft, V-soft-elfar and
  V-hard-elfar, and joint planning on M; on V-hard at 3x every reshaping router reaches the same 53.8 %.
- Second place depends on the deadline: at 1.25x Shiro 2022 beats health-aware A* on V-soft (20.2 % against 19.1 %
  over all settings), at 1.5x and above health-aware A* is ahead. Tight deadlines reward speed, loose ones health.
- The rebuilt Elfar 2023 gains most from a loose deadline (V-soft-elfar: 6.7 % at 1.5x, 34.7 % at 3x, level with
  Shiro 2022 at 34.9 %), as expected of a router that counts moves rather than time.

Files: `experiments/exp35_ablation.py`, `experiments/exp36_deadline_sensitivity.py`, `results/ablation/`,
`results/deadline_sensitivity/`, `results/benchmark/V-*/abl-*`.

Next step: track M with the 2:1 library (does joint planning's lead hold), then sensor precision.

### Research log, 2026-12-30 (11): where the realistic boards' interactions come from (analysis of Exps 35, 196, 197, 213, 231)

No new runs. The two-way interactions on the Elfar-model boards, read from the committed ablation summaries
(points, 95 % paired bootstrap CI; tiers come from each board's own results, so the boards are compared only roughly):
  | board | health x speed | speed x shape |
  |---|---|---|
  | V-soft-elfar (30 x 30) | -3.9 [-5.3, -2.6] | +4.2 [+3.4, +5.0] |
  | V-soft-elfar-30x60 | +0.9 [-1.3, +3.0] | +5.6 [+3.8, +7.3] |
  | V-soft-elfar-c4 (4 x 4 clusters) | -2.3 [-3.1, -1.4] | +1.3 [+0.9, +1.8] |
  | V-soft-elfar-ds (diagonal rule) | +7.0 [+5.2, +8.9] | +6.7 [+5.4, +8.0] |
  | V-soft-elfar-real (all three, 2 x 2 clusters) | +9.2 [+7.6, +11.0] | +6.5 [+5.4, +7.6] |
  | V-hard-elfar (30 x 30) | -2.5 [-3.4, -1.7] | +2.3 [+1.8, +2.9] |
  | V-hard-elfar-30x60 | -0.6 [-1.3, +0.1] | +3.1 [+2.6, +3.7] |
  | V-hard-elfar-c4 | -3.7 [-4.5, -2.9] | +4.6 [+4.0, +5.1] |
  | V-hard-elfar-ds | +1.0 [-0.1, +1.9] | +6.3 [+5.6, +7.0] |
  | V-hard-elfar-real | +4.2 [+3.4, +5.0] | +11.7 [+11.0, +12.4] |

What this says
- The positive health x speed interaction appears only with Shiro et al.'s diagonal rule: it is negative on the
  30 x 30 and clustered boards, near zero at 30 x 60, and +7.0 on the soft chip once the diagonal rule is on. The
  same holds on the mean-health boards (V-soft-ds +5.5, V-hard-ds +0.9, against -0.5 and -1.7 without it).
- Speed x shape is positive everywhere and largest when all three realistic rules are on together (+11.7 on the
  walled chip, against +6.3 or less for any one rule alone), so on that board the rules add more than their parts.
- Why the diagonal rule makes health and speed work together is not checked. A likely reason, not tested: under the
  h + w rule a diagonal step's time depends on the droplet's shape and the health of the cells it crosses at once, so
  a router needs both to judge it.
- For the paper: the case for planning the three together is strongest under the diagonal rule, and the claim
  should say so rather than state the interaction for every board.

## Protocol as documented in the script

`experiments/exp35_ablation.py`:

```text
Experiment 35: where does the reshaping router's gain come from? A 2 x 2 x 2 ablation.

Three switches of the planner's step cost and state space, all eight combinations, on the four
realistic-droplet tracks with Elfar's 2:1 shape limit (V-*):
  health  the step cost divides by the move's success probability (it reads the health map)
  speed   the step cost counts the move's shape-dependent duration
  shape   the planner may change the droplet's shape
Five corners are published or reference routers (A*, health-aware A*, Keszocze 2017 = shape,
Shiro 2022 = speed + shape, ours = all three); the other three are ablation routers
(medabench/routers.py: abl-time, abl-health-time, abl-health-reshape).

Scored with the v1.0 rules; the tiers are the frozen labels of Experiment 34 (from the reference
routers), so every corner is scored on the same settings. Effects are 2^3 factorial contrasts of the
headline (points), with paired bootstrap CIs over tasks.

    python -m medabench.score --router abl-time --track V-soft ...   (see run_abl.sh in the log)
    python experiments/exp35_ablation.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python -m medabench.score --router abl-time --track V-soft ...   (see run_abl.sh in the log)
python experiments/exp35_ablation.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp35_ablation.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/ablation` (43 files): `SUMMARY.md`, `SUMMARY_30x60.md`, `SUMMARY_c4.md`, `SUMMARY_cycles_vs_time.md`, `SUMMARY_diagonal_mechanism.md`, `SUMMARY_ds.md`, `SUMMARY_formal_synthesis.md`, `SUMMARY_formal_synthesis_meanhealth.md`, `SUMMARY_formal_synthesis_ties.md`, `SUMMARY_length.md`, `SUMMARY_life_L-elfar-30x60.md`, `SUMMARY_life_L-elfar-ds.md`, `SUMMARY_life_L-elfar.md`, `SUMMARY_life_real.md`, `SUMMARY_real.md`, `SUMMARY_real_alt1.md`, `SUMMARY_wear.md`, `V-hard-30x60_abl_long.csv`, `V-hard-c4_abl_long.csv`, `V-hard-ds_abl_long.csv`, `V-hard-elfar-30x60_abl_long.csv`, `V-hard-elfar-c4_abl_long.csv`, `V-hard-elfar-ds_abl_long.csv`, `V-hard-elfar-real-alt1_abl_long.csv`, `V-hard-elfar-real_abl_long.csv`, `V-hard-elfar-real_ties_long.csv`, `V-hard-elfar_long.csv`, `V-hard-elfar_ties_long.csv`, `V-hard-real_prior_long.csv`, `V-hard_long.csv`, `V-soft-30x60_abl_long.csv`, `V-soft-c4_abl_long.csv`, `V-soft-ds_abl_long.csv`, `V-soft-elfar-30x60_abl_long.csv`, `V-soft-elfar-c4_abl_long.csv`, `V-soft-elfar-ds_abl_long.csv`, `V-soft-elfar-real-alt1_abl_long.csv`, `V-soft-elfar-real_abl_long.csv`, `V-soft-elfar-real_ties_long.csv`, `V-soft-elfar_long.csv` ...
- `results/deadline_sensitivity` (5 files): `SUMMARY.md`, `SUMMARY_30x60_ds.md`, `SUMMARY_tight_dice.md`, `V-hard-elfar_five_long.csv`, `sensitivity.csv`
