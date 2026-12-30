# Core evidence: the experiments a paper would rest on (as of Experiment 290)

A shortlist of 230 experiments, so that a paper can use a dozen and point to the rest. Numbers are copied from
`findings_2026-12-27.md`; each row names where the full result is. Figures are in `figures/`.

## Claim 1: planning health, speed and shape together beats every published router

| evidence | numbers | experiments | figure |
|---|---|---|---|
| Leaderboard against every published router | ours first on all 95 single-droplet tracks with all five planners, clear of zero on 94 | 34, 249 | fig_blockage |
| Against the closest prior model (health + morphing, Elfar et al.) | their objective (min expected cycles) run as a stand-in: behind ours on all 20 boards and 4 chip-life tracks, +32 to +38 on the realistic boards (+36 to +50 under the mean-health model, +38 over chip life there); bioassays last 1.2-1.5 x (v1.0 rule) and 2.5-3 x (diagonal rule) as many runs (under the mean-health model it finishes no run on time: about 1.5 x slower; breaking its ties by time does not fix it, and adding time to its cost with the best weight still leaves it 6 to 13 points behind, and 2.6 to 5.5 over chip life); with several droplets +34 to +36 | 245-247, 254, 261-266, 269 | fig_prior_objective, fig_cost_form |
| Exact for its objective | the plan is the minimum expected time over all adaptive policies (retry-in-place failures), checked by value iteration to 1e-16 | 248 | |
| Close to the provable best | 96-99 % of the exact on-time optimum (30 x 30, 60 x 60, 90 x 90, 30 x 60, diagonal rule, realistic boards) | 56, 137, 186, 194, 234 | |
| All three parts are needed | health x speed x shape ablation: every main effect > 0 on every board; on the realistic boards they reinforce each other (health x speed and speed x shape > 0, repeated on fresh task sets); health x speed needs the diagonal rule and holds for single routes only; over chip life all main effects and speed x shape hold | 35, 196, 197, 213, 231, 232, 235, 236, 239 | fig_ablation, fig_interactions |
| Never behind on any setting | 0 of 3,018 per-setting comparisons behind | 205-210, 214, 220, 222, 233, 237 | |
| The most realistic board | +35.2 (soft) and +20.0 (walls); +32.5 and +20.5 on fresh task sets; ahead under every variation tested | 220, 230, 237, 243, 253, 257, 258, 272, 290 | fig_realistic, fig_realistic_robustness |
| Over a chip's life | first on all 30 chip-life tracks (Exp 250); +3.7 (L-elfar, 30 x 30), +6.1 (60 x 60), +10.2 (realistic track; +9.5 on ten fresh chips), ahead on 10/10 chips | 34, 128, 221, 241, 250 | fig_chip_life |
| Robustness | chip size, deadlines, wrong move model, fault clusters, fresh task sets | 36, 41, 143, 176-181, 203, 212 | fig_robustness, fig_chip_size |
| Several droplets | first on all 19 multi-droplet tracks (Exp 252); joint planning ahead of every sequential router (+8.5 to +37; +11.0 on a fresh realistic set, +8.5 on the realistic board under the mean-health model, +24.2, +35.0 and +51.2 with four, five and six droplets there) | 86-99, 184, 209, 214, 222, 242, 252, 260, 273, 274 | fig_droplets, fig_droplet_count, fig_multi_parts |
| Cheap to run | tens of ms per plan up to 90 x 90; the exact optimum 5-17 x slower; Elfar et al.'s formal synthesis 5-48 s per job (their report) | 43, 238 | |
| Statistics | 605 of 607 "ours beats X" claims hold after Holm (the two that do not: joint over sequential reshaping with two droplets, at 3 T and with a 1-bit sensor) | 100, 102, 139, 154, 169, 177 | |

## Claim 2: self-calibrating health sensing

| evidence | numbers | experiments | figure |
|---|---|---|---|
| A low sensor costs most of the lead | 27.1 to 19.6 % on L-elfar | 146-149 | fig_self_calibration |
| Calibration restores it, no cost when correct | back to the correct-sensor level at every offset, drift, gain error, sudden fault | 148-156, 173, 199, 224, 229 | fig_self_calibration, fig_sudden_fault |
| As good as knowing the error | level with a router told the true offset (+0.8 on L-elfar) | 225 | |
| Works for others too | health-aware A* and joint planning with the same add-on | 157, 171 | |

## Claim 3: the benchmark

| evidence | where |
|---|---|
| Frozen, versioned tracks; 197 frozen task sets rebuild exactly | `medabench/tasks/`, `experiments/check_frozen_tasks.py` |
| Fixed v1.0 scoring and tiers | `docs/research/benchmark_spec.md`, `benchmark_metrics.md` |
| Every published router as a baseline | `benchmark/LEADERBOARD.md`, `baseline_fidelity.md` |
| Proposed v1.1 additions (30 x 60, diagonal rule, clusters, sensor faults) | `docs/research/v1_1_proposals.md` |

## Limits to state

See `limits.md`. The ones a reviewer will ask about first: loose deadlines on walled chips (no headroom, Exp 59),
clustered faults on soft chips (a ceiling, Exp 217), sensor-missed defects (little headroom for any router, Exp
218), joint planning adding little on a large chip with few droplets (Exps 226-227), simulation only.

## Still open before submission

- Kundu et al., ACM TIST 2025, sections 3-5: is morphing chosen because of electrode health? (novelty of claim 1)
- Baseline fidelity: Shiro et al.'s morphing time and anchoring, Keszocze et al.'s shape rules (`papers_needed.md`).
