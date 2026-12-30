# All experiments

One page per experiment: question, set-up, every parameter, result tables, findings (negative ones included), and how to reproduce it. Experiment numbers follow the order the work was done. There is no Experiment 5 (that number was used for an animated demo that was never committed); Experiments 3b and 7b are on the pages of 3 and 7. Experiments 1-33 have a hand-written summary; for Experiments 34-265 the page is built from the research log entry, the script and its options, and the one-line statement is the log heading. The consolidated statements of Experiments 34-265 are in [`../research/findings_2026-12-27.md`](../research/findings_2026-12-27.md) and [`../research/core_evidence.md`](../research/core_evidence.md); all findings in one place: [`../findings.md`](../findings.md).

## Experiments 1-33

| # | Experiment | Phase | When | Type | Main result |
|---|---|---|---|---|---|
| [1](exp01.md) | The two baselines on one task | Foundations | Sep 2026 | Positive result | Same path length (23 moves), but health-aware A* curves around weak electrodes: expected routing time ~33 -> ~29 cycles (about 12 % faster). |
| [2](exp02.md) | Success rate vs degradation level | Foundations | Sep 2026 | Positive result | Health-aware A* wins at every level; at 70 % degradable 49.2 % vs 22.8 % success (2.2x). |
| [3](exp03.md) | Chip lifetime (and 3b: why mean health hides the gain) | Foundations | Sep-Oct 2026 | Positive result | Health-aware A*: 397 vs 241 tasks before first failure, 72 % vs 47 % overall success. It spreads wear over ~40 % more electrodes, so chip-wide mean health is slightly lower (0.755 vs 0.79) although dead electrodes are fewer (127 vs 144). Mean health is a poor lifetime metric. |
| [4](exp04.md) | First PPO agents (with and without the health map) | Foundations | Sep 2026 | Negative result | Both agents learn (0.684 / 0.662 test success) and beat A* (0.644) but not health-aware A* (0.788); the health map did not help yet. |
| [6](exp06.md) | Routing vs blockage percentage (supervisor's main axis) | Foundations | Sep 30 - Oct 2026 | Positive result | Health-aware A* wins at every blockage level (40 % blocked: 62 % vs 31 % on time; 80 %: 82 % vs 29 % delivered eventually). PPO performs about like plain A*. |
| [7](exp07.md) | A health-aware PPO that beats both PPO agents (and 7b: exact optimum) | Learning | Oct - Nov 2026 | Positive and negative results | Droplet-centred view + cost-to-go + warm start beats both PPO baselines at every level over 3 seeds (187 vs 148/151 at 40 %), but stays below health-aware A* (194). The exact deadline-optimal router beats health-aware A* by at most 4 of 300 tasks. |
| [8](exp08.md) | First step towards multi-droplet routing | Multi-droplet | Nov 2026 | Positive result | Yes, and the gap grows with blockage (3 droplets, 70 % blocked: 146-150 vs 58 delivered). Simple priority planning helps on lightly blocked chips. |
| [9](exp09.md) | Health-aware droplet reshaping | Reshaping | Nov 2026 | Positive result | Largest single gain of the project: 50 % blocked 137 vs 90 on time; 90 % blocked 220 vs 87 delivered; walls at 10 %: 258 vs 71. Reshaping without health gives no gain on soft chips. |
| [10](exp10.md) | Comparison with published MEDA routers, realistic droplet | Reshaping | 30 Nov 2026 | Positive result | Beats both at every blockage level in both chip models on all 3 task sets (40 % blocked: 125 vs 79 Shiro vs 46 Keszocze; health-aware A* 92). Lead over Shiro is only 6-12 % with walls. |
| [11](exp11.md) | Chip lifetime with reshaping; wear anticipation (negative) | Reshaping | 30 Nov 2026 | Positive and negative results | Reshaping: 49 % of tasks on time vs 38 % (Shiro) vs 33 % (health-aware A*). Wear anticipation gave no gain (47 %); negative result. |
| [12](exp12.md) | Several shape-changing droplets at once (prioritised) | Multi-droplet | 30 Nov 2026 | Positive result | Yes: 2 droplets, 30 % blocked, 102 vs 67 (Shiro) vs 58 (health-aware A*) on time. Shiro collapses at high blockage with several droplets. |
| [13](exp13.md) | Joint planning of several droplets (CBS + dependency graph) | Multi-droplet | 30 Nov - 1 Dec 2026 | Positive result | Largest multi-droplet gain: with 3 droplets +41-65 % on-time tasks over sequential planning at 10-30 % blocked (20 % blocked: 162 vs 98), and 12-20 % faster. |
| [14](exp14.md) | Published degradation model and published bioassays | Realism | 1 Dec 2026 | Positive result | Ranking holds and margins grow (30 % blocked: 140 vs 61 on time). Bioassays: most completed runs on every assay, but absolute numbers are small because fixed module sites wear out within a few runs. |
| [15](exp15.md) | A health-aware learned router by imitation | Learning | 1 Dec 2026 | Positive and negative results | Imitation (BC + DAgger) + cautious fine-tuning: 0.740 with health vs 0.662 without (+8 pts). Does not beat health-aware A* (0.788); the exact optimum is only 0.796. Plain PPO stays at 0.65-0.69 whatever is changed. |
| [16](exp16.md) | Chip-lifetime benchmark and wear-aware A* | Lifetime | 1 Dec 2026 | Negative result | Wear-aware A* matches health-aware A* (0.715 vs 0.716); even knowing the true decay factors gains < 1 pt. 57 % of the lost success is at the fixed sites' own electrodes, which no route can avoid. Negative for routing; the lever is moving the sites. |
| [17](exp17.md) | Sensing-aware routing: do routers need a health map? | Sensing | 1 Dec 2026 | Positive and negative results | Reading the whole map every job loses 18 pts of on-time jobs and 107 jobs of life. Routing on actuation counts alone (zero reads) reaches 96-100 % of perfect knowledge. Selective reads stay within 1.8 pts of perfect knowledge at 1-6 % of the read cost, but beat a zero-read belief only when there are dead electrodes at start. |
| [18](exp18.md) | Hidden electrode defects that sensing cannot see | Sensing | 1 Dec 2026 | Positive and negative results | With clustered defects (Elfar's fault model) the Bayesian defect belief closes 72-88 % of the gap to perfect knowledge (+6.5 pts at 5 % in 2x2 clusters); a failure-count blacklist closes 15-40 %. Single scattered defects plus sudden faults: no significant gain (+0.3). |
| [19](exp19.md) | Where could a learned router win at all? (headroom audit) | Learning | 1 Dec 2026 | Positive and negative results | Single droplet: +1 to +4 tasks of 300. Execution decisions (who goes first): at most +0.3 to +3 pts; re-planning after every failure hurts (-10 to -18 pts). The real room is choosing the joint plan for 3 droplets: +7.9 pts. |
| [20](exp20.md) | A learned plan critic for several droplets | Learning | 1 Dec 2026 | Positive result | Critic beats the joint planner on all 300 three-droplet tasks: 58.5 % vs 54.0 % (+4.5 pts, CI +3.0..+6.2; 30 % blocked +8.6), equal to a 40-runs-per-plan simulation pick at 0.1 ms vs 388 ms. Holds for 4 droplets and a 40x40 chip. End-to-end PPO executor did not beat the planner (negative). |
| [21](exp21.md) | Inside Liang et al.'s published simulator (meda-env) | External validation | 7 Dec 2026 | Positive and negative results | Clean games, 2 droplets on a wearing chip: 40.2 % (health-aware planner) vs 32.0 % (health-blind) vs 24.5 % (their static router); fresh chip, 3 droplets: 70.2 vs 30.0. Retraining their MARL on a CPU reached only random level (negative; no claim about their trained agents). |
| [22](exp22.md) | Reshaping headroom in Liang et al.'s simulator | Benchmark | 8 Dec 2026 | Negative result | Local headroom is small: +0.01 to +0.03 move-success probability, about 5 % fewer expected tries per move on the half-degradable chip. Fully degradable chips die after ~1,000 games whatever the shape. Path-level gain not measured yet (backlog S2). |
| [23](exp23.md) | Benchmark difficulty tiers from stored results | Benchmark | 17 Dec 2026 | Benchmark method | Tiers assigned for B (3 sub-tracks) and M; with a 1.5x deadline half of the multi-droplet levels (8 of 16) are stress tier, which led to Experiment 24. |
| [24](exp24.md) | Multi-droplet deadline for the benchmark | Benchmark | 18 Dec 2026 | Benchmark method | 2x chosen: halves the stress levels (8 -> 4) and separates routers more. At 2x: joint planning 43 % vs sequential reshaping 33 % vs health-aware A* 24 % vs Shiro 21 % (headline settings). Reproduces Exp 12/13 on 64/64 rows. |
| [25](exp25.md) | Experiment 18 re-run with per-job data; v1.0 deadline rule | Benchmark | 23 Dec 2026 | Benchmark method | 389 of 396 runs reproduce exactly (7 differ late in the sequence; cause open). Pooled: ours +3.0 pts over counts, but no significant gain in the realistic single-defect + sudden-fault setting. Deadline rule fixed to t <= ceil(sT). |
| [26](exp26.md) | Reshaping gain under Elfar's 2:1 aspect-ratio limit | Benchmark | 23 Dec 2026 | Negative result | About half (simple wear) to two thirds (Elfar wear) of the gain came from the thin shapes: +15.7 -> +8.3 pts and +8.7 -> +2.9 pts, both still significant. Also found that the stored Exp 11 wear-anticipation rows do not reproduce. |
| [27](exp27.md) | Benchmark runner reproduces Exps 6 and 24 (tracks B, M) | Benchmark | 23 Dec 2026 | Benchmark method | Track B 54/54 rows and track M 12,800/12,800 task results identical. Found that Exp 6 already used t <= D. |
| [28](exp28.md) | Sequence tracks D and S through the runner | Benchmark | 23 Dec 2026 | Benchmark method | 283/283 chip runs identical job by job. v1.0: track D ours +1.6 pts over counts (single defects); track S: reading health does not pay (ours level with none/counts). |
| [29](exp29.md) | Tracks LG and L through the runner | Benchmark | 23 Dec 2026 | Benchmark method | 90/90 chip runs (180,000 games) identical to Exp 21. Track L under 2:1: reshaping +10.1 pts (simple) / +3.2 (Elfar) over fixed-shape health-aware A*; wear anticipation worse everywhere (dropped). LG degrade 0.5: health awareness +1.1 pts. |
| [30](exp30.md) | Track R through the runner (reproduces Exp 9) | Benchmark | 23 Dec 2026 | Benchmark method | 68/68 rows identical. v1.0: health-aware reshaping A* 49.5 % vs health-aware A* 20.4 % (+29.1 pts). |
| [31](exp31.md) | Track ML through the runner (4 droplets, 40x40) | Benchmark | 23 Dec 2026 | Benchmark method | 600/600 tasks identical. With 4 droplets joint planning leads sequential routers by 25-38 pts (k4, 40 % blocked: 74 % vs 36 %). |
| [32](exp32.md) | Tier rule: best router vs median router | Benchmark | 23 Dec 2026 | Benchmark method | Under the best-router rule 12 of 22 'easy' settings still separate routers by >= 20 pts. Proposal: tiers from the median reference router, exclusion from the best router, frozen in the manifest. Not applied yet. |
| [33](exp33.md) | Exp 7's PPO agents on the benchmark (track B soft12) | Benchmark | 23 Dec 2026 | Negative result | 99/99 rows reproduce Exp 7. The best learned router (warm-started health-aware PPO) still loses to health-aware A* by about 2 pts; PPO with the health map is no better than without. |

## Experiments 34-265 (27-30 December 2026)

| # | Date | What it found or did | Script(s) |
|---|---|---|---|
| [34](exp34.md) | 2026-12-27 | The published routers on the v1.0 rules | `exp34_published_routers.py` |
| [35](exp35.md) | 2026-12-27 | Ablation health x speed x shape | `exp35_ablation.py` |
| [36](exp36.md) | 2026-12-27 | Deadline sensitivity | `exp36_deadline_sensitivity.py` |
| [37](exp37.md) | 2026-12-27 | Sensor precision | `exp37_sensor_bits.py` |
| [38](exp38.md) | 2026-12-27 | Time-aware reward for the Elfar 2023 policy (negative) | `exp38_time_reward.py` |
| [39](exp39.md) | 2026-12-27 | A health map for the Liang 2021 policy (negative) | - |
| [40](exp40.md) | 2026-12-27 | Tasks per setting | `exp40_task_budget.py` |
| [41](exp41.md) | 2026-12-27 | Fresh task sets | `exp41_fresh_task_sets.py` |
| [42](exp42.md) | 2026-12-27 | The learned plan critic on track ML with paired CIs | `exp42_critic_ml.py` |
| [43](exp43.md) | 2026-12-27 | Decision time | `exp43_decision_time.py` |
| [44](exp44.md) | 2026-12-27 | How many wall tasks can be routed at all | `exp44_reachable.py` |
| [45](exp45.md) | 2026-12-27 | Chip size | `exp45_chip_size.py` |
| [46](exp46.md) | 2026-12-27 | Unit speed | `exp46_unit_speed.py` |
| [47](exp47.md) | 2026-12-27 | Bioassay run deadline | `exp47_assay_deadline.py` |
| [48](exp48.md) | 2026-12-27 | Where the lead comes from, level by level | `exp48_gain_by_level.py` |
| [49](exp49.md) | 2026-12-27 | Planning on the middle of the sensor bin | `exp49_sensor_aware.py` |
| [50](exp50.md) | 2026-12-27 | Dice against tasks | `exp50_dice.py` |
| [51](exp51.md) | 2026-12-27 | Portable chip fingerprints | `exp51_portable_fingerprints.py` |
| [52](exp52.md) | 2026-12-27 | A reshaping planner in Liang et al.'s simulator | `exp52_liang_reshape_planner.py` |
| [53](exp53.md) | 2026-12-27 | A reshaping planner in Liang et al.'s simulator | `exp53_liang_blocked_reshape.py` |
| [54](exp54.md) | 2026-12-27 | Droplet volume | `exp54_droplet_volume.py` |
| [55](exp55.md) | 2026-12-27 | A noisy health sensor | `exp55_sensor_noise.py` |
| [56](exp56.md) | 2026-12-27 | How far from the best possible on-time rate? | `exp56_deadline_optimum.py` |
| [57](exp57.md) | 2026-12-27 | What the 3-bit sensor costs | `exp57_sensing_gap.py` |
| [58](exp58.md) | 2026-12-27 | The deadline-aware optimum on the dice-based board, lifetime included | `exp58_deadline_dp_board.py` |
| [59](exp59.md) | 2026-12-27 | The gap to the optimum at other deadlines | `exp59_optimum_by_deadline.py` |
| [60](exp60.md) | 2026-12-27 | Where the headroom is on the multi-droplet track | `exp60_multi_headroom.py` |
| [61](exp61.md) | 2026-12-27 | Choosing the joint plan for the deadline | `exp61_joint_on_time.py` |
| [62](exp62.md) | 2026-12-27 | What a wrong speed model costs | `exp62_speed_model_mismatch.py` |
| [63](exp63.md) | 2026-12-27 | Four droplets at once | `exp63_four_droplets.py` |
| [64](exp64.md) | 2026-12-27 | The single-droplet board with 5 dice per task | `exp64_five_dice_board.py` |
| [65](exp65.md) | 2026-12-27 | Pilot, choosing the joint plan by simulated execution (negative) | - |
| [66](exp66.md) | 2026-12-27 | The bioassay track as chip life with 20 chips | `exp66_assay_life.py` |
| [67](exp67.md) | 2026-12-27 | Spreading actuations on wearing chips (negative) | `exp67_usage_spreading.py` |
| [68](exp68.md) | 2026-12-27 | Four droplets at once | `exp68_four_droplets_dice.py` |
| [69](exp69.md) | 2026-12-27 | Planning time of the new routers | `exp69_planning_time_new.py` |
| [70](exp70.md) | 2026-12-27 | The multi-droplet board with 5 dice per task | `exp70_m_five_dice.py` |
| [71](exp71.md) | 2026-12-27 | Pilot, a wider candidate set for the deadline-aware plan choice (negative) | - |
| [72](exp72.md) | 2026-12-27 | Exact on-time plan choice against the learned plan critic on track ML | `exp72_exact_choice_ml.py` |
| [73](exp73.md) | 2026-12-28 | Why the Exp 21 planner fails with more droplets in Liang et al.'s simulator | `exp73_liang_four_droplet_failures.py` |
| [74](exp74.md) | 2026-12-28 | Windowed space-time planning in Liang et al.'s simulator | `exp74_liang_windowed.py` |
| [75](exp75.md) | 2026-12-28 | The windowed space-time planner on the frozen LG board | `exp75_lg_board.py` |
| [76](exp76.md) | 2026-12-28 | Pilot, re-planning after waits (negative) | - |
| [77](exp77.md) | 2026-12-28 | Health against coordination in Liang et al.'s simulator | `exp77_windowed_blind.py` |
| [78](exp78.md) | 2026-12-28 | Planning window of the windowed planner | `exp78_window_size.py` |
| [79](exp79.md) | 2026-12-28 | A cheap catch-up rule instead of the deadline-aware DP (negative) | `exp79_catchup.py` |
| [80](exp80.md) | 2026-12-28 | The deadline-aware DP with a 1-bit sensor | `exp80_dp_midpoint.py` |
| [81](exp81.md) | 2026-12-28 | Several droplets on chips with walls | `exp81_m_hard.py` |
| [82](exp82.md) | 2026-12-28 | Reshaping inside joint planning on walled chips | - |
| [83](exp83.md) | 2026-12-28 | Health inside joint planning | - |
| [84](exp84.md) | 2026-12-28 | Speed inside joint planning, and the full ablation with several droplets | - |
| [85](exp85.md) | 2026-12-28 | The plan choice at other deadlines | `exp85_plan_choice_slack.py` |
| [86](exp86.md) | 2026-12-28 | M-hard with 5 dice per task | `exp86_m_hard_dice.py` |
| [87](exp87.md) | 2026-12-28 | Many M-hard tasks cannot be routed at all | `exp87_m_hard_routable.py` |
| [88](exp88.md) | 2026-12-28 | Several droplets with walls under Elfar's move model and a 3-bit sensor | `exp88_m_hard_elfar.py` |
| [89](exp89.md) | 2026-12-28 | The single-droplet walled board on routable tasks only | `exp89_v_hard_routable.py` |
| [90](exp90.md) | 2026-12-28 | M-hard at other deadlines | `exp90_m_hard_deadline.py` |
| [91](exp91.md) | 2026-12-28 | Why routers fail on routable M-hard tasks | `exp91_seq_failures.py` |
| [92](exp92.md) | 2026-12-28 | Re-planning after waits does not remove the last deadlocks | - |
| [93](exp93.md) | 2026-12-28 | Joint planning delivers all but one of the M-hard tasks known to be solvable | `exp93_serial_routable.py` |
| [94](exp94.md) | 2026-12-28 | Joint planning with a much smaller search limit | `exp94_cbs_budget.py` |
| [95](exp95.md) | 2026-12-28 | The small search limit on the main multi-droplet track | - |
| [96](exp96.md) | 2026-12-28 | The small search limit with four droplets | - |
| [97](exp97.md) | 2026-12-28 | Five droplets | `exp97_five_droplets.py` |
| [98](exp98.md) | 2026-12-28 | The fast deadline-aware joint planner | `exp98_on_time_fast.py` |
| [99](exp99.md) | 2026-12-28 | Five droplets with 3 dice per task | `exp99_five_droplets_dice.py` |
| [100](exp100.md) | 2026-12-28 | Family-wise error control for the leaderboard claims | `exp100_holm.py` |
| [101](exp101.md) | 2026-12-28 | Ours wins setting by setting, not only on average | `exp101_per_setting.py` |
| [102](exp102.md) | 2026-12-28 | The chip-life tracks, chip by chip | `exp102_sequence_tests.py` |
| [103](exp103.md) | 2026-12-28 | The chip-life lead under faster and slower wear | `exp103_wear_rate.py` |
| [104](exp104.md) | 2026-12-28 | The chip-life lead with deeper and shallower wear | - |
| [105](exp105.md) | 2026-12-28 | How often the chip's health must be read | `exp105_stale_health.py` |
| [106](exp106.md) | 2026-12-28 | The headline gains do not depend on how headline settings are chosen | `exp106_tier_choice.py` |
| [107](exp107.md) | 2026-12-28 | Walled multi-droplet chips with a 1-bit sensor | `exp107_m_hard_elfar_b1.py` |
| [108](exp108.md) | 2026-12-28 | The midpoint reading of a 1-bit sensor with several droplets | `exp108_m_hard_b1_midpoint.py` |
| [109](exp109.md) | 2026-12-28 | A 60 x 60 chip with 8 droplets | `exp109_large_chip.py`, `exp109_summary.py` |
| [110](exp110.md) | 2026-12-28 | Fixed | - |
| [111](exp111.md) | 2026-12-28 | Where the wear goes over a chip's life | `exp111_where_wear_goes.py` |
| [112](exp112.md) | 2026-12-28 | The fast multi-droplet routers under Elfar's move model | `exp112_m_hard_elfar_fast.py` |
| [113](exp113.md) | 2026-12-28 | The deadline-aware plan choice on the midpoint reading | `exp113_on_time_midpoint.py` |
| [114](exp114.md) | 2026-12-28 | Exp 113's 1-bit result with 3 dice | `exp114_on_time_mid_dice.py` |
| [115](exp115.md) | 2026-12-28 | A routable-only walled multi-droplet track | `exp115_m_hard_r.py` |
| [116](exp116.md) | 2026-12-28 | The routable-only walled track with more walls | `exp116_m_hard_r2.py` |
| [117](exp117.md) | 2026-12-28 | M-hard-r2's headline with 3 dice | `exp117_m_hard_r2_dice.py` |
| [118](exp118.md) | 2026-12-28 | A fresh task set for the dense-wall routable track | `exp118_m_hard_r2_fresh.py` |
| [119](exp119.md) | 2026-12-28 | A routable-only single-droplet walled track | `exp119_v_hard_r.py` |
| [120](exp120.md) | 2026-12-28 | The routable-only walled track under Elfar's move model | `exp120_v_hard_elfar_r.py` |
| [121](exp121.md) | 2026-12-28 | How many dice a benchmark task needs | `exp121_dice_design.py` |
| [122](exp122.md) | 2026-12-28 | A die option for the benchmark runner | - |
| [123](exp123.md) | 2026-12-28 | The candidate single-droplet walled tracks with 3 dice | `exp123_routable_dice.py` |
| [124](exp124.md) | 2026-12-29 | The frozen Elfar-model boards with 3 dice | `exp124_elfar_boards_dice.py` |
| [125](exp125.md) | 2026-12-29 | Regression check of the analysis scripts | - |
| [126](exp126.md) | 2026-12-29 | Single-droplet planning time as the chip grows | `exp126_plan_time_size.py` |
| [127](exp127.md) | 2026-12-29 | The single-droplet boards on 60 x 60 and 90 x 90 chips | `exp127_large_single.py` |
| [128](exp128.md) | 2026-12-29 | Chip life on a 60 x 60 chip | `exp128_life_s60.py` |
| [129](exp129.md) | 2026-12-29 | The lead grows with route length | `exp129_route_length.py` |
| [130](exp130.md) | 2026-12-29 | Shape most on walled chips | `exp130_ablation_length.py` |
| [131](exp131.md) | 2026-12-29 | The other routers fail by arriving late, not by losing the droplet | `exp131_late_or_lost.py` |
| [132](exp132.md) | 2026-12-29 | On walled chips it is gone at 2 x | `exp132_deadline_size.py` |
| [133](exp133.md) | 2026-12-29 | With walls, joint planning's lead does not depend on the deadline | `exp133_multi_deadline.py` |
| [134](exp134.md) | 2026-12-29 | A chip does 16-48 % more successful jobs over its whole life with ours | `exp134_life_3k.py` |
| [135](exp135.md) | 2026-12-29 | L-elfar chips stop working because the sites wear out and no route can meet the deadline | `exp135_why_chips_die.py` |
| [136](exp136.md) | 2026-12-29 | A spare position per site gives 8-11 % more jobs with any router | `exp136_spare_sites.py` |
| [137](exp137.md) | 2026-12-29 | On 60 x 60 and 90 x 90 chips ours is still within 1 point of the optimum | `exp137_optimum_large.py` |
| [138](exp138.md) | 2026-12-29 | The published bioassays on a 48 x 48 chip | `exp138_assay_large.py` |
| [139](exp139.md) | 2026-12-29 | Every claim added today survives a Holm correction | `exp139_holm_new.py` |
| [140](exp140.md) | 2026-12-29 | Under Elfar's move model the lead also grows on a 60 x 60 chip | `exp140_elfar_large.py` |
| [141](exp141.md) | 2026-12-29 | With the same droplets on a 60 x 60 chip, joint planning's lead shrinks but stays large | `exp141_m_hard_s60.py` |
| [142](exp142.md) | 2026-12-29 | Joint planning's lead follows the number of droplets, not area crowding | `exp142_crowding.py` |
| [143](exp143.md) | 2026-12-29 | One scaling table | `exp143_scaling_table.py` |
| [144](exp144.md) | 2026-12-29 | Under Elfar's move model the deadline limit of Exp 132 disappears | `exp144_deadline_elfar.py` |
| [145](exp145.md) | 2026-12-29 | Under Elfar's model the health-blind routers also lose droplets | `exp145_late_or_lost_elfar.py` |
| [146](exp146.md) | 2026-12-29 | Under-reading costs most, ours stays ahead | `exp146_sensor_bias.py` |
| [147](exp147.md) | 2026-12-29 | A router that corrects a biased sensor itself recovers half the under-reading loss | `exp147_self_calibrating.py` |
| [148](exp148.md) | 2026-12-29 | Carried across a chip's life, the offset estimate removes a biased sensor's whole cost | `exp148_calibrated_life.py` |
| [149](exp149.md) | 2026-12-29 | Per-chip self-calibration holds from -0.4 to +0.25 sensor offset | `exp149_calibration_bias_sizes.py` |
| [150](exp150.md) | 2026-12-29 | Self-calibration with per-electrode sensor errors | `exp150_calibration_per_electrode.py` |
| [151](exp151.md) | 2026-12-29 | Self-calibration on the published bioassays | `exp151_calibration_assays.py` |
| [152](exp152.md) | 2026-12-29 | Self-calibration follows a drifting sensor | `exp152_drifting_sensor.py` |
| [153](exp153.md) | 2026-12-29 | With a 1-bit sensor, self-calibration finds the midpoint correction by itself | `exp153_calibration_1bit.py` |
| [154](exp154.md) | 2026-12-29 | Every self-calibration claim survives a Holm correction | `exp154_holm_calibration.py` |
| [155](exp155.md) | 2026-12-29 | Sensor, self-calibration is level with the midpoint rule | `exp155_calibration_noise.py` |
| [156](exp156.md) | 2026-12-29 | An additive offset also corrects a wrong sensor gain | `exp156_calibration_gain.py` |
| [157](exp157.md) | 2026-12-29 | It also rescues health-aware A* | `exp157_calibration_astar.py` |
| [158](exp158.md) | 2026-12-29 | Self-calibration hardly depends on its settings | `exp158_calibration_settings.py` |
| [159](exp159.md) | 2026-12-29 | Marking them after failures does not help (negative) | `exp159_hidden_defects.py` |
| [160](exp160.md) | 2026-12-29 | A per-electrode defect belief does not help either (negative) | `exp160_defect_posterior.py` |
| [161](exp161.md) | 2026-12-29 | Over a chip's life, a defect belief still does not help (negative) | `exp161_defects_life.py` |
| [162](exp162.md) | 2026-12-29 | Regression check after today's code changes | - |
| [163](exp163.md) | 2026-12-29 | The learned Elfar 2023 router with a faulty sensor | `exp163_learned_faulty_sensor.py` |
| [164](exp164.md) | 2026-12-29 | Self-calibration pays from the first hundred jobs, most in mid-life | `exp164_calibration_by_age.py` |
| [165](exp165.md) | 2026-12-29 | Per-task self-calibration on 60 x 60 chips is still mixed | `exp165_calibration_large_chip.py` |
| [166](exp166.md) | 2026-12-29 | Ours reshapes about once or twice per task | `exp166_reshape_count.py` |
| [167](exp167.md) | 2026-12-29 | Two droplets per job over a chip's life | `exp167_multi_life.py` |
| [168](exp168.md) | 2026-12-29 | With three droplets per job the joint-planning gain over a chip's life triples | - |
| [169](exp169.md) | 2026-12-29 | The claims added after Exp 139 survive a Holm correction | `exp169_holm_late.py` |
| [170](exp170.md) | 2026-12-29 | A low-reading sensor costs joint planning as much as single-droplet routing | - |
| [171](exp171.md) | 2026-12-29 | Self-calibration extends to joint planning of several droplets | - |
| [172](exp172.md) | 2026-12-29 | Self-calibration holds under every wear rate and depth tested | `exp172_calibration_wear.py` |
| [173](exp173.md) | 2026-12-29 | A shorter calibration window recovers faster | `exp173_sudden_fault.py` |
| [174](exp174.md) | 2026-12-29 | A 500-attempt calibration window is safe on every sensor tested | `exp174_window_500.py` |
| [175](exp175.md) | 2026-12-29 | The lead and self-calibration under a wrong move model | `exp175_model_mismatch.py` |
| [176](exp176.md) | 2026-12-29 | The single-droplet lead under a wrong move model | `exp176_model_mismatch_boards.py` |
| [177](exp177.md) | 2026-12-29 | Holm over the claims of Exps 172-176: 23 of 23 hold | `exp177_holm_dec29.py` |
| [178](exp178.md) | 2026-12-29 | Holm extended to Exp 178: 41 of 41 hold | `exp178_model_mismatch_mean.py` |
| [179](exp179.md) | 2026-12-29 | Telling the planner the true model | `exp179_calibration_two.py` |
| [180](exp180.md) | 2026-12-29 | Several droplets with a wrong move model | `exp180_model_mismatch_multi.py` |
| [181](exp181.md) | 2026-12-29 | The lead by deadline on v1.0's own measure | `exp181_deadline_headline.py` |
| [182](exp182.md) | 2026-12-29 | The fabricated chip's shape, 30 x 60 | `exp182_chip_30x60.py` |
| [183](exp183.md) | 2026-12-29 | Chip life on the 30 x 60 chip | `exp183_life_30x60.py` |
| [184](exp184.md) | 2026-12-29 | Several droplets on the 30 x 60 chip | `exp184_multi_30x60.py` |
| [185](exp185.md) | 2026-12-29 | Self-calibration on the 30 x 60 chip | `exp185_calibration_30x60.py` |
| [186](exp186.md) | 2026-12-29 | Ours is at 98-99 % of the exact optimum on the 30 x 60 chip | `exp186_optimum_30x60.py` |
| [187](exp187.md) | 2026-12-29 | The published bioassays on the 30 x 60 chip | `exp187_assay_30x60.py` |
| [188](exp188.md) | 2026-12-29 | Self-calibration on the bioassays at 30 x 60 | `exp188_assay_calibration_30x60.py` |
| [189](exp189.md) | 2026-12-29 | Several droplets on the 30 x 60 chip under Elfar's move model | `exp189_multi_elfar_30x60.py` |
| [190](exp190.md) | 2026-12-29 | Shiro et al.'s diagonal rule | `exp190_diagonal_rule.py` |
| [191](exp191.md) | 2026-12-29 | One-step reshapes are degenerate in our move model | `exp191_reshape_one.py` |
| [192](exp192.md) | 2026-12-29 | V1.0 reshapes already keep the droplet in place | `exp192_reshape_anchor.py` |
| [193](exp193.md) | 2026-12-29 | The published bioassays on 30 x 60 under Shiro et al.'s diagonal rule | `exp193_assay_30x60_ds.py` |
| [194](exp194.md) | 2026-12-29 | Ours is at 97-98 % of the exact optimum under Shiro et al.'s diagonal rule | `exp194_optimum_ds.py` |
| [195](exp195.md) | 2026-12-29 | Regression check of the analysis scripts added since Exp 162 | - |
| [196](exp196.md) | 2026-12-29 | The health x speed x shape ablation on the 30 x 60 chip | `exp196_ablation_30x60.py` |
| [197](exp197.md) | 2026-12-29 | The ablation under Shiro et al.'s diagonal rule | `exp197_ablation_ds.py` |
| [198](exp198.md) | 2026-12-29 | Self-calibration under Shiro et al.'s diagonal rule | `exp198_calibration_ds.py` |
| [199](exp199.md) | 2026-12-29 | A sudden sensor fault on the 30 x 60 chip | `exp199_sudden_fault_30x60.py` |
| [200](exp200.md) | 2026-12-29 | Deadline sensitivity on the 30 x 60 chip and under Shiro et al.'s diagonal rule | `exp200_deadline_30x60.py` |
| [201](exp201.md) | 2026-12-29 | Planning time on the 30 x 60 chip and under Shiro et al.'s diagonal rule | `exp201_plan_time_30x60.py` |
| [202](exp202.md) | 2026-12-29 | Defects the sensor misses, on the 30 x 60 chip | `exp202_hidden_30x60.py` |
| [203](exp203.md) | 2026-12-29 | Fresh task sets on the 30 x 60 chip | `exp203_fresh_30x60.py` |
| [204](exp204.md) | 2026-12-29 | Several droplets on the 30 x 60 chip, fresh task set | `exp204_multi_30x60_fresh.py` |
| [205](exp205.md) | 2026-12-29 | Is ours ever behind on a single setting of the 30 x 60 boards? | `exp205_per_setting_30x60.py` |
| [206](exp206.md) | 2026-12-29 | The per-setting check on the frozen 30 x 30 boards | `exp206_per_setting_30x30.py` |
| [207](exp207.md) | 2026-12-29 | The per-setting check with several droplets | `exp207_per_setting_multi.py` |
| [208](exp208.md) | 2026-12-29 | The per-setting check at other deadlines | `exp208_per_setting_slack.py` |
| [209](exp209.md) | 2026-12-29 | Several droplets under Shiro et al.'s diagonal rule | `exp209_multi_ds.py` |
| [210](exp210.md) | 2026-12-29 | Dead electrodes in 2 x 2 clusters | `exp210_clusters.py` |
| [211](exp211.md) | 2026-12-29 | 2 x 2 fault clusters on the 30 x 60 chip | - |
| [212](exp212.md) | 2026-12-29 | The lead against fault cluster size | `exp212_cluster_size.py` |
| [213](exp213.md) | 2026-12-29 | Why the soft-chip lead narrows with clustered faults | `exp213_ablation_c4.py` |
| [214](exp214.md) | 2026-12-29 | Several droplets with walls in 2 x 2 clusters | `exp214_multi_c2.py` |
| [215](exp215.md) | 2026-12-29 | The tight-deadline lead on the walled Elfar board with five dice | `exp215_tight_deadline_dice.py` |
| [216](exp216.md) | 2026-12-29 | Is the small-chip limit only about route length? | `exp216_size_vs_length.py` |
| [217](exp217.md) | 2026-12-29 | The on-time optimum with clustered faults | `exp217_optimum_clusters.py` |
| [218](exp218.md) | 2026-12-29 | Sensor-missed defects against an oracle that sees them | `exp218_hidden_oracle.py` |
| [219](exp219.md) | 2026-12-29 | Ours told the true move model, on the wrong-model boards | `exp219_known_model_boards.py` |
| [220](exp220.md) | 2026-12-29 | The most realistic board | `exp220_realistic_board.py` |
| [221](exp221.md) | 2026-12-29 | The realistic settings over a chip's life | - |
| [222](exp222.md) | 2026-12-29 | Several droplets with every realism option | `exp222_multi_real.py` |
| [223](exp223.md) | 2026-12-29 | Which realistic option makes the multi-droplet board easier | `exp223_multi_real_parts.py` |
| [224](exp224.md) | 2026-12-29 | Self-calibration on the realistic chip-life track | `exp224_calibration_real.py` |
| [225](exp225.md) | 2026-12-29 | Self-calibration against a router told the true sensor offset | `exp225_known_offset.py` |
| [226](exp226.md) | 2026-12-29 | Two droplets at a time over a chip's life on the realistic track | - |
| [227](exp227.md) | 2026-12-30 | Three droplets at a time over a realistic chip's life | - |
| [228](exp228.md) | 2026-12-30 | Self-calibration on the realistic bioassays | `exp228_assay_calibration_real.py` |
| [229](exp229.md) | 2026-12-30 | A sudden sensor fault on the realistic chip-life track | `exp229_sudden_fault_real.py` |
| [230](exp230.md) | 2026-12-30 | Fresh task sets on the realistic boards | `exp230_fresh_real.py` |
| [231](exp231.md) | 2026-12-30 | Which part of our router carries the realistic boards' lead | `exp231_ablation_real.py` |
| [232](exp232.md) | 2026-12-30 | The realistic-board ablation on fresh task sets | `exp232_ablation_real_fresh.py` |
| [233](exp233.md) | 2026-12-30 | The per-setting check on the fresh realistic task sets | `exp233_per_setting_real_fresh.py` |
| [234](exp234.md) | 2026-12-30 | Ours is at 97-98 % of the optimum on the most realistic boards | `exp234_optimum_real.py` |
| [235](exp235.md) | 2026-12-30 | Why health x speed turns positive under the diagonal rule | `exp235_diagonal_mechanism.py` |
| [236](exp236.md) | 2026-12-30 | The ablation over chip life on the realistic track | `exp236_ablation_life_real.py` |
| [237](exp237.md) | 2026-12-30 | The realistic boards' lead at other deadlines | `exp237_deadline_real.py` |
| [238](exp238.md) | 2026-12-30 | Planning time against chip size | `exp238_decision_time_scale.py` |
| [239](exp239.md) | 2026-12-30 | Health x speed over chip life on four tracks | - |
| [240](exp240.md) | 2026-12-30 | The time savings overlap | `exp240_wear_ablation.py` |
| [241](exp241.md) | 2026-12-30 | The realistic chip-life lead on ten fresh chips | `exp241_fresh_chips_life.py` |
| [242](exp242.md) | 2026-12-30 | Several droplets on a fresh realistic task set | `exp242_multi_real_fresh.py` |
| [243](exp243.md) | 2026-12-30 | The realistic boards with a 1-bit health sensor | `exp243_coarse_sensor_real.py` |
| [244](exp244.md) | 2026-12-30 | The realistic chip-life lead under faster wear | `exp244_fast_wear_real.py` |
| [245](exp245.md) | 2026-12-30 | Ours against the closest prior objective, Elfar et al.'s synthesis with morphing | `exp245_formal_synthesis_objective.py` |
| [246](exp246.md) | 2026-12-30 | The closest prior objective on the bioassays | `exp246_prior_objective_assays.py` |
| [247](exp247.md) | 2026-12-30 | The closest prior objective with its ties broken by time | `exp247_prior_objective_ties.py` |
| [248](exp248.md) | 2026-12-30 | Our router's plan is the exact minimum expected time | `exp248_expected_time_exact.py` |
| [249](exp249.md) | 2026-12-30 | Ours is first on every single-droplet track that has all five planners | `exp249_first_everywhere.py` |
| [250](exp250.md) | 2026-12-30 | Ours is first over chip life on every chip-life track | `exp250_first_life.py` |
| [251](exp251.md) | 2026-12-30 | The bioassay tracks, all of them | `exp251_first_assays.py` |
| [252](exp252.md) | 2026-12-30 | Joint planning is first on every multi-droplet track | `exp252_first_multi.py` |
| [253](exp253.md) | 2026-12-30 | The realistic boards with a 20-electrode droplet | `exp253_volume_real.py` |
| [254](exp254.md) | 2026-12-30 | The closest prior objective with several droplets | `exp254_prior_objective_multi.py` |
| [255](exp255.md) | 2026-12-30 | Choosing the route for the deadline does not close the last points to the optimum | `exp255_pick_on_time.py` |
| [256](exp256.md) | 2026-12-30 | Re-choosing the route after each failure closes part of the gap, but costs more than the optimum itself | `exp256_adaptive.py` |
| [257](exp257.md) | 2026-12-30 | The realistic boards with a noisy health sensor | `exp257_noise_real.py` |
| [258](exp258.md) | 2026-12-30 | The realistic options under the mean-health move model | `exp258_meanhealth_real.py` |
| [259](exp259.md) | 2026-12-30 | Realistic chip life under the mean-health model | `exp259_meanhealth_life_real.py` |
| [260](exp260.md) | 2026-12-30 | Several droplets on the realistic board under the mean-health model | `exp260_multi_meanhealth_real.py` |
| [261](exp261.md) | 2026-12-30 | The closest prior objective on the mean-health realistic tracks | `exp261_prior_objective_meanhealth.py` |
| [262](exp262.md) | 2026-12-30 | The realistic bioassays under the mean-health model | `exp262_assays_meanhealth_real.py` |
| [263](exp263.md) | 2026-12-30 | The closest prior objective's bioassay loss is not its ties | `exp263_prior_ties_assays.py` |
| [264](exp264.md) | 2026-12-30 | Fewest cycles is not least time | `exp264_cycles_vs_time.py` |
| [265](exp265.md) | 2026-12-30 | Ties by time help only while the chip is fault-free | `exp265_ties_wear_off.py` |

Numbers with no page: 5 (5 was never committed; 3b and 7b are on pages 3 and 7).
