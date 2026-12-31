#!/usr/bin/env bash
# Re-run the analysis of Experiments 34-300 (27-28 Dec 2026) from the stored router results.
#
# Router results (results/benchmark/<track>/<router>.npz) come from `python -m medabench.score --router R --track T`;
# the scripts below read them and rebuild the tables in results/<experiment>/SUMMARY.md and the numbers quoted in
# docs/research/log.md. Scripts that run routers themselves (they simulate) are marked "runs"; times are on 4 cores.
set -euo pipefail
cd "$(dirname "$0")/.."
run() { echo "== $*"; python "$@"; }

run experiments/exp34_published_routers.py          # scoring of every published router (needs results/benchmark)
run experiments/exp35_ablation.py
run experiments/exp36_deadline_sensitivity.py
run experiments/exp37_sensor_bits.py
run experiments/exp38_time_reward.py                # scoring of the time-reward Elfar rebuild (training: experiments/train_rl_baselines.py)
run experiments/exp40_task_budget.py
run experiments/exp41_fresh_task_sets.py
run experiments/exp42_critic_ml.py
run experiments/exp43_decision_time.py              # runs, timings depend on the machine
run experiments/exp44_reachable.py                  # runs, minutes
run experiments/exp45_chip_size.py
run experiments/exp46_unit_speed.py
run experiments/exp47_assay_deadline.py
run experiments/exp48_gain_by_level.py
run experiments/exp49_sensor_aware.py
run experiments/exp50_dice.py                       # runs, ~10 min
run experiments/exp51_portable_fingerprints.py
run experiments/exp52_liang_reshape_planner.py      # runs, ~7 min
run experiments/exp53_liang_blocked_reshape.py      # runs, ~10 min
run experiments/exp54_droplet_volume.py
run experiments/exp55_sensor_noise.py
run experiments/exp56_deadline_optimum.py           # runs, ~5 min
run experiments/exp56_deadline_optimum.py --dice
run experiments/exp57_sensing_gap.py                # runs, ~10 min
run experiments/exp58_deadline_dp_board.py
run experiments/exp59_optimum_by_deadline.py        # runs, ~15 min
run experiments/exp60_multi_headroom.py             # runs, ~35 min
run experiments/exp61_joint_on_time.py              # runs, ~25 min
run experiments/exp61_joint_on_time.py --board
run experiments/exp62_speed_model_mismatch.py
run experiments/exp63_four_droplets.py
run experiments/exp64_five_dice_board.py            # runs, ~10 min
run experiments/exp66_assay_life.py
run experiments/exp67_usage_spreading.py
run experiments/exp68_four_droplets_dice.py         # runs, ~45 min
run experiments/exp69_planning_time_new.py          # runs, ~15 min (timings depend on the machine)
run experiments/exp70_m_five_dice.py                # runs, ~25 min
run experiments/exp72_exact_choice_ml.py            # runs, ~10 min
run experiments/exp73_liang_four_droplet_failures.py  # runs, ~10 min
run experiments/exp74_liang_windowed.py             # runs, ~35 min
DEGRADE=1.0 run experiments/exp74_liang_windowed.py # runs, ~35 min
run experiments/exp75_lg_board.py                   # runs, ~40 min
DEGRADE=0.0 run experiments/exp75_lg_board.py
DEGRADE=1.0 run experiments/exp75_lg_board.py
run experiments/exp77_windowed_blind.py             # runs, ~70 min
run experiments/exp78_window_size.py                # runs, ~15 min
run experiments/exp79_catchup.py                    # runs, ~15 min
run experiments/exp80_dp_midpoint.py
run experiments/exp81_m_hard.py
run experiments/exp85_plan_choice_slack.py          # runs, ~35 min
run experiments/exp86_m_hard_dice.py               # runs, ~85 min
run experiments/exp87_m_hard_routable.py
run experiments/exp88_m_hard_elfar.py              # runs, ~75 min
run experiments/exp89_v_hard_routable.py
run experiments/exp90_m_hard_deadline.py
run experiments/exp91_seq_failures.py              # runs, ~10 min
run experiments/exp93_serial_routable.py           # runs, ~10 min
run experiments/exp94_cbs_budget.py                # runs, ~20 min (timings depend on the machine)
run experiments/exp97_five_droplets.py             # runs, ~45 min
run experiments/exp98_on_time_fast.py
run experiments/exp99_five_droplets_dice.py        # runs, ~25 min
run experiments/exp100_holm.py
run experiments/exp101_per_setting.py
run experiments/exp102_sequence_tests.py
run experiments/exp103_wear_rate.py                # needs the L-elfar-w05 / -w2 / -t35 / -t79 router results (~12 min to score)
run experiments/exp105_stale_health.py             # runs, ~10 min
run experiments/exp106_tier_choice.py
run experiments/exp107_m_hard_elfar_b1.py          # runs, ~35 min
run experiments/exp108_m_hard_b1_midpoint.py       # runs, ~45 min
# run experiments/exp109_large_chip.py             # runs, hours (two tasks never finish; stop it and use the summary)
run experiments/exp109_summary.py
run experiments/exp111_where_wear_goes.py
run experiments/exp112_m_hard_elfar_fast.py        # runs, ~25 min
run experiments/exp113_on_time_midpoint.py         # runs, ~25 min
run experiments/exp114_on_time_mid_dice.py         # runs, ~40 min
run experiments/exp115_m_hard_r.py                 # needs the M-hard-r router results (~45 min to score)
run experiments/exp116_m_hard_r2.py                # needs the M-hard-r2 router results (~60 min to score)
run experiments/exp117_m_hard_r2_dice.py           # runs, ~35 min
run experiments/exp118_m_hard_r2_fresh.py          # needs the M-hard-r2-alt1 router results (~30 min to score)
run experiments/exp119_v_hard_r.py                 # needs the V-hard-r router results (~8 min to score)
run experiments/exp120_v_hard_elfar_r.py           # needs the V-hard-elfar-r router results (~8 min to score)
run experiments/exp121_dice_design.py
run experiments/exp123_routable_dice.py            # needs --die 1 and 2 runs on V-hard-r and V-hard-elfar-r
run experiments/exp124_elfar_boards_dice.py        # needs --die 1 and 2 runs on V-soft-elfar and V-hard-elfar
run experiments/exp126_plan_time_size.py           # runs, ~3 min (timings depend on the machine)
run experiments/exp127_large_single.py             # needs the -s60 / -s90 router results (~15 min to score)
run experiments/exp128_life_s60.py                 # needs the L-*-s60 router results (~15 min to score)
run experiments/exp129_route_length.py             # seconds, after exps 45 and 127
run experiments/exp130_ablation_length.py          # ~1 min; needs abl-* scored on V-*-s60 / -s90 (~10 min)
run experiments/exp131_late_or_lost.py             # seconds, after exps 45 and 127
run experiments/exp132_deadline_size.py            # seconds, after exps 45 and 127
run experiments/exp133_multi_deadline.py           # ~1 min, stored multi-droplet results
run experiments/exp134_life_3k.py                  # needs the L-*-3k router results (~20 min to score)
run experiments/exp135_why_chips_die.py            # ~5 min with 4 processes
run experiments/exp136_spare_sites.py L-elfar      # ~5 min with 4 processes
run experiments/exp136_spare_sites.py L-simple
run experiments/exp137_optimum_large.py            # ~25 min with 4 processes
run experiments/exp138_assay_large.py              # seconds; needs the A-*-s48* router results (~15 min to score)
run experiments/exp139_holm_new.py                 # ~2 min
run experiments/exp140_elfar_large.py              # needs the V-*-elfar-s60 router results (~10 min to score)
run experiments/exp141_m_hard_s60.py               # needs the M-hard-r-s60 router results (~40 min to score)
run experiments/exp142_crowding.py                 # ~1 min
run experiments/exp143_scaling_table.py            # ~1 min, after exps 45, 127, 128, 137, 138, 141
run experiments/exp144_deadline_elfar.py           # seconds, after exp 140
run experiments/exp145_late_or_lost_elfar.py       # seconds, after exp 140
run experiments/exp146_sensor_bias.py              # seconds; needs the V-*-elfar-b?25 router results (~10 min)
run experiments/exp147_self_calibrating.py         # seconds; needs hv-calibrated scored on the six V-*-elfar* tracks (~15 min)
run experiments/exp148_calibrated_life.py          # seconds; needs the L-elfar-bm25 runs and hv-calibrated-chip on L-elfar (~10 min)
run experiments/exp149_calibration_bias_sizes.py   # seconds; needs the L-elfar-bm40/-bm10/-bp25 runs (~15 min)
run experiments/exp150_calibration_per_electrode.py  # seconds; needs the L-elfar-*sd* runs (~10 min)
run experiments/exp151_calibration_assays.py       # seconds; needs the A-*-c20(-bm25) runs (~15 min)
run experiments/exp152_drifting_sensor.py          # seconds; needs the L-elfar-drift runs (~5 min)
run experiments/exp153_calibration_1bit.py         # seconds; needs hv-calibrated-chip on L-elfar-b1 (~2 min)
run experiments/exp154_holm_calibration.py         # seconds
run experiments/exp155_calibration_noise.py        # seconds; needs hv-calibrated-chip on L-elfar-n* (~6 min)
run experiments/exp156_calibration_gain.py         # seconds; needs the L-elfar-x0* runs (~12 min)
run experiments/exp157_calibration_astar.py        # seconds; needs health-astar-calibrated-chip on four L-elfar tracks (~8 min)
run experiments/exp158_calibration_settings.py     # seconds; needs the hv-calibrated-chip-w*-e* runs (~16 min)
run experiments/exp159_hidden_defects.py           # ~1 min; needs the V-*-elfar-h03 runs (~10 min)
run experiments/exp160_defect_posterior.py         # ~1 min; needs hv-defect-posterior on four V-*-elfar* tracks (~10 min)
run experiments/exp161_defects_life.py             # seconds; needs the L-elfar-h03 runs (~8 min)
run experiments/exp163_learned_faulty_sensor.py    # seconds; needs elfar2023 on L-elfar-bm25 / -x05 (~3 min)
run experiments/exp164_calibration_by_age.py       # seconds
run experiments/exp165_calibration_large_chip.py   # ~1 min; needs the V-*-elfar-s60(-bm25) runs (~40 min)
run experiments/exp166_reshape_count.py            # seconds
run experiments/exp167_multi_life.py               # ~20 min with 4 processes
K=3 run experiments/exp167_multi_life.py           # ~60 min with 4 processes (Exp 168)
run experiments/exp169_holm_late.py                # ~1 min
TRACK=L-elfar-bm25 run experiments/exp167_multi_life.py   # ~45 min with 4 processes (Exp 170)
CAL=1 TRACK=L-elfar-bm25 run experiments/exp167_multi_life.py   # ~50 min with 4 processes (Exp 171)
CAL=1 run experiments/exp167_multi_life.py         # ~25 min with 4 processes (Exp 171, correct sensor)
EXP=226 TRACK=L-elfar-real run experiments/exp167_multi_life.py   # ~40 min with 4 processes (Exp 226)
EXP=227 K=3 TRACK=L-elfar-real run experiments/exp167_multi_life.py   # ~70 min with 4 processes (Exp 227)
run experiments/exp172_calibration_wear.py         # seconds; needs the L-elfar-*-bm25 wear-variant runs (~15 min)
run experiments/exp173_sudden_fault.py             # seconds; needs the L-elfar-step runs (~10 min)
run experiments/exp174_window_500.py              # seconds; needs hv-calibrated-chip-w500-e8 on 12 L-elfar tracks (~25 min)
run experiments/exp175_model_mismatch.py          # seconds; needs 4 routers on L-elfar-m07/-m15 (~15 min)
run experiments/exp176_model_mismatch_boards.py   # ~5 min; needs the five planners on V-*-elfar-m07/-m15 (~15 min)
run experiments/exp178_model_mismatch_mean.py     # ~5 min; needs the planners on V-soft/V-hard/L-simple-m07/-m15 (~20 min)
run experiments/exp179_calibration_two.py          # seconds; needs hv-calibrated2 on 5 L-elfar tracks, hv-known-k* (~12 min)
run experiments/exp180_model_mismatch_multi.py    # ~5 min; needs 5 routers on M-hard-r-m07/-m15 (~1.5 h with 4 processes)
run experiments/exp181_deadline_headline.py       # ~2 min
run experiments/exp182_chip_30x60.py              # ~3 min; needs the five planners on V-*-30x60 (~10 min)
run experiments/exp183_life_30x60.py              # seconds; needs 4 routers on L-*-30x60 (~15 min)
run experiments/exp184_multi_30x60.py             # ~3 min; needs 5 routers on M-hard-r-30x60 (~45 min with 4 processes)
run experiments/exp185_calibration_30x60.py       # seconds; needs 3 routers on L-elfar-30x60[-bm25] (~12 min)
run experiments/exp186_optimum_30x60.py           # ~15 min with 4 processes
run experiments/exp187_assay_30x60.py             # seconds; needs 4 routers on A-*-30x60 (~12 min)
run experiments/exp188_assay_calibration_30x60.py # seconds; needs 2 routers on A-*-30x60[-bm25] (~20 min)
run experiments/exp189_multi_elfar_30x60.py       # ~5 min; needs 5 routers on M-hard-r-elfar-30x60 (~1.5 h with 4 processes)
run experiments/exp190_diagonal_rule.py           # ~5 min; needs the planners on the -ds tracks (~30 min)
run experiments/exp191_reshape_one.py             # ~5 min; diagnostic, needs the planners on the -r1 tracks (~30 min)
run experiments/exp192_reshape_anchor.py          # ~5 min; check, needs the planners on the -ra tracks (~30 min)
run experiments/exp193_assay_30x60_ds.py          # seconds; needs 4 routers on A-*-30x60-ds (~15 min)
run experiments/exp194_optimum_ds.py              # ~15 min with 4 processes
run experiments/exp196_ablation_30x60.py          # ~3 min; needs the 3 ablation routers on V-*-30x60 (~10 min)
run experiments/exp197_ablation_ds.py             # ~3 min; needs the 3 ablation routers on V-*-ds (~10 min)
run experiments/exp198_calibration_ds.py          # seconds; needs 2 routers on L-elfar-ds[-bm25] (~10 min)
run experiments/exp199_sudden_fault_30x60.py      # seconds; needs 4 routers on L-elfar-30x60-step (~25 min)
run experiments/exp200_deadline_30x60.py          # ~2 min; stored results only
run experiments/exp201_plan_time_30x60.py         # ~2 min; timing, varies with the machine
run experiments/exp202_hidden_30x60.py            # ~1 min; needs 6 routers on V-*-elfar-30x60-h03 and 2 on L-elfar-30x60-h03 (~25 min)
run experiments/exp203_fresh_30x60.py             # ~3 min; needs 5 routers on V-*-30x60-alt1 (~15 min)
run experiments/exp204_multi_30x60_fresh.py       # ~1 min; needs 4 routers on M-hard-r-30x60-alt1 (~30 min)
run experiments/exp205_per_setting_30x60.py       # ~5 min; stored results only
run experiments/exp206_per_setting_30x30.py       # ~5 min; stored results only
run experiments/exp209_multi_ds.py                 # ~1 min; needs 4 routers on M-hard-r-ds (~45 min)
run experiments/exp214_multi_c2.py                 # ~1 min; needs 4 routers on M-hard-r-c2 (~45 min)
run experiments/exp222_multi_real.py               # ~1 min; needs 4 routers on M-hard-r-real (~30 min)
run experiments/exp223_multi_real_parts.py         # ~1 min; needs 2 routers on M-hard-r-elfar-30x60-ds/-c2 (~60 min)
run experiments/exp207_per_setting_multi.py       # ~2 min; stored results only
run experiments/exp208_per_setting_slack.py       # ~10 min; stored results only
run experiments/exp210_clusters.py                # ~8 min; needs 5 routers on V-*-c2 and V-*-30x60-c2 (~30 min)
run experiments/exp212_cluster_size.py            # ~5 min; needs 5 routers on V-*-c4 (~5 min)
run experiments/exp213_ablation_c4.py             # ~2 min; needs the 3 ablation routers on V-*-c4 (~5 min)
run experiments/check_frozen_tasks.py             # ~10 min; every frozen track builds the same tasks
run experiments/exp215_tight_deadline_dice.py     # ~1 min; needs dice 3-4 of 3 routers on V-hard-elfar (~10 min)
run experiments/exp216_size_vs_length.py          # ~2 min; stored results only
run experiments/exp217_optimum_clusters.py        # ~1 min; needs deadline-dp on V-soft-c2, V-soft-c4, V-soft-elfar-c4 (~6 min)
run experiments/exp218_hidden_oracle.py           # ~1 min; needs 3 routers on V-*-elfar-h03k (~5 min)
run experiments/exp219_known_model_boards.py      # ~1 min; needs hv-known-mean-k07/-k15 on V-*-m07/-m15 (~5 min)
run experiments/exp220_realistic_board.py         # ~3 min; needs 5 routers on V-*-elfar-real and 3 on L-elfar-real (~30 min)
run experiments/exp224_calibration_real.py        # seconds; needs 2 routers on L-elfar-real-bm25, 1 on L-elfar-real (~20 min)
run experiments/exp225_known_offset.py            # seconds; needs hv-known-offset-p25 on 3 -bm25 life tracks (~25 min)
run experiments/exp228_assay_calibration_real.py   # seconds; needs 2 routers on A-*-real-bm25, 1 on A-*-30x60-ds (~25 min)
run experiments/exp229_sudden_fault_real.py       # seconds; needs 4 routers on L-elfar-real-step, 1 on L-elfar-real (~40 min)
run experiments/exp230_fresh_real.py              # ~2 min; needs 5 routers on V-*-elfar-real-alt1 (~15 min)
run experiments/exp231_ablation_real.py           # ~2 min; needs the 3 ablation routers on V-*-elfar-real (~10 min)
run experiments/exp232_ablation_real_fresh.py     # ~2 min; needs the 3 ablation routers on V-*-elfar-real-alt1 (~10 min)
run experiments/exp233_per_setting_real_fresh.py  # seconds; after exp230
run experiments/exp234_optimum_real.py            # ~1 min; needs deadline-dp on V-*-elfar-real (~10 min)
run experiments/exp235_diagonal_mechanism.py      # ~5 min
run experiments/exp236_ablation_life_real.py      # seconds; needs the 5 missing corners on L-elfar-real (~10 min)
run experiments/exp237_deadline_real.py           # ~1 min; after exp220 and exp230
run experiments/exp238_decision_time_scale.py     # ~5 min; timings vary with the machine
for t in L-elfar L-elfar-ds L-elfar-30x60; do export TRACK=$t; run experiments/exp236_ablation_life_real.py; done; unset TRACK   # Exp 239; needs the 11 missing corners (~15 min)
run experiments/exp240_wear_ablation.py           # seconds; after Exps 236 and 239
run experiments/exp241_fresh_chips_life.py        # seconds; needs 4 routers on L-elfar-real-alt1 (~9 min)
run experiments/exp242_multi_real_fresh.py        # ~1 min; needs 4 routers on M-hard-r-real-alt1 (~15 min)
run experiments/exp243_coarse_sensor_real.py      # ~1 min; needs 6 routers on V-*-elfar-real-b1 (~12 min)
run experiments/exp244_fast_wear_real.py          # seconds; needs 4 routers on L-elfar-real-w05/-w03 (~15 min)
run experiments/exp245_formal_synthesis_objective.py  # ~1 min; after the ablations
run experiments/exp246_prior_objective_assays.py  # seconds; needs abl-health-reshape on A-*-30x60 and -ds (~14 min)
run experiments/exp247_prior_objective_ties.py    # ~2 min; needs abl-health-reshape-tb on 4 boards and L-elfar-real (~6 min)
run experiments/exp248_expected_time_exact.py     # ~5 min
run experiments/exp249_first_everywhere.py        # ~10 min
run experiments/exp250_first_life.py              # seconds
run experiments/exp251_first_assays.py            # seconds
run experiments/exp252_first_multi.py             # ~10 min
run experiments/exp253_volume_real.py             # ~1 min; needs the five planners on V-*-elfar-real-v20 (~12 min)
run experiments/exp254_prior_objective_multi.py   # ~1 min; needs joint-health-only on M-hard-r-real and -alt1 (~40 min)
run experiments/exp255_pick_on_time.py            # ~2 min; needs hv-pick-on-time on 8 boards (~30 min)
run experiments/exp256_adaptive.py                # ~1 min; needs hv-adaptive on 5 boards (~1.6 h)
run experiments/exp257_noise_real.py              # ~1 min; needs the five planners on V-*-elfar-real-n20 (~12 min)
run experiments/exp258_meanhealth_real.py         # ~1 min; needs the five planners on V-*-real (~5 min)
run experiments/exp259_meanhealth_life_real.py    # seconds; needs 4 routers on L-simple-real (~10 min)
run experiments/exp260_multi_meanhealth_real.py   # seconds; needs 4 routers on M-hard-r-real-mh (~10 min)
run experiments/exp261_prior_objective_meanhealth.py  # ~1 min; needs both stand-ins on V-*-real and L-simple-real (~15 min)
run experiments/exp262_assays_meanhealth_real.py   # seconds; needs 6 routers on A-*-real-mh (~25 min)
run experiments/exp263_prior_ties_assays.py       # seconds; needs abl-health-reshape-tb on the six realistic bioassay tracks (~15 min)
run experiments/exp264_cycles_vs_time.py          # ~2 min
run experiments/exp265_ties_wear_off.py           # ~1 min
run experiments/exp266_cycles_plus_time.py        # ~2 min; needs abl-health-lin-{01,03,1,3,10,30} on the four realistic boards (~25 min)
run experiments/exp267_cost_exponent.py           # ~2 min; needs abl-time-k{05,075,125,15,2} on the four realistic boards (~30 min)
run experiments/exp268_cost_exponent_life.py      # seconds; needs abl-time-k* on L-elfar-real and L-simple-real (~40 min)
run experiments/exp269_cycles_plus_time_life.py   # seconds; needs abl-health-lin-{1,3,10} on L-elfar-real and L-simple-real (~25 min)
run experiments/exp270_joint_plan_time.py         # ~25 min (the slowest joint plans take minutes)
run experiments/exp271_joint_plan_time_n5.py      # ~5 min
run experiments/exp271_joint_n5_scores.py         # ~1 min; needs joint-hv-nodes-5 on M-hard-r-real[-mh] (~5 min)
run experiments/exp272_aspect3_real.py            # ~1 min; needs the five planners on V-*-elfar-real-a3 (~10 min)
run experiments/exp273_four_droplets_real.py      # seconds; needs 4 routers on M-hard-r-real-k4 (~10 min)
run experiments/exp274_five_six_droplets_real.py  # seconds; needs 4 routers on M-hard-r-real-k56 (~25 min)
run experiments/exp275_joint_plan_time_k456.py    # ~40 min (slow tails)
run experiments/exp276_joint_plan_time_cached.py  # ~45 min
run experiments/exp278_cheaper_fallback_time.py   # ~70 min
run experiments/exp278_cheaper_fallback_scores.py # ~1 min; needs joint-hv-nodes-5-fb5k on the three realistic multi tracks (~40 min)
run experiments/exp280_prioritised_st.py          # ~1 min; needs joint-prioritised-st on the three realistic multi tracks (~15 min)
run experiments/exp281_prioritised_st_all.py      # ~1 min; needs joint-prioritised-st on six more multi tracks (~25 min)
run experiments/exp281_prioritised_st_time.py     # ~15 min
run experiments/exp282_order_search.py           # ~1 min; needs joint-prioritised-st-1order on five multi tracks (~25 min)
run experiments/exp283_multi_cost.py              # ~1 min; needs joint-prioritised-st-{time,health} on the three realistic multi tracks (~90 min)
run experiments/exp284_multi_deadlines.py         # ~1 min
run experiments/exp285_many_droplets_meanhealth.py # seconds; needs 4 routers on M-hard-r-real-mh-k456 (~25 min)
run experiments/exp286_many_droplets_fresh.py      # seconds; needs 4 routers on M-hard-r-real-k456-alt1 (~25 min)
run experiments/exp287_multi_sensor_b1.py         # seconds; needs 4 routers on M-hard-r-real-b1 (~20 min)
run experiments/exp288_order_rotations.py         # ~1 min; needs joint-prioritised-st-rot on the three realistic multi tracks (~15 min)
run experiments/exp288_order_rotations_time.py    # ~20 min
run experiments/exp289_indexed_checks_time.py     # ~15 min
run experiments/exp290_reshape_cost_real.py       # ~1 min; needs the five planners on V-*-elfar-real-r1 and -r2x (~25 min)
run experiments/exp291_speed_link_real.py         # ~1 min; needs the five planners on V-*-elfar-real-o2 and -o6 (~25 min)
run experiments/exp292_multi_speed_link.py        # seconds; needs 4 routers on M-hard-r-real-o6 (~35 min)
run experiments/exp293_life_speed_link.py         # seconds; needs 4 routers on L-*-real-o6 and L-elfar-real-s1 (~30 min)
run experiments/exp294_speed_link_parts.py        # ~1 min; needs abl-health-time and abl-health-reshape on the -o6 tracks (~15 min)
run experiments/exp295_speed_link_deadlines.py    # seconds; reads the Exp 291 tables
run experiments/exp296_assays_speed_link.py       # seconds; needs 5 routers on A-*-real-o6 (~60 min)
run experiments/exp297_speed_link_stronger.py     # seconds; needs the five planners on V-*-elfar-real-s1 (~10 min)
run experiments/exp298_wrong_speed_model.py       # seconds; needs hv-reshaping-v1speed and shiro2022-v1speed on V-*-elfar-real-o2/-o6/-s1 (~15 min)
run experiments/exp300_speed_rule_learnt.py       # seconds; needs hv-reshaping-speedcal on 8 V-*-elfar-real* and 2 L-elfar-real-* tracks (~40 min)
run experiments/exp177_holm_dec29.py              # ~1 min
run experiments/make_figures.py                    # seconds; figures/ from the stored results
