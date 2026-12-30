# Experiment 36: Deadline sensitivity

[<- Experiment 35](exp35.md) · [All experiments](README.md) · [Experiment 37 ->](exp37.md)

| | |
|---|---|
| **In one line** | Deadline sensitivity |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp36_deadline_sensitivity.py`](../../experiments/exp36_deadline_sensitivity.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/published_v1`](../../results/published_v1), [`results/deadline_sensitivity`](../../results/deadline_sensitivity), [`results/ablation`](../../results/ablation) |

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

## Protocol as documented in the script

`experiments/exp36_deadline_sensitivity.py`:

```text
Experiment 36: does the ranking of the routers depend on the deadline?

Rescores the stored per-task results of Experiment 34 (results/published_v1/*_long.csv) with
deadline slacks s = 1.25, 1.5, 2, 3 (on time = delivered and t <= ceil(s T)). For each slack the
tiers are recomputed from the results at that slack (best reference router), and the headline is the
mean on-time success over the medium and hard settings. Also reports the mean over ALL settings
(no tiers), which does not depend on the tier rule. Output: results/deadline_sensitivity/.

    python experiments/exp36_deadline_sensitivity.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp36_deadline_sensitivity.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp36_deadline_sensitivity.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/published_v1` (148 files): `A-invitro_jobs.csv`, `A-pcr_jobs.csv`, `A-protein_jobs.csv`, `L-elfar_jobs.csv`, `L-simple_jobs.csv`, `M-2to1_long.csv`, `M_long.csv`, `SUMMARY.md`, `T_M-2to1.npy`, `T_M-hard-elfar.npy`, `T_M-hard-r-30x60-alt1.npy`, `T_M-hard-r-30x60.npy`, `T_M-hard-r-c2.npy`, `T_M-hard-r-ds.npy`, `T_M-hard-r-elfar-30x60-c2.npy`, `T_M-hard-r-elfar-30x60-ds.npy`, `T_M-hard-r-elfar-30x60.npy`, `T_M-hard-r-m07.npy`, `T_M-hard-r-m15.npy`, `T_M-hard-r-real-alt1.npy`, `T_M-hard-r-real-mh.npy`, `T_M-hard-r-real.npy`, `T_M-hard-r-s60.npy`, `T_M-hard-r.npy`, `T_M-hard-r2-alt1.npy`, `T_M-hard-r2.npy`, `T_M-hard.npy`, `T_M-k4.npy`, `T_V-hard-30x60-alt1.npy`, `T_V-hard-30x60-c2.npy`, `T_V-hard-30x60.npy`, `T_V-hard-alt1.npy`, `T_V-hard-alt2.npy`, `T_V-hard-c2.npy`, `T_V-hard-c4.npy`, `T_V-hard-ds.npy`, `T_V-hard-elfar-30x60-alt1.npy`, `T_V-hard-elfar-30x60-c2.npy`, `T_V-hard-elfar-30x60-h03.npy`, `T_V-hard-elfar-30x60.npy` ...
- `results/deadline_sensitivity` (5 files): `SUMMARY.md`, `SUMMARY_30x60_ds.md`, `SUMMARY_tight_dice.md`, `V-hard-elfar_five_long.csv`, `sensitivity.csv`
- `results/ablation` (43 files): `SUMMARY.md`, `SUMMARY_30x60.md`, `SUMMARY_c4.md`, `SUMMARY_cycles_vs_time.md`, `SUMMARY_diagonal_mechanism.md`, `SUMMARY_ds.md`, `SUMMARY_formal_synthesis.md`, `SUMMARY_formal_synthesis_meanhealth.md`, `SUMMARY_formal_synthesis_ties.md`, `SUMMARY_length.md`, `SUMMARY_life_L-elfar-30x60.md`, `SUMMARY_life_L-elfar-ds.md`, `SUMMARY_life_L-elfar.md`, `SUMMARY_life_real.md`, `SUMMARY_real.md`, `SUMMARY_real_alt1.md`, `SUMMARY_wear.md`, `V-hard-30x60_abl_long.csv`, `V-hard-c4_abl_long.csv`, `V-hard-ds_abl_long.csv`, `V-hard-elfar-30x60_abl_long.csv`, `V-hard-elfar-c4_abl_long.csv`, `V-hard-elfar-ds_abl_long.csv`, `V-hard-elfar-real-alt1_abl_long.csv`, `V-hard-elfar-real_abl_long.csv`, `V-hard-elfar-real_ties_long.csv`, `V-hard-elfar_long.csv`, `V-hard-elfar_ties_long.csv`, `V-hard-real_prior_long.csv`, `V-hard_long.csv`, `V-soft-30x60_abl_long.csv`, `V-soft-c4_abl_long.csv`, `V-soft-ds_abl_long.csv`, `V-soft-elfar-30x60_abl_long.csv`, `V-soft-elfar-c4_abl_long.csv`, `V-soft-elfar-ds_abl_long.csv`, `V-soft-elfar-real-alt1_abl_long.csv`, `V-soft-elfar-real_abl_long.csv`, `V-soft-elfar-real_ties_long.csv`, `V-soft-elfar_long.csv` ...
