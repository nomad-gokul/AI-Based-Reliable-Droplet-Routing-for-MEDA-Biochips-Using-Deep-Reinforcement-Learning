# Daily research log

Newest entry at the top. Each entry: date, backlog item, what was done, numbers, what did not
work, files, next step.

## 2026-12-29 (56): a wrong move model under the mean-health model (Experiment 178)

Boards V-soft-m07/-m15, V-hard-m07/-m15 and chip-life tracks L-simple-m07/-m15 (frozen; `ShapeChip.move_exp`): the
true step success is p ** 0.7 or p ** 1.5 while every router plans with the mean-health p. Headline on time with each
board's own tiers (compare within a column), and chip life:
  ## V-soft
  
  | router | p ** 0.7 | p (frozen) | p ** 1.5 |
  |---|---|---|---|
  | Health- and velocity-aware reshaping (ours) | 45.1 % | 47.1 % | 47.2 % |
  | Health-aware A* | 36.6 % | 37.6 % | 41.6 % |
  | Shiro 2022 | 35.1 % | 32.9 % | 33.9 % |
  | A* | 21.3 % | 21.2 % | 23.2 % |
  | Keszocze 2017 | 21.3 % | 21.2 % | 23.2 % |
  
  Kendall tau against the frozen board: 1.00, 1.00
  Lead of our router over the next best: p ** 0.7: +8.6 [+6.2, +10.9] vs Health-aware A*; p: +9.6 [+7.2, +11.9] vs Health-aware A*; p ** 1.5: +5.7 [+3.6, +7.8] vs Health-aware A*
  
  ## V-hard
  
  | router | p ** 0.7 | p (frozen) | p ** 1.5 |
  |---|---|---|---|
  | Health- and velocity-aware reshaping (ours) | 42.3 % | 52.1 % | 31.7 % |
  | Shiro 2022 | 41.1 % | 48.1 % | 24.9 % |
  | Health-aware A* | 27.7 % | 38.2 % | 22.8 % |
  | Keszocze 2017 | 37.3 % | 37.9 % | 17.1 % |
  | A* | 25.5 % | 31.1 % | 14.8 % |
  
  Kendall tau against the frozen board: 0.80, 1.00
  Lead of our router over the next best: p ** 0.7: +1.1 [+0.5, +1.8] vs Shiro 2022; p: +4.0 [+2.8, +5.2] vs Shiro 2022; p ** 1.5: +6.7 [+5.3, +8.2] vs Shiro 2022
  
  ## Chip life (L-simple, 10 chips x 1,000 jobs, per-job success)
  
  | true step success | ours | health-aware A* | Shiro 2022 | ours minus health-aware A* (95 % CI, chips ahead) |
  |---|---|---|---|---|
  | p ** 0.7 | 75.4 % | 63.6 % | 64.2 % | +11.8 [+10.1, +13.6], 10/10 |
  | p | 48.7 % | 38.9 % | 36.4 % | +9.8 [+8.9, +10.8], 10/10 |
  | p ** 1.5 | 23.7 % | 18.6 % | 16.9 % | +5.1 [+4.4, +5.8], 10/10 |

What this says
- Ours is first on all four boards and on both chip-life tracks. Over chip life the lead over health-aware A*
  holds at +11.8 / +5.1 (10/10 chips each).
- The one narrow case: on walled chips with steps easier than modelled, Shiro 2022, which ignores health, comes within
  +1.1 [+0.5, +1.8] of ours, and Keszocze 2017 passes health-aware A* (Kendall tau 0.80). When moves succeed more often
  than the model says, routing around worn electrodes pays less, so the health-blind routers close in. When moves
  are harder than modelled, the lead over Shiro 2022 grows (+6.7).

Files: `medaroute/shapes.py` (ShapeChip.move_exp), `medabench/tracks.py` (V-soft/V-hard/L-simple-m07/-m15),
`medabench/tasks/`, `experiments/exp178_model_mismatch_mean.py`, `results/stale_health/SUMMARY_model_mismatch_mean.md`,
`results/stale_health/V-*-m*_mm_long.csv`, `results/benchmark/V-soft-m*/`, `V-hard-m*/`, `L-simple-m*/`.

## 2026-12-31 (93): learning the speed rule on the chip (Experiment 300)

New router `hv-reshaping-speedcal` (medabench/routers.py): ours, starting from Shiro et al.'s v1.0 speed rule and
correcting it from the time each attempt takes (move: extra steps = measured - v1.0 time; reshape: multiplier from the
measured time), replanning when the estimate changes. It reads only the actuator's clock, never the chip's rule;
single-droplet tasks start from scratch, chip life keeps the estimate across a chip's jobs. Identical to ours on the
v1.0 boards. Headline on time, each board's own tiers, 1.5 x:
  | board | real rule | ours, right rule | ours, v1.0 rule | ours, learnt | learnt minus right | best published | learnt minus it |
  |---|---|---|---|---|---|---|---|
  | soft | v1.0 | 48.7 % | (same) | 48.7 % | +0.0 | health-aware A* 13.5 % | +35.2 [+31.3, +39.0] |
  | soft | +2 | 46.2 % | 43.0 % | 46.5 % | +0.3 [+0.0, +0.8] | health-aware A* 22.7 % | +23.8 [+20.3, +27.5] |
  | soft | +6 | 39.3 % | 27.2 % | 39.3 % | +0.0 | health-aware A* 28.2 % | +11.2 [+8.0, +14.5] |
  | soft | -1 | 42.4 % | 42.0 % | 42.4 % | +0.0 | Shiro 2022 8.6 % | +33.9 [+31.0, +36.7] |
  | walls | v1.0 | 50.2 % | (same) | 50.2 % | +0.0 | Shiro 2022 30.1 % | +20.0 [+18.2, +22.0] |
  | walls | +2 | 40.8 % | 37.5 % | 40.6 % | -0.3 [-0.5, +0.0] | health-aware A* 20.1 % | +20.5 [+18.7, +22.3] |
  | walls | +6 | 32.6 % | 19.5 % | 32.6 % | +0.0 [-0.2, +0.2] | health-aware A* 24.0 % | +8.6 [+7.0, +10.2] |
  | walls | -1 | 58.5 % | 57.8 % | 58.5 % | +0.0 | Shiro 2022 30.8 % | +27.7 [+25.9, +29.7] |
Chip life: L-elfar-real-o6 learnt 10.7 % against right-rule 10.8 % (-0.1 [-0.2, +0.0]) and health-aware A* 9.4 %
(+1.3 [+0.8, +1.8]); L-elfar-real-s1 59.8 % against 59.5 % (+0.3 [-0.2, +0.7]) and 13.8 % (+46.0 [+43.5, +48.7]).

What this says
- One measured move is enough to fix the rule in this model, because the extra time is the same for every move; the
  cost of starting from the wrong rule is the few moves before the first replan. So the 12-13 points a wrong rule
  costs (Exp 298) are fully recovered, and the method needs a chip that reports move times rather than a known speed
  rule. On a real chip the times would be noisy and a running estimate would be needed; not tested. CIs only; the
  right-rule claims are already in the Holm family.

Files: `medabench/routers.py` (hv-reshaping-speedcal), `experiments/exp300_speed_rule_learnt.py`,
`results/realistic/SUMMARY_speed_rule_learnt.md`, `results/realistic/V-*-elfar-real*_learnt_long.csv`,
`results/benchmark/*/hv-reshaping-speedcal.*`.

## 2026-12-31 (92): corrected results for Exps 290-298 (Experiment 299)

Every router stored on the 15 affected tracks rerun with the fixed executors (89 runs; (91)). The corrected numbers
replace those of (82)-(90) and of Exp 290's 2 x rows; the findings rows, limits.md 7b, realism.md 4 and fig_speed_link
are rewritten from them. v1.0 rows are unchanged.

Exp 290, reshape cost (headline on time, lead over the next best):
  one step +36.2 (soft), +34.4 (walls), unchanged; v1.0 +35.2, +20.0; twice the longer side: soft 38.2 % against
  health-aware A* 15.0 % (+23.2 [+20.6, +26.0]), walls 53.3 % against Shiro 2022 22.6 % (+30.7 [+28.7, +32.7]).
Exp 291, weaker link (each board's own tiers, 1.5 x):
  | board | extra steps | ours | next best | lead |
  |---|---|---|---|---|
  | soft | 2 | 46.2 % | health-aware A* 22.7 % | +23.5 [+20.0, +27.0] |
  | soft | 6 | 39.3 % | health-aware A* 28.2 % | +11.2 [+8.0, +14.5] |
  | walls | 2 | 40.8 % | health-aware A* 20.1 % | +20.8 [+19.0, +22.6] |
  | walls | 6 | 32.6 % | health-aware A* 24.0 % | +8.6 [+7.0, +10.2] |
Exp 292, several droplets with 6 extra steps (2 x deadline; 2, 4, 6 droplets): planning in time 92.5, 87.5, 86.2 %;
  sequential reshaping 81.2, 61.2, 37.5 %; health-aware A* 71.2, 42.5, 26.2 %; Shiro 2022 43.8, 31.2, 13.8 %.
Exp 293, chip life with 6 extra steps (wear grows with actuation time): L-elfar-real-o6 ours 10.8 %, health-aware A*
  9.4, Shiro 2022 7.2, A* 3.3 (+1.4 [+0.9, +1.8], +3.6 [+3.1, +4.1]); L-simple-real-o6 28.1 % against 18.1, 15.4, 5.9
  (+10.0 [+8.7, +11.4], +12.7 [+10.9, +14.3]); ours first on all 10 chips in both.
Exp 294, which part pays with 6 extra steps (ours minus fixed shape / durations ignored / health-aware A*): soft +5.3
  [+2.8, +7.8] / +9.5 [+6.5, +12.7] / +11.2; walls +7.1 [+5.7, +8.5] / +5.2 [+3.6, +6.7] / +8.6; chip life +1.2 / +0.9 / +1.4.
Exp 295, deadlines (each board's own tiers, 1.25 / 1.5 / 2 x): soft, 2 steps +7.5 / +23.5 / +18.0, 6 steps +2.8 / +11.2
  / +8.8; walls, 2 steps +3.2 / +20.8 / +12.8, 6 steps +1.6 / +8.6 / +7.2.
Exp 296, bioassays with 6 extra steps (runs before the first late run, of 30): PCR ours 7.1 against health-aware A* 6.6
  (+0.5 [+0.2, +0.8]), in-vitro 2.0 against 1.9 (+0.1), protein 1.0 against 1.0 (+0.0); over A* +5.0, +1.9, +1.0 and
  over Shiro 2022 +2.2, +1.0, +0.6 runs.
Exp 297, stronger link (1 step less): own tiers soft 42.4 % against Shiro 2022 8.6 % (+33.9 [+30.9, +36.7]), walls
  58.5 % against Shiro 2022 30.8 % (+27.7 [+25.8, +29.7]); on the v1.0 settings at 1.5 / 2 / 3 x: soft +44.0 / +52.3
  / +13.0, walls +27.7 / +9.5 / +1.8. Chip life L-elfar-real-s1: ours 59.5 %, health-aware A* 13.8, Shiro 2022 35.7,
  A* 1.3 (+45.7, +23.8, +58.2; all 10 chips).
Exp 298, planning with the v1.0 rule on a chip with another one (wrong minus right, and wrong-rule ours minus the best
  published router): soft +2 steps -3.2 [-6.0, -0.3] and +20.3 [+16.8, +24.0]; soft +6 steps -12.2 [-15.2, -9.2] and
  -1.0 [-4.2, +2.2]; walls +2 steps -3.4 [-4.8, -2.0] and +17.4; walls +6 steps -13.1 [-14.7, -11.5] and -4.5 [-6.2,
  -2.8]; with the stronger link (2 x) -1.0 and -0.3, still +51.3 and +9.2 ahead.

What changes
- The weak link is no longer "the lead nearly vanishes": on the single-droplet boards it stays +8.6 to +23.5, and
  with several droplets joint planning's lead grows. A stronger link widens the lead everywhere. The one place it does
  nearly vanish is where wear grows with actuation time (realistic chip life, bioassays): slow moves wear every chip
  out and all health-reading routers end close together.
- A wrong speed rule costs ours 12-13 points when the real link is much weaker, enough to fall behind health-aware A*
  on the walled board; so the rule should be measured or learnt on the chip (Exp 300).
- Holm (Exp 177 family with all the above): 535 of 542; 646 of 653 in all. The seven that fail: the three small
  multi-droplet leads of Exps 284 and 287 (+2.0, +3.5, +5.0) and four bioassay claims with the weak link (in-vitro and
  protein over health-aware A* and over the stand-in, +0.0 to +0.1 runs). Single-droplet sweep (Exp 249): first on
  101 of 101 tracks, clear on 100. Tests 146 pass. Frozen tasks unchanged.

## 2026-12-30 (91): correction: the executors ignored the extra steps per move (Experiment 299)

Bug. `move_overhead` and `reshape_mult` (Exps 290-291) were added to `medaroute.shapes.ShapeChip.transitions`, which
the planners and the least times (deadlines) use, but not to `medabench.api.step_duration`, which every executor
(single droplet, chip life, bioassays, several droplets) uses to charge each move. So on the -r2x, -o2, -o6 and -s1
tracks the deadlines and the plans used the changed rule while the chip charged the v1.0 times. The weaker-link
tracks were too easy (deadlines too long) and the stronger-link tracks too hard (deadlines too short). Found in
Exp 298, where a planner that assumed the wrong rule scored exactly like the right one on every board.

Fix: `step_duration` takes overhead and reshape_mult, `chip_step_duration` applies every rule of a chip or ChipView,
and all three executors call it; ChipView exposes move_overhead and reshape_mult. New test
`test_executor_durations_match_the_chip` checks the executor against the chip's own transitions under every rule.
v1.0 tracks are unchanged: hv-reshaping on V-hard-elfar-real reruns bit for bit, and with overhead 0 and reshape_mult 1
the formula is the old one. reshape_one (Exp 290's -r1 rows) was always handled and is unaffected.

Affected, now being rerun with every router stored on them: V-*-elfar-real-r2x (Exp 290's 2 x rows), -o2, -o6
(Exps 291, 294, 295, 298), -s1 (Exp 297), M-hard-r-real-o6 (Exp 292), L-*-real-o6 and L-elfar-real-s1 (Exps 293, 297),
A-*-real-o6 (Exp 296). Until (92) replaces them, the numbers in log entries (82)-(90), limits.md 7b, realism.md 4,
the findings rows of Exps 290 (2 x reshape), 291-297 and fig_speed_link are wrong and must not be used.

## 2026-12-30 (90): a figure for the shape-speed link (no new runs)

`experiments/make_figures.py` now draws fig_speed_link: ours minus the best other planner against the time steps
added to every move (-1, 0, +2, +6; Exps 291, 297) on both realistic boards, at 1.5, 2 and 3 x the least time, all
on the v1.0 board's headline settings (so the +2 points read +20.3 and +9.9 at 1.5 x, against +19.7 and +8.0 on that
board's own tiers in Exp 291). It shows the two findings of (82)-(89) in one picture: the lead peaks at the v1.0
link for the 1.5 x deadline, moves to looser deadlines as the link strengthens, and falls to about zero as it weakens.

## 2026-12-30 (89): a stronger shape-speed link (Experiment 297)

The other side of Exp 291. Frozen V-soft-elfar-real-s1, V-hard-elfar-real-s1 and L-elfar-real-s1: every move and
reshape takes 1 time step less (move_overhead = -1), so a 3 x 4 droplet moves at 3:2 in place of 4:3 and a 2 x 6
droplet at 5:1 in place of 3:1 (closer to the about 1.8 x geometry effect in (88)). Deadlines from the same faster
moves. With this link almost no setting reaches the medium tier at 1.5 x, so the single-droplet rows score the v1.0
board's headline settings, at 1.5, 2 and 3 x; ours, and ours minus the next best, 95 % CI:
  | board | steps added | 1.5 x | 2 x | 3 x |
  |---|---|---|---|---|
  | soft | -1 | 3.0 % (+2.5 [+1.3, +3.8]) | 37.0 % (+26.3 [+22.7, +29.8]) | 89.8 % (+29.2 [+25.5, +32.8]) |
  | soft | 0 | 48.7 % (+35.2 [+31.3, +39.0]) | 85.3 % (+38.5 [+34.7, +42.5]) | 95.3 % (+6.7 [+4.8, +8.7]) |
  | soft | +6 | 96.2 % (+2.3 [+1.2, +3.5]) | 96.7 % (+0.3 [+0.0, +0.8]) | 96.8 % (+0.2 [+0.0, +0.5]) |
  | walls | -1 | 1.6 % (+0.9 [+0.4, +1.5]) | 36.5 % (+19.7 [+18.0, +21.5], Shiro 2022) | 79.8 % (+6.6 [+5.6, +7.6], Shiro 2022) |
  | walls | 0 | 50.2 % (+20.0 [+18.2, +22.0], Shiro 2022) | 78.9 % (+9.2 [+8.0, +10.4], Shiro 2022) | 80.5 % (+1.5 [+1.1, +2.0], Shiro 2022) |
  | walls | +6 | 80.5 % (+0.7 [+0.4, +1.1]) | 80.5 % (+0.5 [+0.2, +0.8]) | 80.5 % (+0.5 [+0.2, +0.8]) |
  (next best is health-aware A* unless named; the +6 rows here use the v1.0 settings, unlike Exp 291's own tiers)
Chip life, L-elfar-real-s1, 1,000 jobs on 10 chips: ours 9.0 %, health-aware A* 1.2 %, Shiro 2022 4.7 %, A* 0.1 %;
ours minus them +7.8 [+7.3, +8.4], +4.4 [+3.9, +5.0], +8.9; ours ahead on all 10 chips.

What this says
- A stronger link does not shrink the lead; it moves it to looser deadlines. At 1.5 x the least time (set by the
  fastest shape) leaves almost no slack for anyone; at 2 x ours leads by +26.3 and +19.7, the walled lead twice its
  v1.0 value at the same deadline. So across link strengths ours is first everywhere, and the size of the lead
  depends on both the link and the deadline. Holm with the 3 life claims: 528 of 542 in the Exp 177 family, 639 of
  653 in all (the same fourteen fail). The single-droplet -s1 rows are descriptive. Single-droplet sweep (Exp 249)
  rerun: first on 100 of 100 tracks, clear on 99 (V-hard-elfar-real-s1 has no medium or hard setting; V-soft-elfar-real-s1
  +15.2 [+12.3, +18.2] over Shiro 2022 on its two hard settings).

Files: `medabench/tracks.py` (V-*-elfar-real-s1, L-elfar-real-s1), `medabench/tasks/*-s1.json`,
`experiments/exp297_speed_link_stronger.py`, `experiments/exp293_life_speed_link.py` (s1 row),
`results/realistic/SUMMARY_speed_link_stronger.md`, `results/realistic/V-*-elfar-real-s1_long.csv`, `results/benchmark/*-s1/`.

## 2026-12-30 (88): what the literature says about the shape-speed link (no experiment)

Searched for a measurement that would fix how strongly speed follows shape (the link Exps 291-296 show the lead
rests on). Found none for MEDA droplet aspect:
- Hamachiyo, Shiro, Nishikawa, Tomiyama, Yamashita, Biosensors 2025 (doi 10.3390/bios15080500): moves take 1 or 2
  time units by shape and direction, values "based on the literature"; they note the values may vary by device.
  Simulations only.
- Nahar, Nikapitiya, You, Moon, Micromachines 2016 (doi 10.3390/mi7040071), conventional EWOD, one 400 nL droplet:
  about 20 mm/s on 2 x 2 mm electrodes, 33.0-36.6 mm/s on 2 x 0.4 mm slender electrodes, depending on the activation
  scheme (about 1.8 x). Geometry can change speed by more than our 4:3, but this is electrode shape, not droplet aspect.
- Dong et al., Microfluidics and Nanofluidics 2015: velocity 2.9-4.4 mm/s by actuation waveform; they say it was only
  "slightly dependent on the size of the droplet" but give no size sweep.
So the link stays an open modelling assumption; realism.md, 4 now lists these, and limits.md 7b gives the results
across link strengths. A chip measurement of speed against droplet aspect would settle it.

## 2026-12-30 (87): the bioassays with a weak shape-speed link (Experiment 296)

Frozen A-pcr-real-o6, A-invitro-real-o6, A-protein-real-o6: A-*-30x60-ds (Exp 193) with 6 extra time steps on every
move and reshape; `ideal_time` and `make_bioassay` now take move_overhead, so each assay's deadline comes from the same
slower moves. 20 chips, 30 runs each; chip life in runs before the first late run. Ours minus the next best
published router and minus the stand-in for Elfar et al.'s objective (abl-health-reshape), 95 % bootstrap over chips:
  | assay | extra steps | ours | next best published | ours minus it | chips ahead | stand-in | ours minus stand-in |
  |---|---|---|---|---|---|---|---|
  | pcr | 0 (Exp 193) | 21.6 | Shiro 2022 10.2 | +11.4 [+10.8, +12.0] | 20/20 | 8.7 | +12.9 [+12.1, +13.8] |
  | pcr | 6 | 30.0 | health-aware A* 28.9 | +1.1 [+0.5, +1.9] | 9/20 | 29.6 | +0.5 [+0.1, +0.8] |
  | invitro | 0 (Exp 193) | 6.0 | Shiro 2022 3.0 | +3.0 [+3.0, +3.0] | 20/20 | 2.0 | +4.0 [+4.0, +4.0] |
  | invitro | 6 | 10.0 | health-aware A* 9.8 | +0.2 [+0.1, +0.5] | 4/20 | 9.8 | +0.1 [+0.0, +0.3] |
  | protein | 0 (Exp 193) | 3.0 | Shiro 2022 2.0 | +1.0 [+1.0, +1.0] | 20/20 | 1.0 | +2.0 [+2.0, +2.0] |
  | protein | 6 | 5.2 | health-aware A* 4.3 | +0.9 [+0.8, +1.1] | 18/20 | 4.5 | +0.7 [+0.5, +0.9] |

What this says
- With the weak link the looser deadlines let every health-reading router last much longer, and ours is only just
  ahead (PCR is at the 30-run ceiling for ours). Unlike chip life on the 30 x 60 board (Exp 293), the bioassay gain
  over health-aware A* does not survive the weak link in any useful size. Holm with the 12 new claims: 525 of 539 in
  the Exp 177 family, 636 of 650 in all; the three that fail are in-vitro over health-aware A* (+0.2) and over the
  stand-in (+0.1), and PCR over the stand-in (+0.5). Lead over A* and Shiro 2022 holds on all three (+3.2 to +21.1).
  limits.md 7b extended.

Files: `medabench/bioassay.py` (ideal_time), `medabench/tracks.py` (make_bioassay, A-*-real-o6),
`medabench/tasks/A-*-real-o6.json`, `experiments/exp296_assays_speed_link.py`,
`results/assay_life/SUMMARY_real_speed_link.md`, `results/benchmark/A-*-real-o6/`.

## 2026-12-30 (86): the weak shape-speed link at three deadlines (Experiment 295)

The stored five-planner runs of Exp 291 rescored at 1.25, 1.5 (v1.0) and 2 x the least time; headline settings stay
those set at 1.5 x. Ours, and ours minus the next best at that deadline, 95 % CI:
  | board | extra steps | 1.25 x | 1.5 x | 2 x |
  |---|---|---|---|---|
  | soft | 0 | 15.3 % (+10.8 [+8.3, +13.5], Shiro 2022) | 48.7 % (+35.2 [+31.3, +39.0]) | 85.3 % (+38.5 [+34.7, +42.5]) |
  | soft | 2 | 23.7 % (+14.8 [+11.8, +17.8]) | 37.7 % (+19.7 [+16.3, +23.0]) | 58.0 % (+18.8 [+15.7, +22.0]) |
  | soft | 6 | 40.6 % (+12.2 [+10.0, +14.4]) | 46.6 % (+9.0 [+7.1, +10.9]) | 50.6 % (+5.1 [+3.7, +6.7]) |
  | walls | 0 | 11.5 % (+5.7 [+4.5, +6.8], Shiro 2022) | 50.2 % (+20.0 [+18.2, +22.0], Shiro 2022) | 78.9 % (+9.2 [+8.0, +10.4], Shiro 2022) |
  | walls | 2 | 49.0 % (+22.8 [+20.1, +25.4]) | 51.4 % (+8.0 [+6.2, +9.9]) | 52.0 % (+1.6 [+0.8, +2.4]) |
  | walls | 6 | 52.0 % (+1.4 [+0.8, +2.2]) | 52.0 % (+0.9 [+0.3, +1.6]) | 52.0 % (+0.9 [+0.3, +1.6]) |
  (next best is health-aware A* unless named)

What this says
- Under a weak link the lead grows as the deadline tightens: the time a shape change saves is small, so it matters
  only when there is little slack. With 6 extra steps the walled board's lead stays near +1 at every deadline, and
  ours there caps at 52.0 % (the rest of the headline tasks are not deliverable in time by any planner). Descriptive
  rescoring; not added to the Holm family.

Files: `experiments/exp295_speed_link_deadlines.py`, `results/realistic/SUMMARY_speed_link_deadlines.md`.

## 2026-12-30 (85): which part of ours pays with a weak shape-speed link (Experiment 294)

Ours against its two halves on the v1.0 and the 6-extra-step boards: abl-health-time (same expected-time cost, fixed
3 x 4 shape), abl-health-reshape (expected attempts 1 / p with reshaping, durations ignored) and health-aware A*
(neither). Single droplet: headline on time over the tiers set by the five planners (as Exp 291); chip life: share
of jobs on time, 10 chips. Ours minus each, 95 % CI:
  | track | ours | fixed shape | durations ignored | health-aware A* |
  |---|---|---|---|---|
  | V-soft-elfar-real | 48.7 % | 30.7 % (+18.0 [+14.7, +21.3]) | 13.3 % (+35.3 [+31.5, +39.2]) | 13.5 % (+35.2 [+31.3, +39.0]) |
  | V-soft-elfar-real-o6 | 46.6 % | 41.3 % (+5.2 [+3.7, +6.8]) | 41.3 % (+5.2 [+3.8, +6.8]) | 37.6 % (+9.0 [+7.1, +10.9]) |
  | V-hard-elfar-real | 50.2 % | 25.3 % (+24.8 [+23.0, +26.7]) | 13.1 % (+37.0 [+35.0, +39.0]) | 11.4 % (+38.8 [+36.8, +40.7]) |
  | V-hard-elfar-real-o6 | 52.0 % | 51.1 % (+0.9 [+0.3, +1.6]) | 52.0 % (+0.0 [+0.0, +0.0]) | 51.1 % (+0.9 [+0.3, +1.6]) |
  | L-elfar-real (chip life) | 37.5 % | 22.2 % (+15.3 [+14.0, +16.5]) | 16.6 % (+20.9 [+19.8, +22.3]) | 14.6 % (+22.9 [+21.5, +24.5]) |
  | L-elfar-real-o6 (chip life) | 72.9 % | 64.4 % (+8.5 [+7.7, +9.3]) | 62.5 % (+10.4 [+9.7, +11.1]) | 58.7 % (+14.2 [+13.5, +14.9]) |

What this says
- With the weak link both halves shrink together, as expected: when every step costs about the same, expected time
  and expected attempts pick nearly the same routes (identical on the walled board), and changing shape buys little
  speed. Over a chip's life both halves still add 8-10 points each, so the combined cost keeps its value where wear
  makes health matter. Not added to the Holm family (descriptive ablation; each CI is clear of zero except the
  walled board's +0.0).
- Code: `_copy_rules` (medabench/routers.py) now passes reshape_mult and move_overhead to the planning proxies; no
  router used in Exps 290-294 plans on a proxy, so no result changes.

Files: `experiments/exp294_speed_link_parts.py`, `results/realistic/SUMMARY_speed_link_parts.md`,
`results/realistic/V-*-elfar-real*_parts_long.csv`, `results/benchmark/{V-*-elfar-real-o6,L-elfar-real-o6}/abl-*`.

## 2026-12-30 (84): chip life with a weak shape-speed link (Experiment 293)

Frozen L-elfar-real-o6 and L-simple-real-o6: L-elfar-real (Exp 221) and L-simple-real (Exp 259) with 6 extra time steps
on every move and reshape (Exp 291; `make_lifetime` now sets move_overhead). Wear grows with actuation time, so the
extra steps also wear the chip faster; each job's deadline is 1.5 x its least time on the same chip. Share of jobs on
time over 1,000 jobs per chip, mean over 10 chips; ours minus each, 95 % bootstrap over chips:
  | track | ours | health-aware A* | Shiro 2022 | A* | ours minus Shiro | ours minus health-aware A* | chips ahead of both |
  |---|---|---|---|---|---|---|---|
  | L-elfar-real (Exp 221) | 37.5 % | 14.6 % | 27.4 % | 2.3 % | +10.2 [+8.9, +11.3] | +22.9 [+21.5, +24.5] | 10/10 |
  | L-elfar-real-o6 | 72.9 % | 58.7 % | 28.0 % | 12.8 % | +44.9 [+43.2, +47.0] | +14.2 [+13.5, +14.9] | 10/10 |
  | L-simple-real (Exp 259) | 46.5 % | 7.3 % | 27.2 % | 2.9 % | +19.3 [+17.6, +21.1] | +39.2 [+37.8, +40.3] | 10/10 |
  | L-simple-real-o6 | 99.8 % | 99.0 % | 98.3 % | 84.3 % | +1.5 [+0.9, +2.3] | +0.8 [+0.5, +1.2] | 10/10 |

What this says
- With Elfar wear the health part keeps paying over a chip's life even where the single-droplet lead on a fresh
  board nearly vanishes (+0.9 on V-hard-elfar-real-o6, Exp 291): +14.2 over health-aware A* on every chip. With
  mean-health wear the looser deadlines leave every health-reading router near 100 %. All 6 new claims hold after Holm
  (516 of 527 in the Exp 177 family; 627 of 638 in all, the same eleven fail as in (83)). limits.md 7b extended.

Files: `medabench/tracks.py` (L-*-real-o6, make_lifetime), `medabench/tasks/L-*-real-o6.json`,
`experiments/exp293_life_speed_link.py`, `results/realistic/SUMMARY_life_speed_link.md`, `results/benchmark/L-*-real-o6/`.

## 2026-12-30 (83): several droplets with a weak shape-speed link (Experiment 292)

Track (frozen) M-hard-r-real-o6: M-hard-r-real with 6 extra time steps on every move and reshape (Exp 291's weak
link), two, four and six droplets, 20 tasks per level. The multi-droplet code needed one fix for this: the reverse
search that gives each droplet's cost-to-go (`medaroute.multi.cost_to_go`) now charges a reshape the same duration as
the chip does (reshape_mult x the longer side + move_overhead); with the defaults it is unchanged, and tests pass.
On time at the 2 x deadline, mean over settings, minus planning in time (joint-prioritised-st-rot):
  | router | 2 droplets | 4 droplets | 6 droplets |
  |---|---|---|---|
  | planning in time (ours) | 100.0 % | 98.8 % | 97.5 % |
  | sequential reshaping (ours) | 98.8 % (-1.3 [-3.8, +0.0]) | 97.5 % (-1.2 [-3.8, +0.0]) | 92.5 % (-5.0 [-10.0, -1.2]) |
  | Shiro 2022 (sequential) | 91.2 % (-8.8 [-15.0, -3.8]) | 91.2 % (-7.5 [-15.0, -1.3]) | 80.0 % (-17.5 [-25.0, -10.0]) |
  | health-aware A* (sequential) | 97.5 % (-2.5 [-6.2, +0.0]) | 93.8 % (-5.0 [-11.2, +0.0]) | 78.8 % (-18.8 [-26.3, -11.2]) |

What this says
- With a weak shape-speed link the deadlines, computed from slower moves, leave room, and almost every router is on
  time; only six droplets separate them. Holm with the 9 new claims: 510 of 521 in the Exp 177 family. Seven of the
  new claims fail, and the larger family also pushes four earlier marginal claims below the line: joint planning over
  sequential reshaping with two (+2.0) and three (+3.5) droplets at 3 T (Exp 284), with two droplets and a 1-bit
  sensor (+5.0, Exp 287), and +0.9 over health-aware A* on the walled board with overhead 6 (Exp 291). So 621 of 632
  claims hold in all; the eleven that do not are all small leads near the ceiling, and the docs list them.
  limits.md 7b extended. Frozen tasks: 2,544 fingerprints over 236 tracks, 0 mismatches; tests pass.

Files: `medaroute/multi.py` (cost_to_go), `medabench/tracks.py` (multi move_overhead, M-hard-r-real-o6),
`medabench/tasks/M-hard-r-real-o6.json`, `experiments/exp292_multi_speed_link.py`, `results/m_hard/SUMMARY_multi_real_o6.md`,
`results/m_hard/M-hard-r-real-o6_long.csv`, `results/benchmark/M-hard-r-real-o6/`.

## 2026-12-30 (82): a weaker shape-speed link, a real limit (Experiment 291)

Shiro et al.'s speed rule (a move takes the width or height in time steps) is not measured on a chip. New
`move_overhead` (medaroute/shapes.py, medabench/tracks.py): every move and reshape takes that many extra steps, so a
3 x 4 droplet's two speeds differ by 6:5 (overhead 2) or 10:9 (overhead 6) instead of 4:3. Frozen tracks
V-*-elfar-real-o2 and -o6; deadlines recomputed. Five planners, each board's tiers:
  | board | extra steps | ours | next best | lead |
  |---|---|---|---|---|
  | soft | 0 (v1.0, Exp 220) | 48.7 % | health-aware A* 13.5 % | +35.2 [+31.3, +39.0] |
  | soft | 2 | 37.7 % | health-aware A* 18.0 % | +19.7 [+16.3, +23.0] |
  | soft | 6 | 46.6 % | health-aware A* 37.6 % | +9.0 [+7.1, +10.9] |
  | walls | 0 (v1.0, Exp 220) | 50.2 % | Shiro 2022 30.1 % | +20.0 [+18.2, +22.0] |
  | walls | 2 | 51.4 % | health-aware A* 43.4 % | +8.0 [+6.2, +9.9] |
  | walls | 6 | 52.0 % | health-aware A* 51.1 % | +0.9 [+0.3, +1.6] |

What this says
- The size of the lead depends strongly on how much speed follows shape: as the link weakens, the gain from changing
  shape shrinks and health-aware A* (which already reads health) catches up. Ours is still first and every claim
  holds (Holm with 16 new claims: 510 of 512, 621 of 623 in all; the smallest is +0.9 over health-aware A* on the
  walled board with overhead 6, Holm p 0.027), but this is the main open question for a real chip. New limits.md 7b;
  realism.md, 4 points to it. Frozen tasks: 2,520 fingerprints over 235 tracks; tests pass; single-droplet sweep
  (Exp 249): first on 99 of 99, clear on 98.

Files: `medaroute/shapes.py`, `medabench/tracks.py` (move_overhead, V-*-elfar-real-o2, -o6), `medabench/tasks/V-*-elfar-real-o{2,6}.json`,
`experiments/exp291_speed_link_real.py`, `results/realistic/SUMMARY_speed_link.md`, `results/realistic/V-*-elfar-real-o*_long.csv`,
`results/benchmark/V-*-elfar-real-o*/`.

## 2026-12-30 (81): the cost of a reshape on the realistic boards (Experiment 290)

v1.0 charges a reshape the new shape's longer side, our own conservative reading of Shiro et al., whose paper gives
three different durations and no chip measurement (realism.md, 4). New `reshape_mult` (medaroute/shapes.py,
medabench/tracks.py) and frozen tracks V-*-elfar-real-r1 (one step, the existing reshape_one option) and
V-*-elfar-real-r2x (twice the longer side). Deadlines are recomputed with each rule. Five planners, each board's tiers:
  | board | reshape takes | ours | next best | lead |
  |---|---|---|---|---|
  | soft | one step | 39.9 % | Shiro 2022 3.7 % | +36.2 [+33.3, +39.1] |
  | soft | longer side (v1.0, Exp 220) | 48.7 % | health-aware A* 13.5 % | +35.2 [+31.3, +39.0] |
  | soft | twice the longer side | 44.1 % | health-aware A* 15.0 % | +29.1 [+26.2, +32.1] |
  | walls | one step | 56.9 % | Shiro 2022 22.4 % | +34.4 [+32.4, +36.5] |
  | walls | longer side (v1.0, Exp 220) | 50.2 % | Shiro 2022 30.1 % | +20.0 [+18.2, +22.0] |
  | walls | twice the longer side | 59.8 % | Shiro 2022 30.4 % | +29.4 [+27.5, +31.4] |

What this says
- The realistic lead does not rest on the reshape duration: +29 to +36 over the next best published router under all
  three rules. With one-step reshapes the fixed-shape routers fall to 0 % on time on the soft board, because the
  deadline, computed with fast reshapes, assumes the shape changes they never make. Holm with 16 new claims: 494 of
  496, 605 of 607 in all (the same two as in (77) fail). Frozen tasks: 2,452 fingerprints over 231 tracks; all
  earlier tracks unchanged; tests pass. Single-droplet sweep (Exp 249): ours first on 95 of 95, clear on 94.
  realism.md, 4 notes the result.

Files: `medaroute/shapes.py`, `medabench/tracks.py` (reshape_mult, V-*-elfar-real-r1, -r2x), `medabench/tasks/V-*-elfar-real-r{1,2x}.json`,
`experiments/exp290_reshape_cost_real.py`, `results/realistic/SUMMARY_reshape_cost.md`, `results/realistic/V-*-elfar-real-r*_long.csv`,
`results/benchmark/V-*-elfar-real-r*/`.

## 2026-12-30 (80): eight droplets cannot be placed (not run; the number 290 went to (81))

A track with eight droplets on the realistic board (M-hard-r-real with droplets (8,)) cannot be frozen: the task
generator (`medaroute.multi.sample_task`) draws starts and goals at random and keeps a draw only if every pair is at
least two cells apart and every route is at least 6 cells long; with eight droplets and walls it found no such draw in
10,000 tries and raised. The track was removed and nothing else changed. Six droplets (Exp 274) stays the largest
count on the realistic board; a placement method that builds spaced positions instead of rejecting draws would be
needed for more (noted for v1.1, not done).

Also: Exps 284-288's scoring re-run from the stored results; every table is byte-identical.

## 2026-12-30 (79): faster planning with identical plans (Experiment 289)

Profiling twelve 4-droplet plans with the k + 1 orders: 46 % of the time was `_violates`, the linear scan of a step's
rectangle and time against every constraint. Change in `medaroute/multi.py`, low_level: for each rectangle, the
constraints spatially close to it are found once per search and kept; a check then only compares time intervals.
Same answer by construction. Re-scoring joint-prioritised-st and joint-hv-nodes-5 on M-hard-r-real-k4 and
joint-hv-reshaping on M-hard-r-real gives byte-identical arrays (the first run took 82.9 s against 215.5 s before);
tests pass. Planning time (one core, ms, median / p90 / max, first 10 tasks per level):
  | droplets | router | now | before (Exp 288) |
  |---|---|---|---|
  | 4 | k + 1 orders | 790 / 2,906 / 13,789 | 1,052 / 7,115 / 43,911 |
  | 4 | every order | 758 / 3,037 / 23,118 | 1,103 / 7,140 / 82,265 |
  | 5 | k + 1 orders | 997 / 5,502 / 38,046 | 1,569 / 11,986 / 123,406 |
  | 5 | every order | 1,112 / 6,135 / 76,080 | 1,550 / 12,542 / 249,937 |

What this says
- With the two changes together (Exps 288, 289) the worst four- and five-droplet plans are 3-7 x faster and typical
  ones about 1.4 x. A typical plan is now about one MEDA cycle; the worst still takes tens of cycles, so limits.md 11
  keeps the caveat with the new numbers.

Files: `medaroute/multi.py` (low_level), `experiments/exp289_indexed_checks_time.py`,
`results/planning_time_new/SUMMARY_joint_real_indexed.md`.

## 2026-12-30 (78): k + 1 droplet orders are enough (Experiment 288)

joint-prioritised-st tries every droplet order for up to five droplets and k + 1 orders (rotations of the longest-first
order and its reverse) above five. Router joint-prioritised-st-rot (`medaroute.multi.cbs` rotations=True) uses the
k + 1 orders at every count. On time at the 2 x deadline, rotations minus every order:
  | droplets | 2 | 3 | 4 | 5 | 6 |
  |---|---|---|---|---|---|
  | every order | 99.0 % | 98.0 % | 95.0 % | 95.0 % | 93.7 % |
  | k + 1 orders | 99.0 % | 98.0 % | 95.0 % | 93.7 % | 93.7 % |
  | difference | +0.0 | +0.0 | +0.0 | -1.3 [-3.8, +0.0] | +0.0 |
Planning time (one core, ms, median / p90 / max, first 10 tasks per level):
  | droplets | k + 1 orders | every order |
  |---|---|---|
  | 4 | 1,052 / 7,115 / 43,911 | 1,103 / 7,140 / 82,265 |
  | 5 | 1,569 / 11,986 / 123,406 | 1,550 / 12,542 / 249,937 |

What this says
- A handful of orders does as well as all of them and halves the worst plans. The typical plan still takes 1-1.6 s with
  four or five droplets, so limits.md 11 stands. Equivalence result, not in the Holm family. Tests pass.

Files: `medaroute/multi.py` (cbs rotations), `medabench/multi.py` (joint-prioritised-st-rot),
`experiments/exp288_order_rotations.py`, `experiments/exp288_order_rotations_time.py`, `results/m_hard/SUMMARY_order_rotations.md`,
`results/planning_time_new/SUMMARY_joint_real_rot.md`, `results/m_hard/*_rot_long.csv`, `results/benchmark/*/joint-prioritised-st-rot.*`.

## 2026-12-30 (77): several droplets with a 1-bit sensor, and the first claims that do not hold (Experiment 287)

Track (frozen) M-hard-r-real-b1: M-hard-r-real with a 1-bit health sensor, two, four and six droplets, 20 tasks per
level. On time at the 2 x deadline, mean over settings, minus planning in time (joint-prioritised-st):
  | router | 2 droplets | 4 droplets | 6 droplets |
  |---|---|---|---|
  | planning in time (ours) | 95.0 % | 93.8 % | 93.7 % |
  | sequential reshaping (ours) | 90.0 % (-5.0 [-11.2, +0.0]) | 60.0 % (-33.8 [-45.0, -23.8]) | 43.8 % (-50.0 [-61.3, -38.8]) |
  | Shiro 2022 (sequential) | 75.0 % (-20.0 [-30.0, -11.2]) | 47.5 % (-46.2 [-57.5, -35.0]) | 28.8 % (-65.0 [-75.0, -55.0]) |
  | health-aware A* (sequential) | 48.8 % (-46.2 [-58.7, -33.8]) | 26.2 % (-67.5 [-78.7, -56.2]) | 10.0 % (-83.7 [-91.2, -75.0]) |

What this says
- With a coarse sensor the many-droplet result is unchanged (93-95 % on time, the lead grows with the droplet count).
- Holm with the 9 new claims: 478 of 480 in the Exp 177 family, so 589 of 591 in all. Two claims no longer hold, both
  joint planning over our own sequential router with two droplets: +5.0 here (one-sided p 0.054, Holm p 0.096), and
  Exp 284's +2.0 at 3 T (p 0.048), which held at the edge before and fails now that the family is larger (Holm p
  0.096). Both are small leads where two droplets on a 30 x 60 chip rarely interfere; neither touches a claim against
  a published router. The docs now say 589 of 591 and name the two. Frozen tasks: 2,384 fingerprints over 227 tracks.

Files: `medabench/tracks.py` (M-hard-r-real-b1), `medabench/tasks/M-hard-r-real-b1.json`, `experiments/exp287_multi_sensor_b1.py`,
`results/m_hard/SUMMARY_multi_real_b1.md`, `results/m_hard/M-hard-r-real-b1_long.csv`, `results/benchmark/M-hard-r-real-b1/`.

## 2026-12-30 (76): four to six droplets on a fresh task set (Experiment 286)

Track (frozen) M-hard-r-real-k456-alt1: M-hard-r-real (Elfar model) with four, five and six droplets, 20 tasks per
level, seed offset 1e9 (no task shared with Exps 273, 274). On time at the 2 x deadline, mean over settings, minus
planning in time (joint-prioritised-st):
  | router | 4 droplets | 5 droplets | 6 droplets |
  |---|---|---|---|
  | planning in time (ours) | 96.2 % | 95.0 % | 88.8 % |
  | sequential reshaping (ours) | 65.0 % (-31.2 [-42.5, -21.2]) | 57.5 % (-37.5 [-47.5, -27.5]) | 46.2 % (-42.5 [-53.8, -31.2]) |
  | Shiro 2022 (sequential) | 58.8 % (-37.5 [-47.5, -27.5]) | 47.5 % (-47.5 [-58.8, -36.3]) | 32.5 % (-56.2 [-67.5, -43.8]) |
  | health-aware A* (sequential) | 26.2 % (-70.0 [-80.0, -60.0]) | 16.2 % (-78.8 [-87.5, -70.0]) | 12.5 % (-76.2 [-85.0, -66.3]) |

What this says
- The many-droplet result replicates on new tasks (frozen set: +24.2, +35.0, +51.2 over sequential reshaping; here
  +31.2, +37.5, +42.5). Holm with 9 new claims: 471 of 471, 582 of 582 in all. Frozen tasks: 2,360 fingerprints over
  226 tracks.

Files: `medabench/tracks.py` (M-hard-r-real-k456-alt1), `medabench/tasks/M-hard-r-real-k456-alt1.json`,
`experiments/exp286_many_droplets_fresh.py`, `results/m_hard/SUMMARY_multi_real_k456_alt1.md`,
`results/m_hard/M-hard-r-real-k456-alt1_long.csv`, `results/benchmark/M-hard-r-real-k456-alt1/`.

## 2026-12-30 (75): four to six droplets under the mean-health model (Experiment 285)

Track (frozen) M-hard-r-real-mh-k456: M-hard-r-real-mh (Exp 260) with four, five and six droplets, 20 tasks per level.
The planner in space and time over droplet orders (joint-prioritised-st) against the sequential routers; on time at the
2 x deadline, mean over the settings of each droplet count, minus planning in time:
  | router | 4 droplets | 5 droplets | 6 droplets |
  |---|---|---|---|
  | planning in time (ours) | 97.5 % | 97.5 % | 96.2 % |
  | sequential reshaping (ours) | 78.8 % (-18.7 [-27.5, -10.0]) | 65.0 % (-32.5 [-42.5, -23.7]) | 57.5 % (-38.7 [-48.8, -28.7]) |
  | Shiro 2022 (sequential) | 62.5 % (-35.0 [-46.2, -25.0]) | 60.0 % (-37.5 [-47.5, -27.5]) | 52.5 % (-43.7 [-53.8, -33.8]) |
  | health-aware A* (sequential) | 32.5 % (-65.0 [-75.0, -55.0]) | 13.8 % (-83.7 [-91.2, -76.2]) | 11.2 % (-85.0 [-92.5, -77.5]) |

What this says
- Under the mean-health model the many-droplet result is the same shape as under Elfar's (Exps 273, 274): planning in
  time stays at 96-98 % while the sequential routers fall, and its lead over sequential reshaping grows with the
  droplet count (+18.7 to +38.7; Elfar model +24.2 to +51.2). Holm with 9 new claims: 462 of 462, 573 of 573 in all.
  Frozen tasks: 2,336 fingerprints over 225 tracks.

Files: `medabench/tracks.py` (M-hard-r-real-mh-k456), `medabench/tasks/M-hard-r-real-mh-k456.json`,
`experiments/exp285_many_droplets_meanhealth.py`, `results/m_hard/SUMMARY_multi_real_mh_k456.md`,
`results/m_hard/M-hard-r-real-mh-k456_long.csv`, `results/benchmark/M-hard-r-real-mh-k456/`.

## 2026-12-30 (74): the multi-droplet lead at other deadlines (Experiment 284)

From the stored realistic-board results with 2 to 6 droplets (joint planning with the 5-node CBS limit, Exps 271, 273,
274), mean on time over the settings of each droplet count; full table with CIs in `results/m_hard/SUMMARY_multi_deadlines.md`:
  | droplets | deadline | joint | joint - sequential reshaping | joint - Shiro 2022 |
  |---|---|---|---|---|
  | 2 | 1.25 / 1.5 / 2 / 3 T | 9.0 / 59.0 / 98.5 / 100.0 % | +0.5 / +11.0 / +5.0 / +2.0 | +6.0 / +31.5 / +21.0 / +5.0 |
  | 3 | 1.25 / 1.5 / 2 / 3 T | 5.5 / 54.0 / 98.0 / 100.0 % | -0.0 / +13.0 / +12.0 / +3.5 | +5.0 / +38.5 / +27.0 / +8.0 |
  | 4 | 1.25 / 1.5 / 2 / 3 T | 4.2 / 49.2 / 95.0 / 100.0 % | +2.5 / +31.7 / +24.2 / +7.5 | +4.2 / +40.8 / +46.7 / +10.0 |
  | 5 | 1.25 / 1.5 / 2 / 3 T | 2.5 / 51.2 / 96.2 / 98.8 % | +1.2 / +35.0 / +35.0 / +13.8 | +1.2 / +45.0 / +55.0 / +20.0 |
  | 6 | 1.25 / 1.5 / 2 / 3 T | 3.8 / 41.2 / 93.7 / 97.5 % | +2.5 / +30.0 / +51.2 / +26.2 | +3.8 / +36.3 / +65.0 / +23.7 |

What this says
- The 2 x deadline is not a lucky choice: the lead is as large or larger at 1.5 T and still clear at 3 T, where most
  routers finish. At 1.25 T almost nothing is on time for anyone (1-9 %), so there is little to compare. Holm with the
  20 claims at 1.5 and 3 T: 453 of 453, 564 of 564 in all; the smallest, +2.0 at 3 T with two droplets, holds at
  Holm p 0.048, so it is marginal.

Files: `experiments/exp284_multi_deadlines.py`, `results/m_hard/SUMMARY_multi_deadlines.md`.

## 2026-12-30 (73): a figure for what the multi-droplet result rests on (Exps 280, 282, 283)

`figures/fig_multi_parts.*`: on time at the 2 x deadline on the realistic board, 2 to 6 droplets, for sequential
reshaping (our cost, space only), planning in time over all orders with the least-time cost, with min expected cycles,
with our cost and one order, and with our cost and all orders. Read from `results/m_hard/*_orders_long.csv` and
`*_cost_long.csv`. Seventeen figures in all; the others rebuild unchanged.

## 2026-12-30 (72): the step cost inside the multi-droplet planner (Experiment 283)

Routers joint-prioritised-st-time and joint-prioritised-st-health: the planner of Exp 280 (in space and time, over
droplet orders, with the dependency graph) with Shiro et al.'s least-time cost and with min expected cycles, reshaping
allowed. A task with no joint plan falls back to sequential reshaping with our cost in every variant. On time at the
2 x deadline, mean over the settings of each droplet count, minus ours (expected time):
  | track | droplets | ours | least time | minus ours | min expected cycles | minus ours |
  |---|---|---|---|---|---|---|
  | M-hard-r-real | 2 | 99.0 % | 79.0 % | -20.0 [-26.0, -14.5] | 59.0 % | -40.0 [-47.0, -33.0] |
  | M-hard-r-real | 3 | 98.0 % | 73.0 % | -25.0 [-31.5, -19.0] | 62.0 % | -36.0 [-43.0, -29.0] |
  | M-hard-r-real-k4 | 4 | 95.0 % | 67.5 % | -27.5 [-35.8, -19.2] | 58.3 % | -36.7 [-45.0, -28.3] |
  | M-hard-r-real-k56 | 5 | 95.0 % | 56.2 % | -38.7 [-48.8, -28.7] | 46.2 % | -48.8 [-58.8, -37.5] |
  | M-hard-r-real-k56 | 6 | 93.7 % | 53.8 % | -40.0 [-52.5, -27.5] | 30.0 % | -63.7 [-73.8, -52.5] |

What this says
- Planning in time does not carry the multi-droplet result alone: with a published router's cost in the same planner
  it loses 20 to 64 points, more with more droplets. Both parts are needed, our health- and speed-aware cost and
  planning in time; this is the multi-droplet counterpart of the single-droplet ablation. With the least-time cost
  the same planner even falls below sequential reshaping with our cost on 2-3 droplets (79.0 and 73.0 % against 93.5
  and 86.0 %, Exp 282). Holm with 10 new claims: 433 of 433, 544 of 544 in all. Tests pass.

Files: `medabench/multi.py` (joint-prioritised-st-time, -health), `experiments/exp283_multi_cost.py`,
`results/m_hard/SUMMARY_multi_cost.md`, `results/m_hard/*_cost_long.csv`, `results/benchmark/*/joint-prioritised-st-{time,health}.*`.

## 2026-12-30 (71): does the order search matter? (Experiment 282)

Router joint-prioritised-st-1order: prioritised planning in space and time with one droplet order only (longest task
first), executed with the dependency graph; if that order fails, the droplets are routed sequentially. On time at the
2 x deadline, mean over the settings of each droplet count, one order minus every order (joint-prioritised-st):
  | track | droplets | every order | one order | difference | sequential reshaping |
  |---|---|---|---|---|---|
  | M-hard-r-real | 2 | 99.0 % | 99.0 % | +0.0 [+0.0, +0.0] | 93.5 % |
  | M-hard-r-real | 3 | 98.0 % | 98.5 % | +0.5 [+0.0, +1.5] | 86.0 % |
  | M-hard-r-real-k4 | 4 | 95.0 % | 93.3 % | -1.7 [-4.2, +0.0] | 70.8 % |
  | M-hard-r-real-k56 | 5 | 95.0 % | 91.2 % | -3.8 [-8.8, +0.0] | 61.3 % |
  | M-hard-r-real-k56 | 6 | 93.7 % | 88.8 % | -5.0 [-11.2, +0.0] | 42.5 % |
  | M-hard | 2 | 82.0 % | 81.8 % | -0.3 [-0.8, +0.0] | 69.7 % |
  | M-hard | 3 | 72.2 % | 70.5 % | -1.8 [-3.3, -0.3] | 46.5 % |
  | M-k4 | 4 | 65.3 % | 63.3 % | -2.0 [-4.0, -0.3] | 34.0 % |

What this says
- Trying orders adds a few points, more with more droplets. One order already keeps most of the lead over the
  sequential router, which also uses one order (longest first) but plans in space only and waits reactively. So
  the multi-droplet method is, in order of weight: planning each droplet in time around the others with our cost,
  executing with the dependency graph, and searching over droplet orders; CBS adds nothing (Exps 280, 281). Tests pass.

Files: `medaroute/multi.py` (cbs max_orders), `medabench/multi.py` (joint-prioritised-st-1order),
`experiments/exp282_order_search.py`, `results/m_hard/SUMMARY_order_search.md`, `results/m_hard/*_orders_long.csv`,
`results/benchmark/*/joint-prioritised-st-1order.*`.

## 2026-12-30 (70): conflict-based search is not needed (Experiments 280, 281)

Router joint-prioritised-st: the joint planner with no CBS nodes, so it goes straight to prioritised planning in space
and time over droplet orders and executes with the action dependency graph. On time at the 2 x deadline, mean over
settings, minus the CBS planner (95 % paired CI):
  | track (droplets) | CBS planner | prioritised in space and time | difference | sequential reshaping |
  |---|---|---|---|---|
  | M-hard-r-real (2), CBS 5 | 98.5 % | 99.0 % | +0.5 [+0.0, +1.5] | 93.5 % |
  | M-hard-r-real (3), CBS 5 | 98.0 % | 98.0 % | +0.0 [+0.0, +0.0] | 86.0 % |
  | M-hard-r-real-k4 (4), CBS 5 | 95.0 % | 95.0 % | +0.0 [+0.0, +0.0] | 70.8 % |
  | M-hard-r-real-k56 (5), CBS 5 | 96.2 % | 95.0 % | -1.2 [-3.8, +0.0] | 61.3 % |
  | M-hard-r-real-k56 (6), CBS 5 | 93.7 % | 93.7 % | +0.0 [+0.0, +0.0] | 42.5 % |
  | multi-droplet, CBS 120 | 53.9 % | 54.0 % | +0.2 [-0.5, +0.8] | 45.2 % |
  | M-hard, CBS 120 | 77.2 % | 77.1 % | -0.1 [-1.2, +1.0] | 58.1 % |
  | M-hard-r, CBS 120 | 93.8 % | 93.4 % | -0.4 [-1.6, +0.9] | 68.6 % |
  | M-k4, CBS 120 | 66.7 % | 65.3 % | -1.3 [-4.0, +1.3] | 34.0 % |
  | M-hard-r-30x60, CBS 120 | 97.0 % | 96.3 % | -0.8 [-2.0, +0.3] | 76.5 % |
  | M-hard-r-real-mh, CBS 120 | 99.5 % | 98.8 % | -0.8 [-1.8, +0.0] | 90.2 % |
  | M-hard-r-real, CBS 120 | 98.3 % | 98.5 % | +0.3 [-0.5, +1.0] | 89.8 % |
Planning time (one core, ms, median / p90 / max, first 10 tasks per level): 2 droplets 257 / 724 / 5,159 against CBS-5
252 / 437 / 3,748; 3 droplets 428 / 1,441 / 3,985 against 437 / 891 / 2,793; 4 droplets 1,053 / 7,088 / 77,561
against 1,072 / 6,159 / 78,901.

What this says
- The multi-droplet result does not need conflict-based search. What carries it is planning each droplet in time
  around the others' timed occupancy, trying droplet orders, and executing with the dependency graph (so the order
  survives failed moves), all with our health- and speed-aware cost. CBS makes the plan a little faster to find when
  it succeeds (lower 90th percentile with 2-3 droplets) and nothing more. Equivalence results, so not in the Holm
  family; limits.md 11 says how the method should be described. Tests pass.

Files: `medabench/multi.py` (joint-prioritised-st), `experiments/exp280_prioritised_st.py`,
`experiments/exp281_prioritised_st_all.py`, `experiments/exp281_prioritised_st_time.py`, `results/m_hard/SUMMARY_prioritised_st{,_all}.md`,
`results/planning_time_new/SUMMARY_joint_real_pst.md`, `results/m_hard/*_pst*_long.csv`, `results/benchmark/*/joint-prioritised-st.*`.

## 2026-12-30 (69): what joint planning is with many droplets (Experiment 279, a check)

`medaroute.multi.cbs` with max_nodes 5 and the fallback switched off (fallback_exp 1, so only CBS can succeed) on the
first 10 tasks of each level of the realistic multi tracks; tasks CBS itself solves:
  | droplets | 2 | 3 | 4 | 5 | 6 |
  |---|---|---|---|---|---|
  | solved by CBS (of 40) | 34 | 19 | 9 | 6 | 1 |
The others are planned by the fallback: prioritised planning in space and time (each droplet avoids the earlier
droplets' timed occupancy), over droplet orders, then executed with the action dependency graph. The sequential
routers instead plan in space only (a penalty near earlier routes) and wait reactively.

What this says
- With four or more droplets the 24-51 point lead of joint planning over sequential reshaping (Exps 273, 274) comes
  mostly from planning in time and coordinating execution, not from conflict-based search itself. The paper should
  describe the multi-droplet method that way. A descriptive check, not a claim for the Holm family.

## 2026-12-30 (68): a cheaper prioritised fallback, a negative result (Experiment 278)

Routers joint-hv-nodes-5-fb20k and -fb5k: the 5-node joint planner with each failed single-droplet search in the
fallback capped at 20,000 or 5,000 expansions (100,000 before; `medaroute.multi.cbs` fallback_exp). Planning time
(first 10 tasks per level, one core, ms, median / p90 / max; uncapped from Exp 276):
  | droplets | uncapped | cap 20,000 | cap 5,000 |
  |---|---|---|---|
  | 2 | 254 / 466 / 4,197 | 266 / 621 / 3,778 | 262 / 416 / 3,677 |
  | 3 | 449 / 928 / 3,284 | 451 / 945 / 3,341 | 500 / 1,069 / 3,601 |
  | 4 | 1,086 / 5,987 / 82,231 | 1,553 / 17,620 / 47,133 | 1,549 / 10,863 / 12,794 |
  | 5 | 1,979 / 12,995 / 271,549 | 1,546 / 84,565 / 300,425 | 1,795 / 48,212 / 55,540 |
  | 6 | 3,276 / 14,216 / 151,910 | 2,839 / 11,899 / 29,924 | 2,716 / 4,945 / 6,390 |
(The cap-5,000 scoring ran alongside the last rows of timing on two of the four cores.) On time at the 2 x deadline,
mean over settings (cap 5,000 scored on all three realistic multi tracks):
  | droplets | uncapped | cap 5,000 | difference | sequential reshaping |
  |---|---|---|---|---|
  | 2 | 98.5 % | 97.0 % | -1.5 [-3.5, +0.0] | 93.5 % |
  | 3 | 98.0 % | 94.5 % | -3.5 [-6.5, -1.0] | 86.0 % |
  | 4 | 95.0 % | 86.7 % | -8.3 [-14.2, -2.5] | 70.8 % |
  | 5 | 96.2 % | 81.2 % | -15.0 [-22.5, -7.5] | 61.3 % |
  | 6 | 93.7 % | 63.8 % | -30.0 [-40.0, -20.0] | 42.5 % |

What this says
- The cap trades quality for time, and the trade gets worse with more droplets; a looser cap is not even faster in
  the tail, because failing searches sooner makes the fallback try more droplet orders. The long fallback searches
  are what keep joint planning at 94-99 % with many droplets. The uncapped planner stays the reference; limits.md 11
  says so. Not in the Holm family (a variant against its own reference). Tests pass.

Files: `medaroute/multi.py` (cbs fallback_exp), `medabench/multi.py` (joint-hv-nodes-5-fb20k, -fb5k),
`experiments/exp278_cheaper_fallback_time.py`, `experiments/exp278_cheaper_fallback_scores.py`,
`results/planning_time_new/SUMMARY_joint_real_fallback.md`, `results/m_hard/SUMMARY_cheaper_fallback.md`,
`results/m_hard/M-hard-r-real*_fb_long.csv`, `results/benchmark/M-hard-r-real*/joint-hv-nodes-5-fb5k.*`.

## 2026-12-30 (67): where the slowest joint plans come from (Experiment 277, a check)

The 5-node CBS (`medaroute.multi.cbs`, max_nodes 5) on the first 10 four-droplet tasks of each level of
M-hard-r-real-k4, one core, with the step cache: CBS itself solves 9 of 40 tasks (median 0.51 s); the other 31 go to the
prioritised fallback (median 1.91 s), which plans the droplets one by one in space and time for each droplet order
until one works, each failed single-droplet search spending up to 100,000 expansions. The eight slowest plans
(4.6 to 81.9 s) are all fallback plans; the slowest was level 4 (8 %), task 8. limits.md 11 now says so. A cheaper
fallback (fewer expansions per failed search, or fewer orders) would change the plans, so it needs its own scoring.

## 2026-12-30 (66): joint planning time with more droplets, and a faster planner (Experiments 275, 276)

Exp 275, the 5-node joint planner with 4-6 droplets (first 10 tasks per level, one core, ms, median / p90 / max):
  | track | droplets | before (Exp 275) | with the step cache (Exp 276) |
  |---|---|---|---|
  | M-hard-r-real-k4 | 4 | 1,505 / 8,870 / 105,701 | 1,086 / 5,987 / 82,231 |
  | M-hard-r-real-k56 | 5 | 1,987 / 16,202 / 355,587 | 1,979 / 12,995 / 271,549 |
  | M-hard-r-real-k56 | 6 | 3,853 / 16,673 / 171,572 | 3,276 / 14,216 / 151,910 |
Profiling twelve 4-droplet plans: 85 % of the time is the space-time search (low_level), mostly recomputing each
state's moves and success chances (transitions, step_prob) and checking constraints. Change in `medaroute/multi.py`:
low_level takes a per-droplet cache, shared by the calls of one CBS search on an unchanged chip, that keeps each
state's candidate steps (target, expected duration, swept rectangle, cost) in the same order. Plans are unchanged:
re-scoring joint-hv-nodes-5 and joint-hv-reshaping on M-hard-r-real gives byte-identical arrays; tests pass.
Exp 276 with the cache on 2-3 droplets (Exps 270, 271 before):
  | track | droplets | limit 120 | limit 5 |
  |---|---|---|---|
  | M-hard-r-real | 2 | 249 / 487 / 117,897 (was 251 / 812 / 278,455) | 254 / 466 / 4,197 (was 249 / 666 / 8,686) |
  | M-hard-r-real | 3 | 459 / 2,772 / 9,268 (was 618 / 8,535 / 27,073) | 449 / 928 / 3,284 (was 468 / 1,662 / 5,476) |
  | M-hard-r-real-mh | 2 | 118 / 776 / 88,987 (was 111 / 1,357 / 172,069) | 110 / 756 / 6,048 (was 110 / 1,364 / 10,215) |
  | M-hard-r-real-mh | 3 | 215 / 1,851 / 9,795 (was 277 / 4,831 / 22,846) | 210 / 787 / 1,572 (was 227 / 1,132 / 2,486) |

What this says
- The cache cuts the slow tail by 1.3-3 x and leaves the median about where it was. Joint planning with four or more
  droplets still takes seconds typically and minutes in the worst case, which is too slow to plan between MEDA
  cycles; limits.md 11 says so. The worst cases come from the prioritised fallback that tries droplet orders when
  CBS fails (checked in (67)).

Files: `medaroute/multi.py` (low_level tcache), `experiments/exp275_joint_plan_time_k456.py`,
`experiments/exp276_joint_plan_time_cached.py`, `results/planning_time_new/SUMMARY_joint_real_n5_k456.md`,
`results/planning_time_new/SUMMARY_joint_real_cached.md`.

## 2026-12-30 (65): five and six droplets on the realistic board, and a figure (Experiment 274)

Track (frozen) M-hard-r-real-k56: M-hard-r-real with five and six droplets, 20 tasks per blockage level. On time at the
2 x deadline, mean over settings, minus joint planning (5-node CBS limit):
  | router | 5 droplets | 6 droplets |
  |---|---|---|
  | joint planning, CBS limit 5 | 96.2 % | 93.7 % |
  | sequential reshaping (ours) | 61.3 % (-35.0 [-45.0, -25.0]) | 42.5 % (-51.2 [-61.3, -40.0]) |
  | Shiro 2022 (sequential) | 41.2 % (-55.0 [-66.2, -43.8]) | 28.8 % (-65.0 [-75.0, -55.0]) |
  | health-aware A* (sequential) | 13.7 % (-82.5 [-90.0, -73.8]) | 6.2 % (-87.5 [-93.8, -80.0]) |
From 2 to 6 droplets (2 and 3 from M-hard-r-real, 50 tasks per level; 4 from M-hard-r-real-k4, 30; 5 and 6 here, 20),
joint planning 98.5, 98.0, 95.0, 96.2, 93.7 %; sequential reshaping 93.5, 86.0, 70.8, 61.3, 42.5 %.

What this says
- Joint planning holds 94-99 % on time from two to six droplets while every sequential router falls steeply; its lead
  over our own sequential router grows from 5.0 to 51.2 points. This is the clearest scaling result for several
  droplets. `figures/fig_droplet_count.*` plots it (sixteen figures). Holm with 6 new claims: 423 of 423, 534 of 534
  in all. Frozen tasks: 2,312 fingerprints over 224 tracks.

Files: `medabench/tracks.py` (M-hard-r-real-k56), `medabench/tasks/M-hard-r-real-k56.json`,
`experiments/exp274_five_six_droplets_real.py`, `experiments/make_figures.py` (fig_droplet_count),
`results/m_hard/SUMMARY_multi_real_k56.md`, `results/m_hard/M-hard-r-real-k56_long.csv`, `results/benchmark/M-hard-r-real-k56/`.

## 2026-12-30 (64): four droplets on the realistic board (Experiment 273)

Track (frozen) M-hard-r-real-k4: M-hard-r-real (Exp 222) with four droplets, 30 tasks per blockage level. Joint
planning with the 5-node CBS limit (bounded planning time, Exp 271) against the sequential routers; on time at the
2 x deadline, mean over settings:
  | router | 4 droplets |
  |---|---|
  | joint planning, CBS limit 5 | 95.0 % |
  | sequential reshaping (ours) | 70.8 % (-24.2 [-33.3, -15.8]) |
  | Shiro 2022 (sequential) | 48.3 % (-46.7 [-55.8, -37.5]) |
  | health-aware A* (sequential) | 21.7 % (-73.3 [-80.8, -65.0]) |

What this says
- With 2-3 droplets the realistic board is near the ceiling and joint planning leads sequential reshaping by +8.5
  (Exp 222); with four the lead is about three times larger. The coordination gain grows with the number of
  droplets, as on 30 x 30 (M-k4, +32.7). limits.md 11 updated. Holm with 3 new claims: 417 of 417, 528 of 528 in
  all. Frozen tasks: 2,296 fingerprints over 223 tracks. Not in the multi-droplet sweep (Exp 252), which needs the
  120-node joint planner on every track.

Files: `medabench/tracks.py` (M-hard-r-real-k4), `medabench/tasks/M-hard-r-real-k4.json`,
`experiments/exp273_four_droplets_real.py`, `results/m_hard/SUMMARY_multi_real_k4.md`, `results/m_hard/M-hard-r-real-k4_long.csv`,
`results/benchmark/M-hard-r-real-k4/`.

## 2026-12-30 (63): the realistic boards with shapes up to 3:1 (Experiment 272)

Tracks (frozen) V-soft-elfar-real-a3 and V-hard-elfar-real-a3: the realistic boards (Exp 220) with 2 x 6 and 6 x 2
allowed as well (aspect up to 3:1 in place of Elfar et al.'s 2:1). Five planners, each board's own tiers:
  | board | shapes | ours | next best | lead |
  |---|---|---|---|---|
  | soft | up to 3:1 | 43.2 % | Shiro 2022 16.2 % | +27.0 [+23.3, +30.7] |
  | soft | up to 2:1 (Exp 220) | 48.7 % | health-aware A* 13.5 % | +35.2 [+31.3, +39.0] |
  | walls | up to 3:1 | 57.9 % | Shiro 2022 37.0 % | +21.0 [+19.1, +22.9] |
  | walls | up to 2:1 (Exp 220) | 50.2 % | Shiro 2022 30.1 % | +20.0 [+18.2, +22.0] |

What this says
- The lead does not depend on the 2:1 limit. On the walled board it is the same; on the soft board it is 8 points
  smaller, and Shiro 2022, which also reshapes, becomes the next best there. (Tiers and deadlines are each board's
  own, so the on-time levels of the two shape sets are not directly comparable.) Holm with 8 new claims: 414 of 414,
  525 of 525 in all. Frozen tasks: 2,288 fingerprints over 222 tracks. Single-droplet sweep (Exp 249): ours first on
  91 of 91 tracks, clear of zero on 90.

Files: `medabench/tracks.py` (V-*-elfar-real-a3), `medabench/tasks/V-*-elfar-real-a3.json`, `experiments/exp272_aspect3_real.py`,
`results/realistic/SUMMARY_aspect3.md`, `results/realistic/V-*-elfar-real-a3_long.csv`, `results/benchmark/V-*-elfar-real-a3/`.

## 2026-12-30 (62): joint planning time on the realistic board (Experiments 270, 271)

One plan per task (the first 10 tasks of every droplet count and blockage level, 40 tasks per row, one core, ms;
median / 90th percentile / maximum):
  | track | droplets | joint, CBS limit 120 | joint, CBS limit 5 | sequential reshaping |
  |---|---|---|---|---|
  | M-hard-r-real | 2 | 251 / 812 / 278,455 | 249 / 666 / 8,686 | 68 / 106 / 142 |
  | M-hard-r-real | 3 | 618 / 8,535 / 27,073 | 468 / 1,662 / 5,476 | 116 / 203 / 269 |
  | M-hard-r-real-mh | 2 | 111 / 1,357 / 172,069 | 110 / 1,364 / 10,215 | 42 / 70 / 89 |
  | M-hard-r-real-mh | 3 | 277 / 4,831 / 22,846 | 227 / 1,132 / 2,486 | 74 / 121 / 149 |
On time at the 2 x deadline, mean over settings (joint-hv-nodes-5 scored on both tracks):
  | router | mean-health model | Elfar model |
  |---|---|---|
  | joint planning, limit 120 | 99.5 % | 98.3 % |
  | joint planning, limit 5 | 98.8 % (-0.8 [-1.8, +0.0]) | 98.2 % (+0.0 [-0.7, +0.8]) |
  | Shiro 2022 (sequential) | 91.0 % | 74.2 % |
  | sequential reshaping (ours) | 90.2 % | 89.8 % |

What this says
- The joint plan's typical time is a fraction of a MEDA cycle (about 1 s), but its tail is long: one 2-droplet task
  took 278 s with the 120-node limit. The 5-node limit (Exps 94-96) caps the worst case at 2.5-10 s for no clear
  loss, and keeps every lead over the sequential routers (Holm with 6 new claims: 406 of 406, 517 of 517 in all).
  A plan of several seconds still delays the start by several cycles; noted in limits.md, 11.

Files: `experiments/exp270_joint_plan_time.py`, `experiments/exp271_joint_plan_time_n5.py`,
`experiments/exp271_joint_n5_scores.py`, `results/planning_time_new/SUMMARY_joint_real{,_n5}.md`,
`results/m_hard/SUMMARY_multi_real_n5.md`, `results/m_hard/M-hard-r-real*_n5_long.csv`, `results/benchmark/M-hard-r-real*/joint-hv-nodes-5.*`.

## 2026-12-30 (61): min expected cycles plus lambda x time over chip life (Experiment 269)

abl-health-lin-{1,3,10} (Exp 266's best region) over 1,000 jobs on each of 10 chips; share on time, ours minus each:
  | track | ours | lambda 1 | lambda 3 | lambda 10 |
  |---|---|---|---|---|
  | L-elfar-real | 37.5 % | 33.4 (+4.1 [+3.3, +4.9]) | 34.9 (+2.6 [+1.8, +3.4]) | 33.3 (+4.2 [+3.2, +5.2]) |
  | L-simple-real | 46.5 % | 33.6 (+13.0 [+11.5, +14.4]) | 41.0 (+5.5 [+4.1, +7.1]) | 36.7 (+9.8 [+7.2, +12.7]) |

What this says
- Over a chip's life too, the best additive blend (lambda 3) stays behind ours, by less than on single jobs (2.6 and
  5.5 points against 6 to 13), and the same lambda is best on both tracks. Holm with 6 new claims: 400 of 400, 511 of
  511 in all.

Files: `experiments/exp269_cycles_plus_time_life.py`, `results/ablation/SUMMARY_cycles_plus_time_life.md`,
`results/benchmark/L-{elfar,simple}-real/abl-health-lin-*`.

## 2026-12-30 (60): the exponent over chip life (Experiment 268)

Does a more cautious exponent (duration / p ^ k, k > 1) save the chip? abl-time-k* over 1,000 jobs on each of 10 chips;
share on time, ours (k = 1) minus each, 95 % CI over chips:
  | track | ours | k = 0.5 | 0.75 | 1.25 | 1.5 | 2 |
  |---|---|---|---|---|---|---|
  | L-elfar-real | 37.5 % | 37.0 (+0.6 [+0.1, +1.0]) | 37.7 (-0.2 [-0.7, +0.3]) | 36.8 (+0.7 [+0.1, +1.3]) | 36.4 (+1.1 [+0.4, +1.8]) | 35.7 (+1.8 [+1.2, +2.3]) |
  | L-simple-real | 46.5 % | 44.4 (+2.1 [+1.0, +3.3]) | 46.0 (+0.5 [-0.5, +1.4]) | 45.2 (+1.3 [+0.4, +2.2]) | 44.0 (+2.5 [+1.6, +3.3]) | 41.4 (+5.1 [+4.1, +6.1]) |

What this says
- Avoiding worn cells harder (k > 1) costs more on-time jobs through detours than it saves in wear, on both move
  models; k = 0.75 is level with ours and nothing is better. With Exp 267 this means the plain expected-time cost is
  at the top for single jobs and over a chip's life. Sensitivity results, not added to the Holm family.

Files: `experiments/exp268_cost_exponent_life.py`, `results/ablation/SUMMARY_cost_exponent_life.md`,
`results/benchmark/L-{elfar,simple}-real/abl-time-k*`.

## 2026-12-30 (59): the exponent in duration / p ^ k (Experiment 267)

Ours is k = 1 (expected time; exact for minimum expected time, Exp 248). Is another exponent better for the on-time
headline? Routers abl-time-k{05,075,125,15,2} on the four realistic boards, headline on time:
  | board | ours (k = 1) | 0.5 | 0.75 | 1.25 | 1.5 | 2 | time only | ours - best other k |
  |---|---|---|---|---|---|---|---|---|
  | V-soft-real | 51.0 % | 48.9 | 50.7 | 51.1 | 48.4 | 42.8 | 21.8 | -0.1 [-1.4, +1.2] (1.25) |
  | V-hard-real | 63.3 % | 61.9 | 62.6 | 62.9 | 61.6 | 59.3 | 51.3 | +0.4 [-0.3, +1.1] (1.25) |
  | V-soft-elfar-real | 48.7 % | 46.2 | 47.7 | 47.8 | 46.2 | 40.2 | 12.7 | +0.8 [-0.8, +2.5] (1.25) |
  | V-hard-elfar-real | 50.2 % | 49.2 | 50.2 | 49.0 | 46.7 | 40.4 | 30.1 | -0.1 [-1.0, +0.8] (0.75) |

What this says
- k = 1 sits on a flat top (0.75 to 1.25 within a point of it); no other exponent is clearly better on any board, and
  the far ends lose (k = 2: 4 to 10 points, k = 0.5: 1 to 3). So the headline does not rest on a tuned exponent; the
  natural one, expected time, is as good as any. These are sensitivity results, not "ours beats X" claims, so they
  are not added to the Holm family.

Files: `medaroute/shapes.py` (health_time_k05, _k075, _k125), `medabench/routers.py` (abl-time-k*),
`experiments/exp267_cost_exponent.py`, `results/ablation/SUMMARY_cost_exponent.md`, `results/ablation/V-*_exp_long.csv`,
`results/benchmark/V-*/abl-time-k*`.

## 2026-12-30 (58): a figure for the cost form (Experiment 266)

`figures/fig_cost_form.*`: headline on time of min expected cycles plus lambda x time (lambda 0.1 to 30) on the four
realistic boards, with ours (time / p) as a line and time only (Shiro 2022) at the right; one panel per move model,
solid for the soft board, dashed for the walled one. Read from `results/ablation/SUMMARY_cycles_plus_time.md`.
Fifteen figures in all; the others rebuild unchanged.

## 2026-12-30 (57): min expected cycles plus lambda x time (Experiment 266)

Can the closest prior objective be rescued by adding time to its cost? Step cost 1 / p + lambda x duration, reshaping
allowed (routers abl-health-lin-{01,03,1,3,10,30}), on the four realistic boards. Headline on time (tiers from the
five planners):
  | board | ours | 0.1 | 0.3 | 1 | 3 | 10 | 30 | time only (Shiro 2022) | ours - best lambda |
  |---|---|---|---|---|---|---|---|---|---|
  | V-soft-real | 51.0 % | 24.0 | 33.6 | 38.4 | 41.9 | 35.6 | 35.2 | 21.8 | +9.1 [+6.8, +11.4] (3) |
  | V-hard-real | 63.3 % | 34.9 | 45.4 | 48.8 | 57.0 | 55.5 | 55.5 | 51.3 | +6.3 [+5.0, +7.6] (3) |
  | V-soft-elfar-real | 48.7 % | 24.5 | 31.3 | 34.3 | 35.8 | 29.3 | 27.8 | 12.7 | +12.8 [+9.5, +16.2] (3) |
  | V-hard-elfar-real | 50.2 % | 19.6 | 26.5 | 33.1 | 40.6 | 39.1 | 38.4 | 30.1 | +9.6 [+8.0, +11.2] (3) |

What this says
- Adding time to the cycle count helps a lot (lambda 3 is 11 to 22 points above lambda 0.1), peaks at lambda 3 on every
  board and falls off towards time only. Even with lambda tuned on these boards, which favours the baseline, the
  additive blend stays 6 to 13 points behind ours. The product duration / p (expected time) is not one point on this
  line: it weighs a step's time more where failure is likely, which no fixed lambda does. Holm with all 24
  comparisons (every lambda, every board): 394 of 394, 505 of 505 in all. Tests pass (new routers registered).

Files: `medaroute/shapes.py` (health_lin_* costs), `medabench/routers.py` (abl-health-lin-*),
`experiments/exp266_cycles_plus_time.py`, `results/ablation/SUMMARY_cycles_plus_time.md`,
`results/ablation/V-*_lin_long.csv`, `results/benchmark/V-*/abl-health-lin-*`.

## 2026-12-30 (56): ties by time help only while the chip is fault-free (Experiment 265)

The question left open by (55). One run planned on a fresh A-*-real-mh chip (chip 0):
  | track | plan | run time | transport over least time | limit |
  |---|---|---|---|---|
  | PCR | least time | 1,181 | 1.000 | 1,772 |
  | PCR | min expected cycles | 1,863 | 1.644 | 1,772 |
  | PCR | ties by time | 1,387 | 1.161 | 1,772 |
  | in-vitro | least time | 5,382 | 1.000 | 8,073 |
  | in-vitro | min expected cycles | 8,644 | 1.610 | 8,073 |
  | in-vitro | ties by time | 6,388 | 1.164 | 8,073 |
Mean run time over 20 chips as they wear (stored results):
  | track | router | run 1 | run 2 | run 4 | run 8 | limit |
  |---|---|---|---|---|---|---|
  | PCR, mean health | ours | 1,186 | 1,200 | 1,258 | 1,376 | 1,772 |
  | PCR, mean health | min expected cycles | 1,836 | 1,823 | 1,882 | 2,119 | 1,772 |
  | PCR, mean health | ties by time | 1,402 | 1,549 | 1,792 | 2,089 | 1,772 |
  | in-vitro, mean health | ours | 5,560 | 6,208 | 7,242 | 8,372 | 8,073 |
  | in-vitro, mean health | ties by time | 7,427 | 9,197 | 10,888 | 12,218 | 8,073 |
  (full table, both move models: `results/assay_life/SUMMARY_ties_wear_off.md`)

What this says
- The single-transport figure in (55) and the bioassays agree: on a fresh chip ties by time plan at 1.16 x the least
  time, under the limit. As soon as health differs between cells, equal 1 / p sums stop occurring, the 1e-4 time term
  no longer decides, and the plan falls back to fewest cycles: by run 4 its run time is within 5 % of the plain
  stand-in's. A small time term cannot repair a cycle-count objective on a wearing chip; time has to be part of the
  cost itself, as in ours (duration over p).

Files: `experiments/exp265_ties_wear_off.py`, `results/assay_life/SUMMARY_ties_wear_off.md`.

## 2026-12-30 (55): fewest cycles is not least time (Experiment 264)

The 300 start and goal pairs of V-soft-elfar-real (level 0) on a fault-free 30 x 60 chip with h + w diagonals; planned
duration over the least-time plan's:
  | move model | plan | mean ratio | median | 90th pct | slower on | over 1.5 x | steps | reshapes |
  |---|---|---|---|---|---|---|---|---|
  | either | least time | 1.000 | 1.000 | 1.000 | 0 % | 0 % | 28.8 | 1.9 |
  | either | min expected cycles | 1.559 | 1.526 | 2.002 | 100 % | 52 % | 21.6 | 0.0 |
  | either | min expected cycles, ties by time | 1.184 | 1.205 | 1.275 | 95 % | 0 % | 21.6 | 0.0 |

What this says
- On a fault-free chip both move models give the same plans (every step succeeds). The cycle-count objective takes
  the fewest steps with the fixed base shape and never reshapes, so it misses the faster shape; half its plans
  would be late at the 1.5 T deadline before any fault. Breaking ties by time brings it to 1.18 x, but it still never
  reshapes, because a reshape is an extra cycle. This is the mechanism behind Exps 245-247, 261 and 263.
- In the bioassays (Exp 263) breaking ties helped far less (PCR 2,274 against 2,320 time units, ours 1,534) than
  these single transports suggest; (56) explains why.

Files: `experiments/exp264_cycles_vs_time.py`, `results/ablation/SUMMARY_cycles_vs_time.md`.

## 2026-12-30 (54): the closest prior objective's bioassay loss is not its ties (Experiment 263)

abl-health-reshape-tb (Exp 247: min expected cycles, equal costs broken by least time) on the six realistic bioassay
tracks. Runs before the first late run, 20 chips (mean finishing time of a run in brackets):
  | assay | model | ours | stand-in | ties by time | ours - stand-in | ours - ties-by-time | chips ahead | limit |
  |---|---|---|---|---|---|---|---|---|
  | PCR | mean health | 25.1 (1534) | 0.0 (2320) | 3.3 (2274) | +25.1 [+23.6, +26.6] | +21.8 [+20.2, +23.4] | 20/20 | 1772 |
  | PCR | Elfar | 21.6 (1595) | 8.7 (2065) | 8.6 (2059) | +12.9 [+12.1, +13.8] | +13.0 [+12.2, +13.8] | 20/20 | 1772 |
  | in-vitro | mean health | 6.0 (7524) | 0.0 (11145) | 1.0 (10998) | +6.0 [+5.5, +6.6] | +5.0 [+4.5, +5.6] | 20/20 | 8073 |
  | in-vitro | Elfar | 6.0 (7789) | 2.0 (10741) | 2.0 (10686) | +4.0 [+4.0, +4.0] | +4.0 [+4.0, +4.0] | 20/20 | 8073 |
  | protein | mean health | 3.5 (11686) | 0.0 (17192) | 0.0 (16965) | +3.5 [+3.2, +3.9] | +3.5 [+3.2, +3.9] | 20/20 | 11513 |
  | protein | Elfar | 3.0 (11508) | 1.0 (13684) | 1.0 (13798) | +2.0 [+2.0, +2.0] | +2.0 [+2.0, +2.0] | 20/20 | 11513 |

What this says
- Breaking ties by time changes almost nothing (at most +3.3 runs, PCR under the mean-health model). The cause is the
  objective, not its ties: on a fresh chip one transport (PCR chip 0, (0, 5) to (15, 40)) is planned by min expected
  cycles in 35 steps and 185 time units with the fixed 3 x 4 shape, and by least time in 50 steps and 152 units with
  both shapes. Fewer cycles is not less time when the speed depends on the shape. Holm with 6 new claims: 370 of 370,
  481 of 481 in all.

Files: `experiments/exp263_prior_ties_assays.py`, `results/assay_life/SUMMARY_prior_ties.md`,
`results/benchmark/A-*-{real-mh,30x60-ds}/abl-health-reshape-tb.*`.

## 2026-12-30 (53): the realistic bioassays under the mean-health model (Experiment 262)

The bioassay simulator knew only Elfar et al.'s wear: a first attempt with model="simple" gave results identical to the
Elfar tracks, so it was thrown away. New `SimpleAssayChip` in `medabench/bioassay.py`: track L-simple's wear (half the
electrodes lose U(0.6, 1.0) every 50 actuations) on an H x W chip with mean-health moves; `make_bioassay` uses it when
a track's model is "simple", with its own ideal time and fingerprint. Tracks (frozen) A-{pcr,invitro,protein}-real-mh:
A-*-30x60-ds (30 x 60, h + w diagonals) under that model. All earlier frozen tasks unchanged (2,254 fingerprints over
220 tracks, 0 mismatches); the test suite passes (145 passed, 4 skipped).

Runs before the first late run (of 30), 20 chips; next best published router is Shiro 2022 everywhere:
  | assay | move model | ours | Shiro 2022 | ours - Shiro (95 % CI) | chips ahead | stand-in | ours - stand-in |
  |---|---|---|---|---|---|---|---|
  | PCR | mean health | 25.1 | 10.7 | +14.4 [+13.2, +15.8] | 20/20 | 0.0 | +25.1 [+23.6, +26.6] |
  | PCR | Elfar (Exps 193, 246) | 21.6 | 10.2 | +11.4 [+10.8, +11.9] | 20/20 | 8.7 | +12.9 [+12.1, +13.8] |
  | in-vitro | mean health | 6.0 | 2.4 | +3.6 [+3.2, +4.1] | 20/20 | 0.0 | +6.0 [+5.5, +6.6] |
  | in-vitro | Elfar | 6.0 | 3.0 | +3.0 [+3.0, +3.0] | 20/20 | 2.0 | +4.0 [+4.0, +4.0] |
  | protein | mean health | 3.5 | 1.2 | +2.4 [+2.0, +2.6] | 20/20 | 0.0 | +3.5 [+3.2, +3.9] |
  | protein | Elfar | 3.0 | 2.0 | +1.0 [+1.0, +1.0] | 20/20 | 1.0 | +2.0 [+2.0, +2.0] |

What this says
- The realistic bioassay result holds under the mean-health model too, a little larger. The stand-in for Elfar et
  al.'s objective finishes the assays but late from the first run: mean finishing time 2,320 / 11,145 / 17,192 against
  ours 1,534 / 7,524 / 11,686 (about 1.5 x), over limits of 1,772 / 8,073 / 11,513. On a fresh chip every step has the
  same success chance, so a cycle-count objective has nothing to prefer fast shapes with. Holm with 15 new claims:
  364 of 364, 475 of 475 in all. The bioassay sweep (Exp 251): 35 tracks, ours first or level on 33, clear on 25.

Files: `medabench/bioassay.py` (SimpleAssayChip, ideal_time model argument), `medabench/tracks.py` (A-*-real-mh,
make_bioassay), `medabench/tasks/A-*-real-mh.json`, `experiments/exp262_assays_meanhealth_real.py`,
`results/assay_life/SUMMARY_real_meanhealth.md`, `results/benchmark/A-*-real-mh/`, `results/benchmark_scoring/SUMMARY_first_assays.md`.

Also: Experiments 253 to 261 re-run from their stored results; every table is byte-identical.

## 2026-12-30 (52): the closest prior objective on the mean-health realistic tracks (Experiment 261)

The stand-in for Elfar et al.'s min-expected-cycles objective with morphing (abl-health-reshape, Exp 245) and its
ties-by-time variant (Exp 247) on V-soft-real, V-hard-real (headline on time, tiers from the five planners) and
L-simple-real (chip life, 10 chips):
  | track | stand-in | ties by time | ours | ours - stand-in | ours - ties by time |
  |---|---|---|---|---|---|
  | V-soft-real | 10.7 % | 15.3 % | 51.0 % | +40.3 [+37.2, +43.3] | +35.7 [+32.7, +38.8] |
  | V-hard-real | 13.0 % | 13.5 % | 63.3 % | +50.3 [+48.5, +52.3] | +49.9 [+48.0, +51.9] |
  | L-simple-real (chip life) | 7.5 % | 8.4 % | 46.5 % | +39.0 [+37.6, +40.2] | +38.1 [+36.6, +39.3] |

What this says
- On the realistic options the closest prior objective falls further behind under the mean-health model than under
  Elfar's own model (+35 and +37 there, Exp 245). It delivers as often as ours (81.0 % against 81.3 % on the soft
  board, 80.5 % on both on the walled board, all tiers, long budget) but late: on time over all tiers it has 12.6 % and
  13.0 % against our 39.5 % and 63.3 %. Ignoring time, not losing droplets, is what costs it. Holm with the 6 new claims: 349 of 349,
  460 of 460 in all. The closest-prior table in the leaderboard has the three new rows.

Files: `experiments/exp261_prior_objective_meanhealth.py`, `results/ablation/SUMMARY_formal_synthesis_meanhealth.md`,
`results/ablation/V-{soft,hard}-real_prior_long.csv`, `results/benchmark/{V-soft-real,V-hard-real,L-simple-real}/abl-health-reshape*.`

## 2026-12-30 (51): several droplets on the realistic board under the mean-health model (Experiment 260)

Track (frozen) M-hard-r-real-mh: M-hard-r-30x60 (routable tasks, walls, 2 and 3 droplets, mean-health model) with
Shiro et al.'s diagonal rule and walls in 2 x 2 clusters, the counterpart of M-hard-r-real (Exp 222). On time at the
2 x deadline, mean over settings; brackets are minus joint planning, 95 % paired CI:
  | router | mean-health model | Elfar model (Exp 222) |
  |---|---|---|
  | joint planning (ours) | 99.5 % | 98.3 % |
  | Shiro 2022 (sequential) | 91.0 % (-8.5 [-11.2, -6.0]) | 74.2 % (-24.0 [-28.2, -20.0]) |
  | sequential reshaping (ours) | 90.2 % (-9.2 [-12.0, -6.5]) | 89.8 % (-8.5 [-11.5, -5.8]) |
  | health-aware A* (sequential) | 49.0 % (-50.5 [-55.2, -45.5]) | 45.0 % (-53.2 [-58.2, -48.5]) |

What this says
- Joint planning stays first under the mean-health model. Its lead over Shiro 2022 is a third of what it is under
  Elfar's model, while its lead over sequential reshaping is about the same (+9.2 against +8.5): the joint gain does
  not depend on the move model, but Shiro 2022 suffers more from Elfar's frontier. Holm with 3 new claims: 343 of
  343, 454 of 454 in all. Frozen tasks: 2,248 fingerprints over 217 tracks. The multi-droplet sweep (Exp 252) now has
  19 tracks, joint planning first and clear of zero on all 19 (+8.1 to +32.7).

Files: `medabench/tracks.py` (M-hard-r-real-mh), `medabench/tasks/M-hard-r-real-mh.json`,
`experiments/exp260_multi_meanhealth_real.py`, `results/m_hard/SUMMARY_multi_real_meanhealth.md`,
`results/m_hard/M-hard-r-real-mh_real_long.csv`, `results/benchmark/M-hard-r-real-mh/`, `results/benchmark_scoring/SUMMARY_first_multi.md`.

## 2026-12-30 (50): realistic chip life under the mean-health model (Experiment 259)

Track (frozen) L-simple-real: L-simple-30x60 (Exp 183) with Shiro et al.'s diagonal rule, the mean-health counterpart
of L-elfar-real. 10 chips x 1,000 jobs:
  | track | ours | health-aware A* | Shiro 2022 | A* | ours - Shiro 2022 | ours - health-aware A* | chips ahead of both |
  |---|---|---|---|---|---|---|---|
  | L-simple-real | 46.5 % | 7.3 % | 27.2 % | 2.9 % | +19.3 [+17.6, +21.1] | +39.2 [+37.8, +40.3] | 10/10 |
  | L-elfar-real (Exp 221) | 37.5 % | 14.6 % | 27.4 % | 2.3 % | +10.2 [+8.9, +11.3] | +22.9 [+21.5, +24.5] | 10/10 |

What this says
- Under the mean-health model the realistic chip-life lead is about twice as large. Health-aware A* does badly
  there (7.3 %); a likely reason, not checked: with a fixed shape and h + w diagonals its health-avoiding detours
  are slow. Holm with 3 new
  claims: 340 of 340, 451 of 451 in all. Frozen tasks: 2,232 fingerprints over 216 tracks. The chip-life sweep
  (Exp 250) now has 30 tracks, ours first and clear of zero on all 30.

Files: `medabench/tracks.py` (L-simple-real), `medabench/tasks/L-simple-real.json`, `experiments/exp259_meanhealth_life_real.py`,
`results/realistic/SUMMARY_life_meanhealth.md`, `results/benchmark/L-simple-real/`, `results/benchmark_scoring/SUMMARY_first_life.md`.

## 2026-12-30 (49): the single-droplet sweep again, with the tracks added since

Exp 249 re-run after Exps 253, 257 and 258 added six single-droplet tracks: ours is first on 89 of 89, clear of zero on
88 (the exception is still the unit-speed check, V-soft-unit). Counts updated in findings, core_evidence and the
leaderboard.

## 2026-12-30 (48): the realistic options under the mean-health move model (Experiment 258)

Tracks (frozen) V-soft-real and V-hard-real: the mean-health 30 x 60 boards (Exp 182) with Shiro et al.'s diagonal rule
and 2 x 2 clusters, the same options as V-*-elfar-real. Five planners, each board's own tiers:
  | board | move model | ours | next best | lead |
  |---|---|---|---|---|
  | soft | mean health | 51.0 % | Shiro 2022 21.8 % | +29.2 [+26.1, +32.3] |
  | soft | Elfar frontier (Exp 220) | 48.7 % | health-aware A* 13.5 % | +35.2 [+31.3, +39.0] |
  | walls | mean health | 63.3 % | Shiro 2022 51.3 % | +12.0 [+10.6, +13.6] |
  | walls | Elfar frontier (Exp 220) | 50.2 % | Shiro 2022 30.1 % | +20.0 [+18.2, +22.0] |

What this says
- The realistic options give a large lead under either move model, so the realistic result is not an artefact of
  Elfar's frontier model; the frontier model makes it larger (+6 and +8 points), as on the other boards. Holm with
  the 8 new claims: 337 of 337, 448 of 448 in all. Frozen tasks: 2,230 fingerprints over 215 tracks, 0 mismatches.

Files: `medabench/tracks.py` (V-soft-real, V-hard-real), `medabench/tasks/V-*-real.json`,
`experiments/exp258_meanhealth_real.py`, `results/realistic/SUMMARY_meanhealth.md`, `results/realistic/V-{soft,hard}-real_long.csv`,
`results/benchmark/V-{soft,hard}-real/`.

## 2026-12-30 (47): a figure for the realistic boards' robustness

`figures/fig_realistic_robustness.*`: the lead of ours over the next best router (95 % CI) on the soft and walled
realistic boards as built (1.5 T), on fresh task sets, at 1.25, 2 and 3 T, with a 1-bit sensor, with sensor noise 0.2
and with a 20-electrode droplet, read from the committed summaries (Exps 220, 230, 237, 243, 253, 257). Fourteen
figures in all; the others rebuild unchanged.

## 2026-12-30 (46): the realistic boards with a noisy health sensor (Experiment 257)

Tracks (frozen) V-soft-elfar-real-n20 and V-hard-elfar-real-n20: the realistic boards with Gaussian noise of sigma 0.2
on each sensor reading (Exp 55's strongest setting). Five planners, each board's own tiers:
  | board | sensor noise | ours | next best | lead |
  |---|---|---|---|---|
  | V-soft-elfar-real | none | 48.7 % | health-aware A* 13.5 % | +35.2 [+31.3, +39.0] |
  | V-soft-elfar-real | sigma 0.2 | 47.0 % | health-aware A* 17.8 % | +29.2 [+25.5, +32.8] |
  | V-hard-elfar-real | none | 50.2 % | Shiro 2022 30.1 % | +20.0 [+18.2, +22.0] |
  | V-hard-elfar-real | sigma 0.2 | 47.2 % | Shiro 2022 30.1 % | +17.0 [+15.2, +18.9] |

What this says
- Noise costs ours 1.7 and 3.0 points and the lead stays large. On the soft chip health-aware A* gains 4.3 points with
  noise; why is not checked (a likely reason, not tested: with binary health, noise lifts some dead readings above 0,
  so its plans stop treating every slightly worn frontier as equally bad). Shiro 2022 ignores health, so its score is
  unchanged. Holm with the 8 new claims: 329 of 329, 440 of 440 in all. Frozen tasks: 2,196 fingerprints over 213
  tracks, 0 mismatches.

Files: `medabench/tracks.py` (V-*-elfar-real-n20), `medabench/tasks/V-*-elfar-real-n20.json`,
`experiments/exp257_noise_real.py`, `results/realistic/SUMMARY_n20.md`, `results/realistic/V-*-elfar-real-n20_long.csv`,
`results/benchmark/V-*-elfar-real-n20/`.

## 2026-12-30 (45): the earlier deadline-aware routers were not affected by the budget issue

Entry (43) found that the single-droplet scorer passes routers the long budget, not the deadline. Checked every router
that aims at a deadline: deadline-dp (single) and the joint-on-time family (multi, Exps 61-76) each compute the
deadline themselves from the public rule (`medabench/routers.py` DeadlineDP.route; `medabench/multi.py`
JointOnTime._cbs: D = ceil(slack x the longest time-only route)), and no other router reads its budget except to stop.
So no earlier result changes; only the first version of hv-pick-on-time, never committed, was affected.

## 2026-12-30 (44): re-choosing the route after each failure closes part of the gap, but costs more than the optimum itself (Experiment 256)

Following entry (43): hv-adaptive makes Exp 255's choice again after every failed step, from the droplet's position
and for the time left (deadline from the public rule); ours' expected-time route stays unless another is at least 1
point more likely to arrive. Headline on time, adaptive minus ours, 95 % CI, and run time with four workers:
  | board | ours | adaptive | optimum | adaptive - ours | gap closed | run time: ours / adaptive / optimum (s) |
  |---|---|---|---|---|---|---|
  | V-soft | 47.1 % | 47.9 % | 48.7 % | +0.8 [-0.2, +1.8] | 50 % | 15 / 1,052 / 162 |
  | V-hard | 52.1 % | 52.1 % | 52.7 % | +0.1 [-0.3, +0.4] | 9 % | 5 / 70 / 41 |
  | V-soft-elfar | 46.4 % | 46.6 % | 47.6 % | +0.1 [-0.8, +0.9] | 10 % | 39 / 3,146 / 160 |
  | V-hard-elfar | 30.9 % | 31.9 % | 33.3 % | +1.0 [+0.1, +1.9] | 42 % | 8 / 199 / 38 |
  | V-hard-elfar-real | 50.2 % | 50.8 % | 51.3 % | +0.7 [+0.2, +1.2] | 62 % | 36 / 1,340 / 168 |
(The realistic soft board was not run: at this rate it would take several hours.)

What this says
- Adapting during the run is what closes the gap, as entry (43) inferred: up to 62 % of it, clear of zero on the two
  walled Elfar boards. But this heuristic re-planning (five plans after every failed step) is 2 to 20 times slower
  than the exact DP, which closes all of it. So it is no cheap middle ground: where the extra 1-2 points matter, the
  DP is the better tool, and ours remains the fast choice. Not added to the Holm family; kept as a documented router.

Files: `medabench/routers.py` (hv-adaptive), `experiments/exp256_adaptive.py`, `results/deadline_optimum/SUMMARY_adaptive.md`,
`results/deadline_optimum/*_adaptive_long.csv`, `results/benchmark/*/hv-adaptive.*`.

## 2026-12-30 (43): choosing the route for the deadline does not close the last points to the optimum (Experiment 255)

Question: ours is 1-2 points below the on-time optimum (Exps 56, 234). Can a cheap choice among fixed routes close
that? New router hv-pick-on-time: plans under five step costs (ours' d / p, risk-averse d / p^1.5 and d / p^2, least
time, expected attempts with ties by time), computes each route's exact on-time probability on its own model for the
deadline, and keeps another route only if it is at least 1 point more likely to arrive than ours.

Two false starts, both fixed before the numbers below:
- v1.0 scoring never tells a router the deadline: on-time is read from the run with the long budget (score.py keeps
  r_nd's time), so a router that took its budget as the deadline saw every route as nearly sure to arrive. The router
  now computes the deadline from the public rule, ceil(1.5 x least time, health ignored), as deadline-dp does.
- Without the 1-point margin, near-zero on-time probabilities decided the pick on hopeless tasks.

Headline on time (tiers from the five planners), choice minus ours, 95 % CI:
  | board | ours | chosen for the deadline | optimum | choice - ours |
  |---|---|---|---|---|
  | V-soft | 47.1 % | 47.1 % | 48.7 % | -0.0 [-0.7, +0.7] |
  | V-hard | 52.1 % | 51.8 % | 52.7 % | -0.2 [-0.4, -0.1] |
  | V-soft-elfar | 46.4 % | 46.6 % | 47.6 % | +0.1 [-0.4, +0.7] |
  | V-hard-elfar | 30.9 % | 30.9 % | 33.3 % | -0.0 [-0.7, +0.7] |
  | V-soft-elfar-real | 48.7 % | 49.0 % | 50.2 % | +0.3 [-0.3, +1.0] |
  | V-hard-elfar-real | 50.2 % | 50.2 % | 51.3 % | +0.0 [-0.3, +0.3] |
  | V-soft-elfar-real-alt1 | 48.7 % | 48.7 % | - | -0.0 [-0.5, +0.5] |
  | V-hard-elfar-real-alt1 | 51.0 % | 51.0 % | - | -0.0 [-0.2, +0.2] |

What this says
- A negative result: among fixed routes, ours' expected-time route is already as good as any for the deadline
  (the only clear change is -0.2 on V-hard). The 1-2 points left to the optimum come from adapting during the run,
  switching routes after failures according to the time left, which only the DP does. The paper can say this
  plainly: the remaining gap is the price of committing to one route, not of the cost function.
- It also plans 2-4 times slower than ours (five plans per task). Not added to the Holm family (no claim of a gain).

Files: `medaroute/shapes.py` (costs health_time_k15, health_time_k2), `medabench/routers.py` (hv-pick-on-time),
`experiments/exp255_pick_on_time.py`, `results/deadline_optimum/SUMMARY_pick_on_time.md`,
`results/deadline_optimum/*_pick_long.csv`, `results/benchmark/*/hv-pick-on-time.*`.

## 2026-12-30 (42): how long the closest prior method takes to plan (from Elfar et al.'s DRL paper)

Read (full text, authors' lab page): Elfar, Chang, Ku, Liang, Chakrabarty, Pajic, "Deep Reinforcement Learning-based
Approach for Efficient and Reliable Droplet Routing on MEDA Biochips" (journal version of DATE 2022). They report, for
their earlier formal-synthesis router: "t ranged from 5 to 48 sec" per routing job, against "t < 0.1 sec" for their
trained network. Their DRL agent's actions are the eight directions only; the paper says droplet size stays fixed
during a routing job, so it never reshapes, and its observation includes the health levels.

What this says
- Ours plans a route in 18-60 ms (median, up to 90 x 90; Exp 238), so roughly 100 to 2,500 times faster than the
  formal-synthesis router as they report it (different machine and chips, so only the order of magnitude), and on
  the same order as their trained network, while also planning shape and being exact for expected time (Exp 248).
- Their DRL router does not reshape, and our rebuilt Elfar 2023 baseline uses the paper's actions, so it does not
  either; `baseline_fidelity.md` now says so.

## 2026-12-30 (41): the closest prior objective with several droplets (Experiment 254)

Joint planning with the cycle-count cost 1 / p (joint-health-only, Exp 84's ablation; the multi-droplet form of the
Exp 245 stand-in) against joint planning with ours, on the realistic multi-droplet board and its fresh set; mean on
time within 2 x the least time over all settings, 95 % paired CI:
  | track | joint, ours | joint, cycle cost | best sequential | ours - cycle cost |
  |---|---|---|---|---|
  | M-hard-r-real | 98.3 % | 64.2 % | sequential reshaping 89.8 % | +34.0 [+29.5, +38.8] |
  | M-hard-r-real-alt1 | 98.5 % | 62.5 % | sequential reshaping 87.5 % | +36.0 [+31.2, +40.5] |

What this says
- With several droplets the cycle objective costs even more: joint planning that counts cycles falls below
  sequential reshaping (by 25 points), because on this board every slow diagonal or shape delays the other droplets
  too. It also plans much more slowly (1,125 s for the frozen set against 642 s for ours with four workers), likely
  because many joint plans tie on cycles; not checked. Holm with the 2 new claims: 321 of 321, 432 of 432 in all.

Files: `experiments/exp254_prior_objective_multi.py`, `results/m_hard/SUMMARY_cycle_objective.md`,
`results/m_hard/M-hard-r-real*_cycle_long.csv`, `results/benchmark/M-hard-r-real*/joint-health-only.*`.

## 2026-12-30 (40): the realistic boards with a 20-electrode droplet (Experiment 253)

Tracks (frozen) V-soft-elfar-real-v20 and V-hard-elfar-real-v20: the realistic boards with a 20-electrode droplet
(4 x 5 and 5 x 4 under the 2:1 limit) in place of 12 (3 x 4, 4 x 3). Five planners, each board's own tiers:
  | board | droplet | ours | next best | lead |
  |---|---|---|---|---|
  | V-soft-elfar-real | 12 | 48.7 % | health-aware A* 13.5 % | +35.2 [+31.3, +39.0] |
  | V-soft-elfar-real | 20 | 45.3 % | Shiro 2022 14.7 % | +30.7 [+26.8, +34.5] |
  | V-hard-elfar-real | 12 | 50.2 % | Shiro 2022 30.1 % | +20.0 [+18.2, +22.0] |
  | V-hard-elfar-real | 20 | 48.6 % | Shiro 2022 32.5 % | +16.1 [+14.4, +17.9] |

What this says
- The lead stays large with a bigger droplet and narrows by 4-5 points, as on 30 x 30 (Exp 54): with 4 x 5 and 5 x 4
  the two shapes' speeds differ less (5 to 4 against 4 to 3), so choosing the shape buys less. Holm with the 8 new
  claims: 319 of 319, 430 of 430 in all. Frozen tasks: 2,162 fingerprints over 211 tracks, 0 mismatches.

Files: `medabench/tracks.py` (V-*-elfar-real-v20), `medabench/tasks/V-*-elfar-real-v20.json`,
`experiments/exp253_volume_real.py`, `results/realistic/SUMMARY_v20.md`, `results/realistic/V-*-elfar-real-v20_long.csv`,
`results/benchmark/V-*-elfar-real-v20/`.

## 2026-12-30 (39): regression check for Experiments 245-252

Re-ran exp245, exp246, exp247, exp249, exp250, exp251 and exp252 from the committed raw results: all exit cleanly and
every regenerated table matches the committed one byte for byte. (Exp 248 recomputes from the task generators and
was not re-run; it took about 5 minutes and has no random parts.)

## 2026-12-30 (38): joint planning is first on every multi-droplet track (Experiment 252)

The same sweep for the 18 frozen multi-droplet tracks with results for joint planning and sequential reshaping:
mean on time within 2 x the least time over all settings, joint minus the best sequential router run there, 95 %
paired CI over tasks. Joint planning is first on 18 of 18 and clear of zero on all 18: from +8.1 [+7.0, +9.1]
(M-2to1) and +8.5 (the realistic M-hard-r-real, near the ceiling at 98.3 %) to +32.7 [+26.7, +38.7] (four droplets,
M-k4). The best sequential router is our own sequential reshaping on 16 tracks and Shiro 2022 on two.
Full table: `results/benchmark_scoring/SUMMARY_first_multi.md`.

So across the benchmark: ours first on 83/83 single-droplet tracks, 29/29 chip-life tracks, 18/18 multi-droplet tracks,
and first or level on 30/32 bioassay tracks (Exps 249-252).

Files: `experiments/exp252_first_multi.py`, `results/benchmark_scoring/SUMMARY_first_multi.md`.

## 2026-12-30 (37): the bioassay tracks, all of them (Experiment 251)

The same sweep for the 32 frozen bioassay tracks with results for ours and health-aware A*: runs before the first late
run, ours minus the best other router run there, 95 % bootstrap over chips.
- Ours is first or level on 30 of 32 and clear of zero on 22. It is ahead on every chip on all six 30 x 60 tracks
  (+0.8 to +11.4 runs, both diagonal rules) and on the 48 x 48 PCR and protein tracks.
- The 10 tracks where the lead is not clear of zero are all on the 30 x 30 chip (or in vitro at 48 x 48 with 5 chips),
  where in vitro and protein chips last only 2 to 5 runs, so most chips tie exactly (protein: 2.0 runs for ours and
  health-aware A* on every chip of A-protein, -2x and -c20).
- The two tracks where ours is behind (A-pcr-c20-bm25 -0.2 [-0.8, +0.4], A-invitro-c20-bm25 -0.1 [-0.3, +0.1], both not
  significant) are the sensor-reads-low tracks, without the self-calibration add-on that restores them (Exp 151;
  limit 7).
Full table: `results/benchmark_scoring/SUMMARY_first_assays.md`.

Files: `experiments/exp251_first_assays.py`, `results/benchmark_scoring/SUMMARY_first_assays.md`.

## 2026-12-30 (36): ours is first over chip life on every chip-life track (Experiment 250)

The same sweep for chip life: every frozen chip-life track with results for ours, health-aware A* and Shiro 2022 (29
tracks: L-simple and L-elfar with every variant: sizes, 3,000 jobs, sensor noise, wear rates, tau ranges, move
models, the diagonal rule, the realistic track with fresh chips and faster wear, and the two pre-2:1 tracks
`lifetime` and `lifetime-elfar`, which allow any shape). Share of jobs on time over the chip's life, ours minus the best
other router run there, 95 % bootstrap over chips:
- Ours is first on 29 of 29, clear of zero on all 29, and ahead on at least 9 of 10 chips on every track (10/10 on 27).
- The smallest leads come with the shortest lives: +1.2 on L-elfar-3k (3,000 jobs, so most of the life is spent on a
  worn-out chip), +1.9 with wear twice as fast, +2.1 with tau drawn from 0.3-0.5 (faster wear). The largest are where a
  reshape takes one step (-r1 tracks, +24.5 and +30.3), where droplets can travel by reshaping (Exp 191).
Full table: `results/benchmark_scoring/SUMMARY_first_life.md`.

Files: `experiments/exp250_first_life.py`, `results/benchmark_scoring/SUMMARY_first_life.md`.

## 2026-12-30 (35): ours is first on every single-droplet track that has all five planners (Experiment 249)

A sweep over every frozen single-droplet track with die-0 results for all five planners (83 tracks: the v1.0 boards and
every variant built since, sizes, deadlines' boards, move models, sensors, clusters, fresh sets, realistic boards).
Headline on time with each track's own tiers, ours minus the best other planner, 95 % paired CI:
- Ours is first on 83 of 83, and the lead is clear of zero on 82.
- The one exception is V-soft-unit, where every step takes one time unit whatever the droplet's shape (Exp 62's
  check that the gain needs a shape-dependent speed): +0.4 [-0.1, +1.0] over health-aware A*. That is the expected
  result, not a failure: with no speed difference between shapes, ours and health-aware A* plan nearly the same routes.
Full table: `results/benchmark_scoring/SUMMARY_first_everywhere.md`.

Files: `experiments/exp249_first_everywhere.py`, `results/benchmark_scoring/SUMMARY_first_everywhere.md`.

## 2026-12-30 (34): our router's plan is the exact minimum expected time (Experiment 248)

Why it should be: on the benchmark's executor a failed step costs its duration and leaves the droplet in place, so a
step from u to v tried until it succeeds costs d / p in expectation, and the stochastic shortest path problem (pick a
next step in every state to minimise the expected time to the goal) reduces to a shortest path with cost d / p, which
our router solves with A*. Check, without assuming the reduction: value iteration over every reachable (position,
shape) state with the general retry fixed point q = (c + p V(v)) / p, on the router's own model (sensor readings), for
20 tasks at the middle setting of three boards; compared with the cost of the router's plan:
  | board | objective | routable tasks | largest relative gap |
  |---|---|---|---|
  | V-soft-elfar | expected time (ours) | 20 | 1.4e-16 |
  | V-soft-elfar | expected cycles (Exp 245 stand-in) | 20 | 2.2e-16 |
  | V-hard-elfar | expected time (ours) | 11 | 2.1e-16 |
  | V-hard-elfar | expected cycles | 11 | 2.4e-16 |
  | V-hard-elfar-real (diagonal rule, clusters) | expected time (ours) | 17 | 4.0e-16 |
  | V-hard-elfar-real | expected cycles | 17 | 5.4e-16 |

What this says
- Both planners are exact for their own objectives (gaps at floating-point rounding). So the paper can state as a
  proposition: under retry-in-place failures, health- and velocity-aware reshaping returns the minimum expected
  delivery time over all adaptive policies on the sensed model, in A* time rather than by model checking; and the Exp
  245 stand-in is the exact minimum of Elfar et al.'s cycle objective. The difference between them in Exps 245-247 is
  therefore purely the objective.
- What it is not: the on-time optimum. Minimising expected time is not maximising the chance of meeting a deadline;
  the deadline-aware DP does that, and ours reaches 96-99 % of it (Exps 56, 137, 186, 194, 234).

Files: `experiments/exp248_expected_time_exact.py`, `results/deadline_optimum/SUMMARY_expected_time_exact.md`.

## 2026-12-30 (33): the closest prior objective with its ties broken by time (Experiment 247)

Under step cost 1 / p many routes tie on expected cycles, and Dijkstra keeps whichever it reaches first, so Exp 245's
stand-in could look worse than the objective deserves. New router abl-health-reshape-tb (cost 1 / p + 1e-4
duration, `medaroute/shapes.py` "health_tb"): among equal-cycle routes it takes the fastest. Headline on time (tiers
from the five planners) and chip life, ours minus each, 95 % CI:
  | board | stand-in | ties by time | ours | ours - stand-in | ours - ties by time |
  |---|---|---|---|---|---|
  | V-soft-elfar | 36.6 % | 38.0 % | 46.4 % | +9.9 [+7.4, +12.3] | +8.4 [+6.1, +10.9] |
  | V-hard-elfar | 25.9 % | 26.2 % | 30.9 % | +5.0 [+3.3, +6.7] | +4.7 [+3.0, +6.4] |
  | V-soft-elfar-real | 13.3 % | 18.5 % | 48.7 % | +35.3 [+31.5, +39.2] | +30.2 [+26.3, +34.0] |
  | V-hard-elfar-real | 13.1 % | 13.5 % | 50.2 % | +37.0 [+35.0, +39.0] | +36.7 [+34.7, +38.7] |
  | L-elfar-real (chip life) | 16.6 % | 17.0 % | 37.5 % | +20.9 [+19.8, +22.3] | +20.6 [+19.4, +22.1] |

What this says
- Fairer ties help the cycle-count objective by 0.3 to 5.2 points and leave the gap nearly as large. The gap is the
  objective, not the tie-break: a route with fewer expected cycles can still take much longer, through slow diagonals
  or a slow shape, and a cycle count prefers it whenever the cycle counts differ at all. Holm with the 5 new claims:
  311 of 311, 422 of 422 in all. Frozen tasks unchanged (no new tracks).

Files: `medaroute/shapes.py` (cost "health_tb"), `medabench/routers.py` (abl-health-reshape-tb),
`experiments/exp247_prior_objective_ties.py`, `results/ablation/SUMMARY_formal_synthesis_ties.md`,
`results/ablation/V-*-elfar*_ties_long.csv`, `results/benchmark/*/abl-health-reshape-tb.*`.

## 2026-12-30 (32): the bioassay comparison under v1.0's diagonal rule too (Experiment 246, extended)

So that entry (31) is not tied to Shiro et al.'s rule, the stand-in also on A-*-30x60 (v1.0's max(h, w)), 20 chips:
  | assay | rule | ours | stand-in | Shiro 2022 | ours - stand-in | chips ahead |
  |---|---|---|---|---|---|---|
  | PCR | max(h, w) | 19.2 | 15.8 | 13.1 | +3.4 [+2.5, +4.2] | 17/20 |
  | in vitro | max(h, w) | 5.0 | 3.9 | 3.0 | +1.1 [+1.0, +1.2] | 20/20 |
  | protein | max(h, w) | 2.9 | 2.0 | 2.0 | +0.8 [+0.7, +1.0] | 17/20 |
  | PCR / in vitro / protein | h + w | 21.6 / 6.0 / 3.0 | 8.7 / 2.0 / 1.0 | 10.2 / 3.0 / 2.0 | +12.9 / +4.0 / +2.0 | 20/20 each |
(runs before the first late run, means over chips; 95 % bootstrap over chips.)

What this says
- Under v1.0's rule the cycle-count objective is the strongest other planner on the bioassays (ahead of Shiro 2022),
  and ours still gets 22-45 % more runs, on 17 to 20 of 20 chips. Under the h + w rule the gap grows to 2.5-3 times,
  as on the single-droplet boards: the more droplet speed depends on shape, the more the cycle count misleads.
- Holm with the 3 more claims: 306 of 306, 417 of 417 in all. Entry (31)'s sentence that the stand-in does worse than
  Shiro 2022 holds only under the h + w rule.

## 2026-12-30 (31): the closest prior objective on the bioassays (Experiment 246)

Exp 245's stand-in for Elfar et al.'s min-expected-cycles objective with morphing (abl-health-reshape) on the three
published bioassays at 30 x 60 with Shiro et al.'s diagonal rule (A-*-30x60-ds, 20 chips, Exp 193). Runs before the
first late run, mean over chips; ours minus the stand-in, 95 % bootstrap over chips:
  | assay | ours | stand-in | Shiro 2022 | ours - stand-in | chips ahead | successful runs, ours / stand-in |
  |---|---|---|---|---|---|---|
  | PCR | 21.6 | 8.7 | 10.2 | +12.9 [+12.1, +13.8] | 20/20 | 22.1 / 9.7 |
  | in vitro | 6.0 | 2.0 | 3.0 | +4.0 [+4.0, +4.0] | 20/20 | 6.0 / 2.0 |
  | protein | 3.0 | 1.0 | 2.0 | +2.0 [+2.0, +2.0] | 20/20 | 3.0 / 1.0 |
(The in vitro and protein intervals are a single value because every chip gives the same counts.)

What this says
- On the bioassays with the h + w rule the cycle-count objective does worse than Shiro 2022, which ignores health, and ours gets 2.5 to
  3 times as many runs out of each chip as it does. Holm with the 3 new claims: 303 of 303, 414 of 414 in all.

Files: `experiments/exp246_prior_objective_assays.py`, `results/assay_life/SUMMARY_prior_objective.md`,
`results/benchmark/A-*-30x60-ds/abl-health-reshape.*`.

## 2026-12-30 (30): a figure for the closest prior objective

`figures/fig_prior_objective.*`: headline on time of the Exp 245 stand-in for Elfar et al.'s objective and of ours, on
the soft and walled Elfar-model chips at 30 x 30, 30 x 60, with 4 x 4 clusters, under the diagonal rule and on the
realistic board, read from `results/ablation/SUMMARY_formal_synthesis.md`. Thirteen figures in all; the others
rebuild unchanged.

## 2026-12-30 (29): regression check for Experiments 231-245

Re-ran every analysis script added today (exp231 to exp245, exp236 for all four chip-life tracks) from the committed
raw results: all exit cleanly and every regenerated table matches the committed one byte for byte (working tree clean
afterwards). Exp 238's timings were not re-run, since they vary with the machine.

## 2026-12-30 (28): the closest prior objective at looser deadlines (Experiment 245, second table)

The Exp 245 stand-in (Elfar et al.'s min-expected-cycles objective with morphing) against ours at 2 T and 3 T, tiers
from the five planners at that deadline, 95 % CI:
  | board | 2 T | 3 T |
  |---|---|---|
  | V-soft-elfar | +7.2 [+4.3, +10.0] | +5.2 [+2.5, +8.0] |
  | V-hard-elfar | +1.3 [+0.5, +2.3] | +0.2 [+0.0, +0.4] |
  | V-soft-elfar-real | +23.3 [+20.7, +26.2] | +15.3 [+12.3, +18.3] |
  | V-hard-elfar-real | +15.3 [+13.0, +17.7] | +0.8 [+0.2, +1.4] |

What this says
- On walled chips a loose deadline lets the cycle-count objective catch up almost fully (+0.2 and +0.8 at 3 T), as
  for every router there (limit 1): slow but safe routes also arrive. On soft chips, and on the realistic walled
  chip up to 2 T, the gap stays large. The paper should give the deadline with this comparison.

## 2026-12-30 (27): ours against the closest prior objective, Elfar et al.'s synthesis with morphing (Experiment 245)

The novelty check's highest-overlap papers (Elfar et al., DATE 2021 and TCAD 2022) model health and morphing together
but never evaluate morphing. Their synthesis query, from the DATE 2021 full text: "Rmin=? [ (not h) U g ]", "minimize
the number of cycles required to eventually reach a goal state ... while never encountering a hazard state"; no
deadline, no synthesis times reported, a simulated 30 x 60 chip. On the benchmark's executor (`medabench/api.py`,
Actuator: a failed attempt costs its duration and leaves the droplet in place) that minimum is a shortest path with
step cost 1 / p over position-and-shape states, which is the ablation corner abl-health-reshape. Run as a stand-in
(Dijkstra, not PRISM-games, no hazard bounds, not the authors' code), headline on time and ours minus it, 95 % CI:
  | board | stand-in | ours | lead |
  |---|---|---|---|
  | V-soft / V-hard (30 x 30) | 37.6 / 46.2 % | 47.1 / 52.1 % | +9.6 / +5.8 |
  | V-soft-elfar / V-hard-elfar | 36.6 / 25.9 % | 46.4 / 30.9 % | +9.9 [+7.4, +12.3] / +5.0 [+3.3, +6.7] |
  | the four 30 x 60 boards | 18.5-45.5 % | 26.1-57.5 % | +7.6 to +19.0 |
  | the four diagonal-rule boards | 10.6-19.4 % | 41.7-49.0 % | +22.3 to +37.3 |
  | the four 4 x 4 cluster boards | 33.9-64.2 % | 40.9-75.8 % | +2.2 [+1.2, +3.3] to +11.6 |
  | realistic boards, frozen and fresh | 13.1-16.7 % | 48.7-51.0 % | +32.0 to +37.7 |
  | chip life: L-elfar, -ds, -30x60, -real | 24.2, 16.7, 24.9, 16.6 % | 27.1, 32.0, 31.5, 37.5 % | +2.9, +15.3, +6.6, +20.9 (10/10 chips each) |
Full table: `results/ablation/SUMMARY_formal_synthesis.md`. Holm with these 24 claims: 300 of 300, 411 of 411 in all.

What this says
- The closest prior model, run with its own objective and with morphing switched on, is behind ours everywhere, by
  the most where droplet speed depends most on shape (diagonal rule, realistic boards). What ours adds is the step
  duration in the cost (duration / p instead of 1 / p), so the paper can state the gap precisely: optimising cycles
  ignores shape-dependent velocity, and that is where morphing pays.
- The stand-in is only as faithful as the reduction: it holds because a failed step leaves the droplet in place, which
  both their model and ours assume. Their text (DATE 2021): "If a is successfully executed on delta(k), the resulting
  droplet location is delta(k+1) = a(delta(k)). Otherwise, the droplet location remains unchanged." Every action is one
  time step, so their cost is cycles, not shape-dependent time. One difference: their Fig. 5 lists outcomes for a
  diagonal move in which only one component succeeds (inferred from the figure, not stated); the benchmark's diagonal
  step succeeds or fails as a whole. Their hazard bounds would only restrict the stand-in further.
- novelty_check.md has an addendum with the safe wording.

Files: `experiments/exp245_formal_synthesis_objective.py`, `results/ablation/SUMMARY_formal_synthesis.md`,
`docs/research/novelty_check.md`, `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-30 (26): the realistic chip-life lead under faster wear (Experiment 244)

Tracks (frozen) L-elfar-real-w05 and L-elfar-real-w03: L-elfar-real with Elfar's c x 0.5 and x 0.3 (wear 2 and about
3 times as fast; c x 0.3 puts c in [150, 240], nearer the ~200-actuation limit Liang et al. cite, entry (25)).
Share of jobs on time over each chip's life, 10 chips x 1,000 jobs, 95 % bootstrap over chips:
  | wear | ours | health-aware A* | Shiro 2022 | A* | ours - Shiro 2022 | ours - health-aware A* | chips ahead of both |
  |---|---|---|---|---|---|---|---|
  | Elfar's c (Exp 221) | 37.5 % | 14.6 % | 27.4 % | 2.3 % | +10.2 [+8.9, +11.3] | +22.9 [+21.5, +24.5] | 10/10 |
  | c x 0.5 | 18.6 % | 7.4 % | 13.8 % | 1.2 % | +4.7 [+4.2, +5.3] | +11.2 [+10.6, +11.9] | 10/10 |
  | c x 0.3 | 11.3 % | 4.4 % | 8.3 % | 0.8 % | +3.0 [+2.6, +3.4] | +6.9 [+6.4, +7.4] | 10/10 |

What this says
- Faster wear shortens every router's useful life, and the lead in points shrinks with it, but ours stays ahead on
  every chip and its relative gain over Shiro 2022 is the same at every rate (37 %, 34 %, 36 % more jobs on time).
  As on 30 x 30 (Exp 103), the chip-life result does not hang on the borrowed wear constants.
- Holm with the 6 new claims: 276 of 276, 387 of 387 in all. Frozen tasks: 2,128 fingerprints over 209 tracks, 0
  mismatches. (The machine restarted during the runs; the c x 0.3 runs were started again from scratch.)

Files: `medabench/tracks.py` (L-elfar-real-w05, -w03), `medabench/tasks/L-elfar-real-w0*.json`,
`experiments/exp244_fast_wear_real.py`, `results/wear_rate/SUMMARY_real.md`, `results/benchmark/L-elfar-real-w0*/`.

## 2026-12-30 (25): planning time against a real MEDA chip's cycle; a charge-limit figure for the wear model

Read (full text, open PDF on the authors' lab page): Liang, Zhong, Pajic and Chakrabarty, "Extending the Lifetime of
MEDA Biochips by Selective Sensing on Microelectrodes," CASES 2020 / ESWEEK-TCAD special issue. They state, citing
their earlier work: "The scan-chain operates on a 1 MHz clock", "The sensing operation takes 250 ms", and "An
operational cycle requires a total of 1003.6 ms to finish all the four procedures." They also cite prior work that
"the electrode can only be charged up to 200 times before it is completely degraded", and project lifetimes under
charge limits of 200 to 1,000; the paper itself has no measured degradation curve.

What this says
- Against a cycle of about 1 s, ours plans in 18-60 ms (at most 133 ms at the 90th percentile, 90 x 90; Exp 238), so
  planning a route costs at most about a seventh of one actuation step, and usually 2-6 %. The exact DP needs up
  to about 1.6 s on 90 x 90, more than one cycle. This answers entry (19)'s open point, as the authors' figure.
- The charge limit of 200 to 1,000 actuations is the MEDA-side figure the wear model lacks (limit 8): our Elfar wear
  uses c in [500, 800] actuations per factor tau (realism.md), inside that span. Not the same quantity (a cutoff, not
  a decay constant), so it supports the order of magnitude only; noted in limits.md and realism.md.

## 2026-12-30 (24): the realistic boards with a 1-bit health sensor (Experiment 243)

Tracks (frozen) V-soft-elfar-real-b1 and V-hard-elfar-real-b1: the realistic boards (Exp 220) with a 1-bit sensor in
place of 3 bits. Five planners plus ours with the bin-midpoint fix (hv-reshaping-mid, Exp 49); tiers from the five:
  | board | sensor | ours | ours, midpoint | best other | ours - best other | midpoint - best other |
  |---|---|---|---|---|---|---|
  | V-soft-elfar-real | 3 bits | 48.7 % | - | health-aware A* 13.5 % | +35.2 [+31.3, +39.0] | - |
  | V-soft-elfar-real | 1 bit | 48.7 % | 44.5 % | health-aware A* 13.5 % | +35.2 [+31.3, +39.0] | +31.0 [+27.3, +34.7] |
  | V-hard-elfar-real | 3 bits | 50.2 % | - | Shiro 2022 30.1 % | +20.0 [+18.2, +22.0] | - |
  | V-hard-elfar-real | 1 bit | 46.7 % | 49.8 % | Shiro 2022 30.1 % | +16.6 [+14.7, +18.5] | +19.7 [+17.9, +21.5] |

What this says
- On the soft chip nothing changes, by construction: its electrodes are either dead (health 0) or healthy (health 1)
  at every setting (checked on two tasks per setting), so 1 bit reads them exactly as 3 bits do. The midpoint fix
  hurts there (-4.2), because it reads a dead electrode's 0 as 0.25. So the fix belongs only where health is graded.
- On the walled chip, where health is graded, 1 bit costs ours 3.5 points but the lead stays large (+16.6), and the
  midpoint fix brings ours back to 49.8 %, 0.4 below the 3-bit level, as on 30 x 30 (Exp 49). Shiro 2022 does not
  read health, so its score is the same at both sensor depths.
- Holm with the 8 new claims (ours against each of the four others on both 1-bit boards): 270 of 270, 381 of 381
  in all.

Files: `medabench/tracks.py` (V-*-elfar-real-b1), `medabench/tasks/V-*-elfar-real-b1.json`,
`experiments/exp243_coarse_sensor_real.py`, `results/realistic/SUMMARY_b1.md`, `results/realistic/V-*-elfar-real-b1_b1_long.csv`,
`results/benchmark/V-*-elfar-real-b1/`.

## 2026-12-30 (23): several droplets on a fresh realistic task set (Experiment 242)

Track (frozen) M-hard-r-real-alt1: M-hard-r-real (Exp 222) with seed offset 1e9. Mean on time over all settings at
the 2 x deadline; brackets: minus joint planning, 95 % paired CI over tasks:
  | router | frozen set (Exp 222) | fresh set |
  |---|---|---|
  | joint planning (ours) | 98.3 % | 98.5 % |
  | sequential reshaping (ours) | 89.8 % (-8.5 [-11.5, -5.8]) | 87.5 % (-11.0 [-14.0, -8.0]) |
  | Shiro 2022, sequential | 74.2 % (-24.0) | 75.0 % (-23.5 [-27.7, -19.2]) |
  | health-aware A*, sequential | 45.0 % (-53.2) | 47.0 % (-51.5 [-56.2, -46.7]) |

The order and the leads repeat (joint over sequential reshaping within 2.5 points). Holm with the 3 new claims:
262 of 262, 373 of 373 in all. Frozen tasks: 2,090 fingerprints over 205 tracks, 0 mismatches.
Joint planning took 696 s with four workers; the sequential routers about 50 s each.

Files: `medabench/tracks.py` (M-hard-r-real-alt1), `medabench/tasks/M-hard-r-real-alt1.json`,
`experiments/exp242_multi_real_fresh.py`, `results/m_hard/SUMMARY_multi_real_fresh.md`, `results/m_hard/M-hard-r-real*_real_long.csv`,
`results/benchmark/M-hard-r-real-alt1/`.

## 2026-12-30 (22): the realistic chip-life lead on ten fresh chips (Experiment 241)

Track (frozen) L-elfar-real-alt1: L-elfar-real with chips 12-21, which no track used before (lifetime chips draw
from rng 10,000 + chip id; every other chip-life track uses chips 2-11). 1,000 jobs per chip:
  | track | ours | health-aware A* | Shiro 2022 | A* | ours - Shiro 2022 | ours - health-aware A* | chips ahead of both |
  |---|---|---|---|---|---|---|---|
  | L-elfar-real (chips 2-11) | 37.5 % | 14.6 % | 27.4 % | 2.3 % | +10.2 [+8.9, +11.3] | +22.9 [+21.5, +24.5] | 10/10 |
  | L-elfar-real-alt1 (chips 12-21) | 37.2 % | 14.6 % | 27.7 % | 2.1 % | +9.5 [+8.3, +10.6] | +22.6 [+21.3, +24.1] | 10/10 |

The lead repeats within 0.7 points and the order is the same. Holm (exp177) with the 3 new claims and one more that
the run of A* on L-elfar-ds for Exp 239 made possible (ours against A* there): 259 of 259 hold, 370 of 370 in all.
Frozen tasks: 2,074 fingerprints over 204 tracks, 0 mismatches.

Files: `medabench/tracks.py` (L-elfar-real-alt1), `medabench/tasks/L-elfar-real-alt1.json`,
`experiments/exp241_fresh_chips_life.py`, `results/fresh_task_sets/SUMMARY_life_real.md`,
`results/benchmark/L-elfar-real-alt1/`, `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-30 (21): the wear reason for the chip-life overlap is wrong; the time savings overlap (Experiment 240)

Entry (20) guessed that faster routes wear the chip less, so speed does part of health's work over chip life. Test,
from the per-chip fields already in the chip-life result files of the eight corners (Exps 236, 239): electrodes
dead at the end of life (health < 0.1) and the total move time over all jobs; contrasts / 4, 95 % bootstrap over
the 10 chips:
  | track | dead: ours / A* | dead: health | dead: speed | dead: health x speed | time: health | time: speed | time: health x speed |
  |---|---|---|---|---|---|---|---|
  | L-elfar | 10 / 88 | -80 [-84, -76] | +2 [+0, +5] | -3 [-5, -1] | -1,326 | -973 | +621 [+506, +739] |
  | L-elfar-ds | 25 / 94 | -86 [-91, -82] | +17 [+15, +19] | -13 [-16, -11] | -1,597 | -2,895 | +237 [+127, +339] |
  | L-elfar-30x60 | 13 / 110 | -100 [-110, -91] | +2 [-0, +4] | -1 [-3, +1] | -1,976 | -1,721 | +341 [+188, +485] |
  | L-elfar-real | 26 / 105 | -102 [-106, -99] | +19 [+15, +24] | -14 [-18, -9] | -2,086 | -4,490 | -138 [-242, -33] |
(Time in steps summed over the chip's 1,000 jobs; all main effects on time are clear of zero. Full table with shape
and speed x shape: `results/ablation/SUMMARY_wear.md`.)

What this says
- The wear guess is wrong. Speed does not keep the chip healthier: it leaves more dead electrodes (+2 to +19, most
  under the diagonal rule). It is not that fast routes crowd onto the same cells: speed raises the number of
  electrodes ever actuated (+40 to +103), and health raises it far more (+368 to +833), so both spread the traffic.
  Why speed still leaves more dead electrodes is not known. Health is what
  keeps electrodes alive (80 to 102 fewer dead), and it also cancels most of speed's extra wear (health x speed -13
  and -14 on the diagonal-rule tracks).
- What overlaps is time. Health and speed each cut the total move time, and on three tracks together they cut less
  than the sum (health x speed on time +237 to +621 steps): avoiding unhealthy cells already avoids the slow failed
  steps that speed would also save. The order matches the on-time interaction: the largest time overlap (L-elfar,
  +621) goes with the most negative on-time health x speed (-3.5), and on L-elfar-real, where the time savings
  slightly reinforce (-138), the on-time value is least negative (-1.2). Four tracks only, so this is a pattern, not
  a test.
- Entry (20)'s reason is replaced by this one in the findings.

Files: `experiments/exp240_wear_ablation.py`, `results/ablation/SUMMARY_wear.md`.

## 2026-12-30 (20): health x speed over chip life on four tracks (Experiment 239)

Exp 236 left open why health x speed is negative over chip life. The same eight-corner ablation over the 10 chips of
L-elfar (30 x 30), L-elfar-ds (30 x 30, diagonal rule) and L-elfar-30x60, with the 11 missing corners run now; share
of jobs on time over chip life, contrasts / 4, 95 % paired bootstrap over chips, chips > 0 in brackets:
  | effect | L-elfar | L-elfar-ds | L-elfar-30x60 | L-elfar-real (Exp 236) |
  |---|---|---|---|---|
  | health | +9.5 (10/10) | +11.3 (10/10) | +11.5 (10/10) | +12.1 (10/10) |
  | speed | +5.0 (10/10) | +13.6 (10/10) | +5.3 (10/10) | +15.5 (10/10) |
  | shape | +2.3 (10/10) | +5.6 (10/10) | +4.6 (10/10) | +8.5 (10/10) |
  | health x speed | -3.5 [-4.0, -3.0] (0/10) | -2.3 [-2.8, -1.8] (0/10) | -2.2 [-2.7, -1.6] (0/10) | -1.2 [-1.6, -0.8] (1/10) |
  | health x shape | -0.1 | -0.9 | +0.9 | +0.1 |
  | speed x shape | +1.9 (10/10) | +5.3 (10/10) | +3.6 (10/10) | +7.5 (10/10) |
  | health x speed x shape | -0.4 | -1.2 | -0.1 | -0.8 |

What this says
- Over chip life health x speed is negative on every track, so it is a property of chip life, not of the realistic
  rules. The diagonal rule and the larger chip each move it towards zero (-3.5 to -2.3 and -2.2), and together they
  give the least negative value (-1.2), the same direction as for single routes (Exps 197, 231).
- Every main effect is positive on all 10 chips on all four tracks, and speed x shape is positive on all 40 chips.
  So over chip life the three parts each help and speed and shape reinforce; health and speed partly cover for each
  other. A likely reason, not tested: over many jobs both parts keep the chip healthy in their own way. Faster
  routes actuate fewer cells per job, so they wear the chip less, and health-aware routes spread the wear, so each
  does part of the other's work for chip life. [Tested in entry (21): wrong; speed adds wear, and the overlap is in
  move time.] (A time-only router does not see health, so it cannot be avoiding
  worn cells directly.) Measuring end-of-life wear per corner would test this; the result files keep only
  per-job success.

Files: `experiments/exp236_ablation_life_real.py` (TRACK=...), `results/ablation/SUMMARY_life_{L-elfar,L-elfar-ds,L-elfar-30x60}.md`,
`results/benchmark/L-elfar{,-ds,-30x60}/` (the new corners).

## 2026-12-30 (19): planning time against chip size (Experiment 238)

Exp 43 measured planning time on V-soft only. Wall-clock ms per task, median / 90th percentile over 30 tasks at
each board's middle setting, one process (the machine was otherwise idle, but read the numbers as relative); the
deadline-aware DP has no separate plan step, so its whole route() call is timed:
  | router | 30 x 30 (V-soft-elfar) | 60 x 60 (V-soft-elfar-s60) | 90 x 90 (V-soft-s90) | realistic, soft | realistic, walls |
  |---|---|---|---|---|---|
  | A* | 1.2 / 4.2 | 5.1 / 11.2 | 7.3 / 13.7 | 2.0 / 7.6 | 1.8 / 5.0 |
  | Health-aware A* | 4.9 / 11.4 | 15.5 / 32.1 | 17.1 / 36.4 | 9.1 / 26.6 | 3.4 / 8.2 |
  | Keszocze 2017 | 3.0 / 8.5 | 9.5 / 32.5 | 12.2 / 33.5 | 4.8 / 17.2 | 5.3 / 16.6 |
  | Shiro 2022 | 5.6 / 13.7 | 19.7 / 40.6 | 20.1 / 68.7 | 12.1 / 35.3 | 8.2 / 28.7 |
  | ours | 18.2 / 38.8 | 55.7 / 116.9 | 59.5 / 132.8 | 39.5 / 92.6 | 13.3 / 32.1 |
  | deadline-aware DP | 85.4 / 129.3 | 446.2 / 581.7 | 989.2 / 1624.7 | 217.2 / 335.9 | 114.2 / 170.7 |
(The 90 x 90 board uses the mean-health model; there is no Elfar-model 90 x 90 track.)

What this says
- Ours plans in tens of milliseconds, under 0.14 s at the 90th percentile even on a 90 x 90 chip: about 3 times
  Shiro 2022 and 2 to 4 times health-aware A*, and 5 to 17 times faster than the exact optimum, whose cost grows
  fastest with chip size (17 times ours at 90 x 90). So the 1-3 points that ours leaves below the optimum buy a large
  saving in planning time, which matters most on large chips.
- How these times compare with one actuation step on a real MEDA chip is not checked; it needs a hardware figure
  from the literature [answered in entry (25): about 1 s per cycle]. Hamachiyo et al. (Biosensors 2025, open full text read) give none: they count steps in abstract
  time units. They report their exact ILP router's average solving time as 7,192 s (6,308 s with their extra
  constraint) against 11,538 s for the earlier exact method, on their own instances with a 50,000 s limit. Not the
  same instances, so not a direct comparison, but it places exact shape-aware routing in hours and ours in
  milliseconds.

Files: `experiments/exp238_decision_time_scale.py`, `results/decision_time/SUMMARY_scale.md`.

## 2026-12-30 (18): Holm with the deadline claims of Experiment 237

`exp177_holm_dec29.py` now also takes ours against each of the four other planners on the four realistic sets
(frozen and fresh) at 1.25, 2 and 3 T, headline settings at each deadline: 48 more claims. 255 of 255 hold after Holm
at 0.05 (Exps 172-237), 366 of 366 in all. Among the new claims the smallest leads are the walled chip at 3 T against
Shiro 2022 (+1.3 and +1.7 points, raw p 0.0011 and 0.0005); only V-hard-m07 against Shiro 2022 (Exp 176) has a larger
raw p (0.00135). Every Holm p is at most 0.013.

Files: `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-30 (17): the realistic boards' lead at other deadlines (Experiment 237)

No new runs: the Exp 220 and Exp 230 results rescored at on time within ceil(s T), tiers from each set's own five
planners at that deadline (so the headline settings change with s), lead of ours over the next best, 95 % CI:
  | board | 1.25 T | 1.5 T | 2 T | 3 T |
  |---|---|---|---|---|
  | V-soft-elfar-real | +26.2 [+22.5, +30.0] | +35.2 | +26.2 [+23.4, +29.0] | +20.3 [+17.2, +23.7] |
  | V-hard-elfar-real | +7.3 [+5.7, +9.0] | +20.0 | +8.2 [+6.4, +10.1] | +1.3 [+0.7, +2.1] |
  | V-soft-elfar-real-alt1 | +30.5 [+26.8, +34.2] | +32.5 | +34.0 [+30.2, +37.8] | +19.2 [+16.0, +22.3] |
  | V-hard-elfar-real-alt1 | +6.5 [+4.9, +8.3] | +20.5 | +7.7 [+5.9, +9.6] | +1.7 [+0.9, +2.6] |
The next best is Shiro 2022 on the walled chip at every deadline and on the soft chip at 1.25 T, health-aware A*
otherwise. Per setting (Exp 205's rule) at 1.25, 2 and 3 T over the four sets: 95 / 119 / 110 pairs ahead, 41 / 17 /
26 level, 0 behind, so 0 of 408 more comparisons behind; the never-behind count is now 3,018.

What this says
- The lead is clear of zero at every deadline on all four sets. It is largest at the benchmark's 1.5 T. On the walled
  chip a loose deadline (3 T) shrinks it to 1-2 points, as on the 30 x 30 Elfar boards (+3.2, Exp 181), because a
  slow but healthy route then also arrives in time; it does not vanish as it does under the mean-health model
  (limit 1).

Files: `experiments/exp237_deadline_real.py`, `results/realistic/SUMMARY_deadlines.md`,
`results/realistic/SUMMARY_per_setting_slack{125,2,3}.md`.

## 2026-12-30 (16): the ablation over chip life on the realistic track (Experiment 236)

Exp 35's eight corners over the 10 chips of L-elfar-real (L-elfar-30x60 with the diagonal rule, Exp 221), measured as
the share of jobs on time over each chip's life; contrasts / 4, 95 % paired bootstrap over chips:
  | effect | estimate | 95 % CI | chips > 0 |
  |---|---|---|---|
  | health | +12.1 | [+11.4, +12.8] | 10/10 |
  | speed | +15.5 | [+14.7, +16.4] | 10/10 |
  | shape | +8.5 | [+7.8, +9.3] | 10/10 |
  | health x speed | -1.2 | [-1.6, -0.8] | 1/10 |
  | health x shape | +0.1 | [-0.3, +0.6] | 5/10 |
  | speed x shape | +7.5 | [+6.9, +8.2] | 10/10 |
  | health x speed x shape | -0.8 | [-1.2, -0.5] | 0/10 |
Corners: ours 37.5 %, Shiro 2022 27.4 %, health + time with a fixed shape 22.2 %, health + shape without speed 16.6 %,
health-aware A* 14.6 %, time with a fixed shape 10.7 %, A* and Keszocze 2017 2.3 %.

What this says
- Over chip life every part again carries a large effect on all 10 chips, and speed x shape is again large (+7.5).
- Health x speed does not carry over: it is slightly negative over chip life (-1.2) although the track uses the
  diagonal rule. So the claim that health and speed reinforce each other holds for single routes on the realistic
  boards (Exps 231-232), not over a chip's life. Why is not checked; a likely reason, not tested: over many jobs the
  health term already steers droplets off worn cells, so adding speed brings less on top than it does for one route.
- The case for planning all three together over chip life rests on the three main effects and on speed x shape.

Files: `experiments/exp236_ablation_life_real.py`, `results/ablation/SUMMARY_life_real.md`,
`results/benchmark/L-elfar-real/{abl-time,abl-health-time,abl-health-reshape,astar,keszocze2017}.*`.

## 2026-12-30 (15): a figure for the interactions

`figures/fig_interactions.*`: health x speed and speed x shape (points, 95 % CI) on the soft and walled Elfar-model
chips at 30 x 30, 30 x 60, with 4 x 4 clusters, under the diagonal rule, and on the realistic board, read from the
committed ablation summaries (Exps 35, 196, 197, 213, 231). It shows entry (11) at a glance: health x speed is
negative or zero until the diagonal rule is on, and speed x shape is largest on the realistic walled chip. Twelve
figures in all; the other eleven rebuild unchanged.

Files: `experiments/make_figures.py` (fig_interactions), `figures/fig_interactions.png`, `figures/fig_interactions.pdf`.

## 2026-12-30 (14): why health x speed turns positive under the diagonal rule (Experiment 235)

Entry (11) left open why health and speed reinforce each other only under Shiro et al.'s h + w diagonal rule. Test:
for the first 40 tasks of every setting (360 per board), plans by ours (health + time), health only
(abl-health-reshape: expected attempts, durations ignored) and time only (Shiro 2022), with the share of diagonal
steps and the planned move time (sum of step durations, retries not counted) relative to ours:
  | board | router | diagonal steps | planned move time / ours |
  |---|---|---|---|
  | V-soft-elfar | ours | 26.9 % | 1.00 |
  | V-soft-elfar | health only | 38.8 % | 1.05 |
  | V-soft-elfar | time only | 42.1 % | 0.82 |
  | V-soft-elfar-ds | ours | 6.9 % | 1.00 |
  | V-soft-elfar-ds | health only | 38.8 % | 1.15 |
  | V-soft-elfar-ds | time only | 3.6 % | 0.86 |
  | V-hard-elfar | ours | 28.4 % | 1.00 |
  | V-hard-elfar | health only | 33.7 % | 1.03 |
  | V-hard-elfar | time only | 40.8 % | 0.93 |
  | V-hard-elfar-ds | ours | 5.4 % | 1.00 |
  | V-hard-elfar-ds | health only | 33.7 % | 1.09 |
  | V-hard-elfar-ds | time only | 12.4 % | 0.97 |

What this says
- The hypothesis holds. A health-only router takes diagonal steps as often under either rule (39 % and 34 %), since a
  diagonal covers two cells for one attempt and it ignores durations. Once a diagonal costs h + w, the routers that
  see time drop diagonals to 4-12 % of steps, and the health-only router's plans grow from 5 % to 15 % slower than
  ours (soft) and from 3 % to 9 % (walls). So adding speed to a health-aware router is worth more under the h + w
  rule, which is the positive health x speed interaction (+7.0 soft, +1.0 walls, Exp 197): larger where the
  health-only router's time penalty is larger.
- This checks the planned routes, not on-time outcomes; the link to the interaction's size is by the matching order
  across the two boards, not measured directly.

Files: `experiments/exp235_diagonal_mechanism.py`, `results/ablation/SUMMARY_diagonal_mechanism.md`.

## 2026-12-30 (13): ours is at 97-98 % of the optimum on the most realistic boards (Experiment 234)

The deadline-aware DP (on-time optimum for a fixed chip, Exp 56) scored with v1.0's dice on V-soft-elfar-real and
V-hard-elfar-real, headline settings from Exp 220's five-planner results:
  | board | optimum | ours | best other | ours / optimum | ours' share of the headroom over the best other |
  |---|---|---|---|---|---|
  | V-soft-elfar-real | 50.2 % | 48.7 % | Health-aware A* 13.5 % | 97 % | 96 % |
  | V-hard-elfar-real | 51.3 % | 50.2 % | Shiro 2022 30.1 % | 98 % | 95 % |

What this says
- The large leads on the realistic boards (+35.2 and +20.0) leave little room: ours is 1.5 and 1.1 points below the
  provable best and covers 95-96 % of what any router could gain over the best published one. Together with the
  ablation (Exps 231-232), the realistic boards give the paper's cleanest single-droplet result.
- The DP runs took 429 s and 168 s with four workers.

Files: `experiments/exp234_optimum_real.py`, `results/realistic/SUMMARY_optimum.md`,
`results/realistic/V-*-elfar-real_opt_long.csv`, `results/benchmark/V-*-elfar-real/deadline-dp.*`.

## 2026-12-30 (12): the per-setting check on the fresh realistic task sets (Experiment 233)

Exp 220's per-setting rule (Exp 205) on V-soft-elfar-real-alt1 and V-hard-elfar-real-alt1. Ours is behind no other
planner on any setting: 55 pairs ahead, 13 level, 0 behind (frozen sets, Exp 220: 55, 13, 0). Worst pairs: soft
chip, the excluded b0.70 setting against health-aware A*, +0.0 [-1.0, +1.0]; walled chip, b0.20 (hard) against
Shiro 2022, +3.0 [+0.0, +6.0] (frozen +6.0). The never-behind count is now 2,610 comparisons.

Files: `experiments/exp233_per_setting_real_fresh.py`, `results/fresh_task_sets/SUMMARY_per_setting.md`.

## 2026-12-30 (11): where the realistic boards' interactions come from (analysis of Exps 35, 196, 197, 213, 231)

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

## 2026-12-30 (10): the realistic-board ablation on fresh task sets (Experiment 232)

Exp 231 repeated on V-soft-elfar-real-alt1 and V-hard-elfar-real-alt1 (Exp 230's fresh sets, offset 1e6), tiers
from Exp 230's five-planner results. Effects (points, 95 % paired bootstrap CI), frozen sets (Exp 231) in brackets:
  | effect | soft, fresh | (soft, frozen) | walls, fresh | (walls, frozen) |
  |---|---|---|---|---|
  | health | +23.1 [+20.8, +25.4] | (+21.7) | +16.2 [+15.2, +17.1] | (+15.3) |
  | speed | +16.8 [+15.0, +18.6] | (+17.0) | +21.9 [+20.9, +23.0] | (+21.3) |
  | shape | +6.1 [+5.0, +7.2] | (+6.4) | +12.1 [+11.4, +12.8] | (+12.6) |
  | health x speed | +7.3 [+5.5, +9.0] | (+9.2) | +5.2 [+4.3, +6.0] | (+4.2) |
  | health x shape | +2.3 [+1.3, +3.4] | (+2.5) | -0.1 [-0.7, +0.5] | (+0.7) |
  | speed x shape | +5.8 [+4.8, +7.0] | (+6.5) | +11.4 [+10.7, +12.1] | (+11.7) |
  | health x speed x shape | +2.1 [+1.1, +3.1] | (+2.6) | -0.8 [-1.4, -0.1] | (-0.1) |
Full router 48.7 % and 51.0 %; best corner without shape 32.3 % and 28.4 %.

What this says
- Every main effect and both large interactions (health x speed, speed x shape) repeat on fresh tasks within about
  2 points, all clear of zero. The small health x shape and three-way terms on the walled chip are near zero and flip
  sign between task sets, so the paper should claim only the two large interactions.
- Correction to entry (8): there all six two-way interactions were clear of zero (the walled chip's health x shape
  +0.7 [+0.1, +1.3] included), not five of six. Findings and core_evidence now state the claim that holds on both
  task sets.

Files: `experiments/exp232_ablation_real_fresh.py`, `results/ablation/SUMMARY_real_alt1.md`,
`results/ablation/V-*-elfar-real-alt1_abl_long.csv`, `results/benchmark/V-*-elfar-real-alt1/abl-*.*`.

## 2026-12-30 (9): regression check for Experiments 228-231

Re-ran exp228, exp229, exp230 and exp231 from the committed raw results, then `check_frozen_tasks.py` and
`exp177_holm_dec29.py`. Every regenerated table matches the committed one byte for byte (working tree clean
afterwards). Frozen tasks: 2,072 fingerprints over 203 tracks, 0 mismatches. Multiple-testing check: 207 of 207
hold after Holm at 0.05. Exps 226-227 are runs of exp167 with no analysis script of their own; their tables were
regenerated by exp167 at the time and are unchanged.

## 2026-12-30 (8): which part of our router carries the realistic boards' lead (Experiment 231)

Exp 35's eight corners (the three ablation routers added) on V-soft-elfar-real and V-hard-elfar-real, tiers from Exp
220's five-planner results. Effects (points, 2^3 contrast / 4, 95 % paired bootstrap CI):
  | effect | V-soft-elfar-real | V-hard-elfar-real |
  |---|---|---|
  | health | +21.7 [+19.4, +24.0] | +15.3 [+14.3, +16.3] |
  | speed | +17.0 [+15.2, +18.8] | +21.3 [+20.3, +22.3] |
  | shape | +6.4 [+5.3, +7.6] | +12.6 [+11.9, +13.3] |
  | health x speed | +9.2 [+7.6, +11.0] | +4.2 [+3.4, +5.0] |
  | health x shape | +2.5 [+1.4, +3.6] | +0.7 [+0.1, +1.3] |
  | speed x shape | +6.5 [+5.4, +7.6] | +11.7 [+11.0, +12.4] |
  | health x speed x shape | +2.6 [+1.5, +3.7] | -0.1 [-0.8, +0.5] |
The full router 48.7 % and 50.2 %; the best corner without shape (health + time, fixed shape) 30.7 % and 25.3 %.
Corner tables: `results/ablation/SUMMARY_real.md`.

What this says
- On the realistic boards all three parts carry large effects, and they reinforce each other: all six two-way
  interactions are positive and clear of zero [corrected in entry (10): this first said "five of the six"] (health x speed +9.2 on the soft chip, speed x shape +11.7 on the
  walled one). That is direct evidence for planning the three together: each part is worth more when the others are
  there, so routers that add one of them alone (health-aware A*, Shiro 2022) get only part of the gain. On the frozen
  30 x 30 boards only speed x shape was positive (+2.2 to +4.2) and health x speed was zero or negative (Exp 35), so
  the realistic rules are where planning the three together pays most.

Files: `experiments/exp231_ablation_real.py`, `results/ablation/SUMMARY_real.md`, `results/ablation/V-*-elfar-real_abl_long.csv`,
`results/benchmark/V-*-elfar-real/abl-*.*`.

## 2026-12-30 (7): the connected Drive does not hold the papers still needed

Searched Gokul's connected Google Drive for Shiro et al., Keszocze et al. and Kundu et al.: only the team's MEDA slide
deck and unrelated files matched, none of the papers. Baseline-fidelity items (R4) and the Kundu check still wait
for the PDFs (`papers_needed.md`).

## 2026-12-30 (6): the core evidence shortlist

New `docs/research/core_evidence.md`: for each of the three claims (planning health, speed and shape together; self-
calibrating health sensing; the benchmark), the experiments, numbers and figures a paper would rest on, the limits a
reviewer will ask about first, and what is still open before submission. Every number is copied from the findings.

## 2026-12-30 (5): fresh task sets on the realistic boards (Experiment 230)

Tracks (frozen) V-soft-elfar-real-alt1 and V-hard-elfar-real-alt1: one fresh task set per realistic board (seed offset
1 million), five planners, each set's own tiers (as Exp 41). Headline on time, frozen / fresh:
  | board | ours | health-aware A* | Shiro 2022 | lead, frozen | lead, fresh | order |
  |---|---|---|---|---|---|---|
  | V-soft-elfar-real | 48.7 / 48.7 % | 13.5 / 16.2 % | 12.7 / 13.8 % | +35.2 [+31.3, +39.0] | +32.5 [+29.0, +36.2] | same (tau 1.00) |
  | V-hard-elfar-real | 50.2 / 51.0 % | 11.4 / 12.0 % | 30.1 / 30.6 % | +20.0 [+18.2, +22.0] | +20.5 [+18.6, +22.3] | same (tau 1.00) |
Holm with the 8 claims: 207 of 207, 318 of 318 in all.

What this says
- The realistic boards' large leads are not a property of their frozen tasks: on fresh task sets they are +32.5 and
  +20.5, with the same router order.

Files: `medabench/tracks.py` (V-*-elfar-real-alt1), `medabench/tasks/V-*-elfar-real-alt1.json`, `experiments/exp230_fresh_real.py`,
`results/fresh_task_sets/SUMMARY_real.md`, `results/fresh_task_sets/V-*-elfar-real*_long.csv`, `results/benchmark/V-*-elfar-real-alt1/`,
`experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-30 (4): a figure for the realistic boards (figure 11)

`figures/fig_realistic.*`: headline on time on the frozen 30 x 30 Elfar boards against the most realistic boards
(Exp 220), and chip life on L-elfar against L-elfar-real (Exp 221), for ours, health-aware A*, Shiro 2022 and A*
(A* was not run over chip life). Read from `results/realistic/SUMMARY.md`; nothing rescored. It shows the
compounding of Exp 220: health-aware A* collapses under the h + w rule, Shiro 2022 stays low on the soft chip, and
ours keeps or raises its level.

Files: `experiments/make_figures.py` (fig_realistic), `figures/fig_realistic.png`, `figures/fig_realistic.pdf`.

## 2026-12-30 (3): a sudden sensor fault on the realistic chip-life track (Experiment 229)

Track (frozen) L-elfar-real-step: L-elfar-real with the sensor correct for 150 jobs, then 0.25 low. Per-job success
over 10 chips x 1,000 jobs:
  | router | whole life | jobs 1-150 | jobs 151-200 | jobs 201-250 | jobs 251-300 | jobs 301-400 | jobs 401-1000 |
  |---|---|---|---|---|---|---|---|
  | ours | 35.6 % | 99.7 % | 97.0 % | 92.2 % | 79.8 % | 51.2 % | 3.5 % |
  | ours + self-calibration | 37.3 % | 99.7 % | 97.0 % | 92.4 % | 79.4 % | 56.0 % | 5.5 % |
  | ours + self-calibration, window 500 | 37.3 % | 99.7 % | 97.4 % | 93.0 % | 78.4 % | 53.2 % | 6.0 % |
  | health-aware A* | 17.8 % | 71.1 % | 54.6 % | 35.6 % | 24.0 % | 10.8 % | 0.6 % |
  | ours, sensor always correct (L-elfar-real) | 37.5 % | 99.7 % | 97.2 % | 92.6 % | 79.8 % | 55.2 % | 5.9 % |
  
  - ours + self-calibration minus ours, whole life: +1.7 [+1.2, +2.2], ahead on 10/10 chips
  - ours + self-calibration, window 500 minus ours, whole life: +1.7 [+1.4, +2.0], ahead on 10/10 chips
With a correct sensor the calibrated routers score 37.3 % (window 2,000) and 37.6 % (window 500), against 37.5 % for ours.

What this says
- On the realistic track a sudden fault costs ours 1.9 points over the life, and self-calibration recovers it to the
  correct-sensor level (37.3 % against 37.5 %), ahead on 10 of 10 chips, with no cost when the sensor is right. The
  fault costs less than on L-elfar (Exp 173, 4.3 points), as with a constant low sensor under these rules (Exp 224).
- Holm with the window-500 claim: 199 of 199, 310 of 310 in all.

Files: `medabench/tracks.py` (L-elfar-real-step), `medabench/tasks/L-elfar-real-step.json`,
`experiments/exp229_sudden_fault_real.py`, `results/stale_health/SUMMARY_sudden_fault_real.md`,
`results/benchmark/L-elfar-real-step/`, `results/benchmark/L-elfar-real/hv-calibrated-chip.*`.

## 2026-12-30 (2): self-calibration on the realistic bioassays (Experiment 228)

Tracks (frozen) A-pcr/-invitro/-protein-real-bm25: the 30 x 60 bioassays with Shiro et al.'s diagonal rule (Exp 193)
and the sensor 0.25 low. Chip life in runs before the first late run, 20 chips:
  | assay | ours, correct sensor | + calibration, correct | ours, 0.25 low | + calibration, 0.25 low | calibration gain, 0.25 low (runs, 95 % CI, chips ahead) | calibration gain, correct |
  |---|---|---|---|---|---|---|
  | pcr | 21.6 | 21.8 | 20.3 | 21.8 | +1.4 [+0.9, +2.0], 15/20 | +0.1 [-0.1, +0.5], 6/20 |
  | invitro | 6.0 | 6.0 | 5.9 | 6.0 | +0.1 [+0.0, +0.2], 2/20 | +0.0 [+0.0, +0.0], 0/20 |
  | protein | 3.0 | 3.0 | 3.0 | 3.0 | +0.0 [+0.0, +0.0], 0/20 | +0.0 [+0.0, +0.0], 0/20 |

What this says
- Under the realistic move rules the low sensor costs little on the bioassays: 1.3 runs on PCR and none to speak of on
  the in-vitro and protein assays, whose chips wear out within a few runs whatever the sensor says. Self-calibration
  gives PCR its correct-sensor chip life back (21.8 against 21.6 runs) and costs nothing elsewhere.
- Holm: only the PCR claim is added (the other two assays have no sensor cost to recover, so there is no claim to
  make); 198 of 198, 309 of 309 in all.

Files: `medabench/tracks.py` (A-*-real-bm25), `medabench/tasks/A-*-real-bm25.json`,
`experiments/exp228_assay_calibration_real.py`, `results/stale_health/SUMMARY_assay_calibration_real.md`,
`results/benchmark/A-*-real-bm25/`, `results/benchmark/A-*-30x60-ds/hv-calibrated-chip-w500-e8.*`,
`experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-30 (1): three droplets at a time over a realistic chip's life (Experiment 227)

Exp 168's replay (three droplets per job, 300 jobs, 10 chips) on L-elfar-real's chips (`EXP=227 K=3 TRACK=L-elfar-real`):
  | router | on-time jobs | jobs 1-100 | 101-200 | 201-300 | joint minus this (95 % CI over chips) | chips joint ahead |
  |---|---|---|---|---|---|---|
  | joint-on-time-fast | 60.7 % | 100.0 % | 77.9 % | 4.3 % |  | |
  | seq-hv-reshaping | 58.4 % | 99.0 % | 72.3 % | 3.9 % | +2.3 [+1.2, +3.7] | 9/10 |
  | seq-health-astar | 30.5 % | 80.2 % | 11.3 % | 0.0 % | +30.2 [+27.6, +32.7] | 10/10 |
On L-elfar (Exp 168): joint 42.7 %, sequential reshaping 37.9 % (+4.8 [+3.3, +6.0]), sequential health-aware A* 31.3 %.

What this says
- With three droplets joint planning pulls a little further ahead of sequential reshaping (+2.3 [+1.2, +3.7], 9 of
  10 chips, against +0.5 with two, Exp 226), but on the realistic 30 x 60 chip coordination still adds less than on
  30 x 30 (+4.8). Our single-droplet planning, run droplet by droplet, is again worth far more: +27.9 over
  health-aware A* run the same way (58.4 against 30.5 %).

Files: `results/multi_life/k3/L-elfar-real/`.

## 2026-12-29 (118): two droplets at a time over a chip's life on the realistic track (Experiment 226)

Exp 167's replay (two droplets per job between disjoint site pairs, deadline 2 x the larger least time, the chip
wearing after every attempt of either droplet, 500 jobs, 10 chips) on L-elfar-real's chips (30 x 60, Elfar wear and
move model, Shiro et al.'s diagonal rule; `EXP=226 TRACK=L-elfar-real`):
  | router | on-time jobs | jobs 1-100 | 101-200 | 201-300 | joint minus this (95 % CI over chips) | chips joint ahead |
  |---|---|---|---|---|---|---|
  | joint-on-time-fast | 54.5 % | 100.0 % | 99.0 % | 65.7 % |  | |
  | seq-hv-reshaping | 54.0 % | 100.0 % | 97.6 % | 63.9 % | +0.5 [+0.0, +1.0] | 7/10 |
  | seq-health-astar | 29.4 % | 94.0 % | 46.8 % | 6.3 % | +25.1 [+23.6, +26.6] | 10/10 |
On L-elfar (Exp 167): joint 39.5 %, sequential reshaping 38.0 % (+1.5 [+1.1, +1.9]), sequential health-aware A* 32.0 %.

What this says
- On the realistic chip, joint planning is barely ahead of running our single-droplet router droplet by droplet
  (+0.5 [+0.0, +1.0], 7 of 10 chips): with two droplets on a 30 x 60 chip they rarely get in each other's way, so
  coordination has little to add. Our router's own gain over health-aware A* run the same way is large (+24.6 by
  subtraction, 54.0 against 29.4 %), larger than on L-elfar (+6.0).
- So on the realistic chip the value is in the single-droplet planning, not the joint search; joint planning's lead
  shows on crowded or walled tasks (M-hard-r-real, Exp 222).

Files: `experiments/exp167_multi_life.py` (EXP override), `results/multi_life/L-elfar-real/`.

## 2026-12-29 (117): regression check of Experiments 220-225

Reran exps 220 and 222-225, the multi-droplet per-setting check, the Holm script, the frozen-task check and
`make_figures.py` from a clean tree: all exited without error and every stored output and PNG rebuilt byte for byte
(PDFs differ only in their creation date); all 197 frozen tracks still build the same tasks (2,030 fingerprints, 0
mismatches).

## 2026-12-29 (116): self-calibration against a router told the true sensor offset (Experiment 225)

New router hv-known-offset-p25: ours planning on the reading + 0.25, the true offset of the -bm25 tracks (an upper bound
for self-calibration there; not usable on a real chip). Per-job success over 10 chips x 1,000 jobs:
  | track | ours | ours + self-calibration | told the offset | correct sensor | calibrated minus told (95 % CI) |
  |---|---|---|---|---|---|
  | L-elfar-bm25 | 19.6 % | 27.8 % | 27.0 % | 27.1 % | +0.8 [+0.4, +1.3] |
  | L-elfar-30x60-bm25 | 23.5 % | 31.5 % | 31.4 % | 31.5 % | +0.0 [-0.4, +0.5] |
  | L-elfar-real-bm25 | 35.4 % | 37.5 % | 37.6 % | 37.5 % | -0.0 [-0.4, +0.4] |

What this says
- Self-calibration, which knows nothing about the fault, is as good as being told it: level with the told offset on
  the 30 x 60 and realistic tracks and +0.8 [+0.4, +1.3] above it on L-elfar. It cannot beat the truth by luck over 10
  chips; a likely reason, not tested, is that the bias is applied before the 3-bit rounding, so the best correction of
  the rounded reading is not exactly +0.25 and the estimate finds a slightly better one.
- So there is nothing left to gain from a better offset estimator on these tracks.

Files: `medabench/routers.py` (hv-known-offset-p25), `experiments/exp225_known_offset.py`,
`results/stale_health/SUMMARY_known_offset.md`, `results/benchmark/L-elfar*-bm25/hv-known-offset-p25.*`.

## 2026-12-29 (115): self-calibration on the realistic chip-life track (Experiment 224)

Track (frozen) L-elfar-real-bm25: L-elfar-real (30 x 60, Elfar wear and move model, Shiro et al.'s diagonal rule) with
the sensor 0.25 low. Per-job success over 10 chips x 1,000 jobs:
  | sensor | ours | ours + self-calibration (window 500) | calibrated minus ours (95 % CI, chips ahead) |
  |---|---|---|---|
  | correct | 37.5 % | 37.6 % | +0.1 [-0.6, +0.7], 6/10 |
  | 0.25 low | 35.4 % | 37.5 % | +2.2 [+1.4, +2.9], 10/10 |

What this says
- Self-calibration restores the correct-sensor level on the realistic track (37.5 % against 37.5 %), is ahead on all
  10 chips, and costs nothing with a correct sensor (+0.1). As under the diagonal rule alone (Exp 198), the low
  sensor costs less there (2.1 points) than on the frozen L-elfar (7.5).
- Holm with this claim: 197 of 197, 308 of 308 in all.

Files: `medabench/tracks.py` (L-elfar-real-bm25), `medabench/tasks/L-elfar-real-bm25.json`,
`experiments/exp224_calibration_real.py`, `results/stale_health/SUMMARY_calibration_real.md`, `results/benchmark/L-elfar-real*/`.

## 2026-12-29 (114): the Kundu et al. full text is still out of reach

Tried again to download Kundu et al., ACM TIST 2025 from its open-access copy; this session's network does not allow
that host, so the paper stays on `papers_needed.md` for Gokul to read (sections 3-5: is morphing chosen because of
electrode health?). It remains the main open risk to the health-aware reshaping novelty claim.

## 2026-12-29 (113): which realistic option makes the multi-droplet board easier (Experiment 223)

Tracks (frozen) M-hard-r-elfar-30x60-ds (only the diagonal rule) and M-hard-r-elfar-30x60-c2 (only the 2 x 2 walls).
Mean on time over all settings at the 2 x deadline:
  | track | joint planning | sequential reshaping | joint minus sequential |
  |---|---|---|---|
  | M-hard-r-elfar-30x60 (neither option) | 84.5 % | 66.8 % | +17.8 [+13.7, +22.0] |
  | M-hard-r-elfar-30x60-ds (diagonal rule only) | 92.5 % | 71.2 % | +21.3 [+17.5, +25.2] |
  | M-hard-r-elfar-30x60-c2 (2 x 2 walls only) | 92.5 % | 79.2 % | +13.2 [+9.7, +16.8] |
  | M-hard-r-real (both) | 98.3 % | 89.8 % | +8.5 [+5.8, +11.5] |

What this says
- Each option alone makes the board easier (joint planning 84.5 to 92.5 % either way), and together they bring it
  near the ceiling (98.3 %). Alone, the diagonal rule widens joint planning's lead (+21.3) and clustered walls narrow
  it (+13.2, as with one droplet on soft chips, Exp 212). The small lead on M-hard-r-real (+8.5) is the two together
  pushing every router towards the ceiling, not either option hurting joint planning. Why the diagonal rule makes
  tasks easier was not checked; a likely reason is that the deadline is set from the least time under the same rule,
  so it grows with it.

Files: `medabench/tracks.py` (M-hard-r-elfar-30x60-ds/-c2), `medabench/tasks/M-hard-r-elfar-30x60-*.json`,
`experiments/exp223_multi_real_parts.py`, `results/m_hard/SUMMARY_multi_real_parts.md`, `results/m_hard/*_parts_long.csv`,
`results/benchmark/M-hard-r-elfar-30x60-{ds,c2}/`.

## 2026-12-29 (112): several droplets with every realism option (Experiment 222)

Track (frozen) M-hard-r-real: M-hard-r-elfar-30x60 (frontier model, 30 x 60, 2 and 3 droplets, 50 tasks per setting)
with Shiro et al.'s diagonal rule and walls in 2 x 2 clusters. Mean on time over all settings at the 2 x deadline:
  | router | 30 x 60, Elfar model | + h + w diagonals, 2 x 2 walls |
  |---|---|---|
  | Joint planning (ours) | 84.5 % | 98.3 % |
  | Sequential reshaping (ours) | 66.8 % (-17.8 [-22.0, -13.7]) | 89.8 % (-8.5 [-11.5, -5.8]) |
  | Health-aware A* (sequential) | 35.5 % (-49.0 [-54.0, -43.8]) | 45.0 % (-53.2 [-58.2, -48.5]) |
  | Shiro 2022 (sequential) | 31.8 % (-52.8 [-57.8, -47.5]) | 74.2 % (-24.0 [-28.2, -20.0]) |
  
  Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.
Per setting (Exp 207 with this set): 24 comparisons, 20 ahead, 4 level, 0 behind; over the twelve multi-droplet sets
249 ahead, 15 level, 0 behind. Holm with the 3 claims: 196 of 196, 307 of 307 in all.

What this says
- Joint planning stays first with every realism option, but this board is easier: joint planning is on time 98.3 %
  (84.5 % without the diagonal rule and clusters), so its lead over sequential reshaping, the next best, shrinks to
  +8.5 [+5.8, +11.5] (from +17.8). Near the ceiling there is less to coordinate. Unlike the single-droplet realistic
  board (Exp 220), the options do not compound here. Which option makes the tasks easier was not checked.
- Shiro 2022 gains most from the realistic options (31.8 to 74.2 %) but stays 24 points behind.

Files: `medabench/tracks.py` (M-hard-r-real), `medabench/tasks/M-hard-r-real.json`, `experiments/exp222_multi_real.py`,
`results/m_hard/SUMMARY_multi_real.md`, `results/m_hard/M-hard-r*_real_long.csv`, `results/benchmark/M-hard-r-real/`,
`experiments/exp207_per_setting_multi.py`, `results/gain_by_level/SUMMARY_multi.md`, `experiments/exp177_holm_dec29.py`,
`results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (111): the realistic settings over a chip's life (Experiment 221)

Track (frozen) L-elfar-real: L-elfar-30x60 (Elfar wear and move model on the 30 x 60 chip) with Shiro et al.'s
diagonal rule; clusters do not apply (life tracks start with no faults). Per-job success over 10 chips x 1,000 jobs:
  | track | ours | health-aware A* | Shiro 2022 | ours minus the better of the two (95 % CI, chips ahead) |
  |---|---|---|---|---|
  | L-elfar | 27.1 % | 23.4 % | 21.7 % | +3.7 [+2.9, +4.5], 10/10 |
  | L-elfar-30x60 | 31.5 % | 22.9 % | 21.3 % | +8.6 [+7.4, +9.9], 10/10 |
  | L-elfar-ds | 32.0 % | 16.1 % | 25.2 % | +6.8 [+6.0, +7.7], 10/10 |
  | L-elfar-real | 37.5 % | 14.6 % | 27.4 % | +10.2 [+8.9, +11.3], 10/10 |
Holm with the 2 claims: 193 of 193, 304 of 304 in all.

What this says
- Over a chip's whole life the realistic settings also give the largest lead: +10.2 over Shiro 2022 (now second)
  and +22.9 over health-aware A*, against +3.7 on the frozen 30 x 30 chip; ours is ahead on all 10 chips. The same
  compounding as on the boards (Exp 220): the h + w rule sinks the time-blind router and the 30 x 60 shape
  lengthens routes.

Files: `medabench/tracks.py` (L-elfar-real), `medabench/tasks/L-elfar-real.json`, `experiments/exp220_realistic_board.py`,
`results/realistic/SUMMARY.md`, `results/benchmark/L-elfar-real/`, `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (110): the most realistic board (Experiment 220)

Tracks (frozen) V-soft-elfar-real and V-hard-elfar-real combine every realism option: the fabricated chip's 30 x 60
shape, Elfar et al.'s frontier move model and 3-bit sensor, Shiro et al.'s diagonal rule (h + w steps) and dead
electrodes in aligned 2 x 2 clusters (Elfar et al.'s fault model). Five planners, v1.0 scoring with each board's own
tiers; headline on time, with the boards that have one option at a time:
  | board | ours | Shiro 2022 | health-aware A* | A* | lead of ours |
  |---|---|---|---|---|---|
  | V-soft-elfar (30 x 30, frozen) | 46.4 % | 25.4 % | 37.2 % | 6.7 % | +9.2 [+6.8, +11.7] vs health-aware A* |
  | V-soft-elfar-real | 48.7 % | 12.7 % | 13.5 % | 1.0 % | +35.2 [+31.3, +39.0] vs health-aware A* |
  | V-hard-elfar (30 x 30, frozen) | 30.9 % | 19.5 % | 21.9 % | 7.1 % | +8.9 [+7.1, +10.7] vs health-aware A* |
  | V-hard-elfar-real | 50.2 % | 30.1 % | 11.4 % | 1.2 % | +20.0 [+18.2, +22.0] vs Shiro 2022 |
One-option-at-a-time rows (30 x 60, diagonal rule, clusters): `results/realistic/SUMMARY.md`. Per setting: 68
comparisons, 55 ahead, 13 level, 0 behind. Holm with the 8 claims: 191 of 191, 302 of 302 in all.

What this says
- On the most realistic board this benchmark can build, ours leads by more than on any single option: +35.2 on the
  soft chip and +20.0 on the walled chip, 2 to 4 times the frozen 30 x 30 lead. The options compound: the 30 x 60
  shape lengthens routes, the h + w rule punishes time-blind planning (health-aware A* falls to 11-14 %), and the
  frontier model punishes health-blind planning (Shiro 2022 13-30 %). Only a router that plans for health, speed
  and shape together keeps its level.

Files: `medabench/tracks.py` (V-*-elfar-real), `medabench/tasks/V-*-elfar-real.json`, `experiments/exp220_realistic_board.py`,
`results/realistic/`, `results/benchmark/V-*-elfar-real/`, `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (109): regression check of Experiments 207-219

Reran exps 207-210 and 212-219, the Holm script, the frozen-task check and `make_figures.py` from a clean tree: all
exited without error, every stored summary, long table and PNG rebuilt byte for byte (PDFs differ only in their
embedded creation date), and all 190 frozen tracks still build the same tasks (1,944 fingerprints, 0 mismatches).

## 2026-12-29 (108): ours told the true move model, on the wrong-model boards (Experiment 219)

New routers hv-known-mean-k07 / -k15: ours planning with p ** k on the mean-health model, the true model of the V-*-m07
/ -m15 boards (Exp 178). (A first try used hv-known-k07 / -k15 from Exp 179, which plan on the frontier model and so
are only valid on Elfar-model tracks; those runs were deleted before any result was kept.) Headline settings from
each board's five-planner results:
  | board | ours | ours, told the true model | best other | oracle minus ours | ours minus best other | oracle minus best other |
  |---|---|---|---|---|---|---|
  | V-soft-m07 | 45.1 % | 46.8 % | Health-aware A*: 36.6 % | +1.7 [+0.3, +3.0] | +8.6 [+6.2, +10.9] | +10.2 [+7.9, +12.6] |
  | V-soft-m15 | 47.2 % | 47.7 % | Health-aware A*: 41.6 % | +0.4 [-0.9, +1.8] | +5.7 [+3.6, +7.8] | +6.1 [+3.9, +8.4] |
  | V-hard-m07 | 42.3 % | 42.3 % | Shiro 2022: 41.1 % | +0.0 [-0.2, +0.2] | +1.1 [+0.5, +1.8] | +1.1 [+0.5, +1.8] |
  | V-hard-m15 | 31.7 % | 31.3 % | Shiro 2022: 24.9 % | -0.4 [-1.2, +0.4] | +6.7 [+5.3, +8.2] | +6.3 [+4.8, +7.9] |

What this says
- The wrong move model costs ours little: knowing the true one adds at most +1.7 points (steps easier than modelled,
  soft board) and nothing that holds elsewhere.
- The narrowest lead in limits.md (V-hard with steps easier than modelled, +1.1 over Shiro 2022) is a property of
  that board, not of the model error: told the true model, ours is still +1.1 ahead. With easy steps on walled
  chips the hard settings come down to whether a route exists, as at loose deadlines (limit 1).

Files: `medabench/routers.py` (hv-known-mean-k07/-k15), `experiments/exp219_known_model_boards.py`,
`results/stale_health/SUMMARY_known_model_boards.md`, `results/stale_health/V-*-m*_known_long.csv`,
`results/benchmark/V-*-m*/hv-known-mean-*`.

## 2026-12-29 (107): sensor-missed defects against an oracle that sees them (Experiment 218)

Track option `hidden_known` (default off): the same chips, tasks and hidden defects as V-*-elfar-h03, but the sensor
reads the defects as dead. Oracle tracks (frozen) V-soft-elfar-h03k and V-hard-elfar-h03k. Headline settings of the
board without defects (Exp 159's rule):
  | board | router | no defects | defects missed | defects seen (oracle) | cost of missing them (seen minus missed) |
  |---|---|---|---|---|---|
  | V-soft-elfar | Health- and velocity-aware reshaping (ours) | 46.4 % | 38.9 % | 42.8 % | +3.9 [+2.2, +5.6] |
  | V-soft-elfar | Health-aware A* | 37.2 % | 29.0 % | 32.3 % | +3.3 [+1.8, +5.0] |
  | V-soft-elfar | Shiro 2022 | 25.4 % | 20.7 % | 20.7 % | +0.0 [+0.0, +0.0] |
  | V-hard-elfar | Health- and velocity-aware reshaping (ours) | 30.9 % | 25.0 % | 25.5 % | +0.5 [-0.5, +1.5] |
  | V-hard-elfar | Health-aware A* | 21.9 % | 18.7 % | 18.7 % | +0.0 [-0.7, +0.7] |
  | V-hard-elfar | Shiro 2022 | 19.5 % | 16.2 % | 16.2 % | +0.0 [+0.0, +0.0] |

What this says
- Most of what missed defects cost is the defects themselves, not the router's ignorance of them. Seeing them would
  give ours back 3.9 of the 7.5 points lost on the soft board and 0.5 (not significant) of 5.9 on the walled one;
  the rest is lost however well a router knows the chip.
- So the headroom for any defect-detection method (failure-aware marking, a per-electrode defect belief) is at most
  about 4 points on soft chips and about none on walled ones, which is why those methods added nothing that holds
  (Exps 159, 160). Shiro 2022 ignores health, so knowing the defects changes nothing for it.

Files: `medabench/tracks.py` (hidden_known, V-*-elfar-h03k), `medabench/tasks/V-*-elfar-h03k.json`,
`experiments/exp218_hidden_oracle.py`, `results/stale_health/SUMMARY_hidden_oracle.md`, `results/stale_health/*_orc_long.csv`,
`results/benchmark/V-*-elfar-h03k/`.

## 2026-12-29 (106): the on-time optimum with clustered faults (Experiment 217)

The deadline-aware DP (the on-time optimum for a known chip, Exp 56) scored with the benchmark's dice on V-soft-c2,
V-soft-c4 and V-soft-elfar-c4 (scattered boards: stored runs); headline settings from each set's five-planner
results:
  | board | faults | optimum | ours | health-aware A* | ours / optimum | ours' share of the headroom over health-aware A* |
  |---|---|---|---|---|---|---|
  | V-soft | scattered | 48.7 % | 47.1 % | 37.6 % | 97 % | 86 % |
  | V-soft | 2 x 2 | 51.1 % | 49.3 % | 43.0 % | 97 % | 78 % |
  | V-soft | 4 x 4 | 41.9 % | 40.9 % | 38.2 % | 98 % | 73 % |
  | V-soft-elfar | scattered | 47.6 % | 46.4 % | 37.2 % | 98 % | 89 % |
  | V-soft-elfar | 4 x 4 | 45.2 % | 43.6 % | 40.0 % | 96 % | 68 % |

What this says
- The narrowing on clustered soft chips (Exp 212) is a ceiling, not a gap ours leaves open: with 4 x 4 clusters ours
  still reaches 96-98 % of the optimum, and the whole room above health-aware A* is only 3.7 points (V-soft) and 5.2
  (V-soft-elfar). Ours takes 68-73 % of that room, against 86-89 % with scattered faults; the 1-2 points it leaves are
  the only gain any router could add there.

Files: `experiments/exp217_optimum_clusters.py`, `results/clusters/SUMMARY_optimum.md`, `results/clusters/*_opt*_long.csv`,
`results/benchmark/V-soft*-c*/deadline-dp.*`.

## 2026-12-29 (105): the loose-deadline limit on walled chips has no headroom

Noted in `limits.md` from Exp 59's stored exact computation: on V-hard at a 2 x deadline the deadline-aware optimum
is 34.6 % on the headline levels, ours is 34.6 %, and Shiro 2022 is 0.3 points below. The level result there (limit
1) is a ceiling every shape-changing router reaches, not ground ours leaves to others.

## 2026-12-29 (104): is the small-chip limit only about route length? (Experiment 216)

V-soft and V-hard at sides 20 to 90 (Exp 143's tracks), headline settings of each size, ours minus the reference
(health-aware A* on V-soft, Shiro 2022 on V-hard), on time at the v1.0 deadline, by band of the task's least time T
(bands with fewer than 30 tasks left out):
  | board | side | T 1-30 | T 31-60 | T 61-100 | T > 100 | all |
  |---|---|---|---|---|---|---|
  | V-soft | 20 | +2.5 [+0.4, +4.7] (n=515) | +6.0 [+3.6, +8.3] (n=685) | (0 tasks) | (0 tasks) | +4.5 [+2.9, +6.2] (n=1200) |
  | V-soft | 30 | +5.8 [+1.3, +11.0] (n=155) | +10.2 [+6.7, +13.7] (n=511) | +10.7 [+6.4, +15.4] (n=234) | (0 tasks) | +9.6 [+7.2, +12.1] (n=900) |
  | V-soft | 45 | +2.5 [-2.5, +8.9] (n=79) | +9.4 [+5.4, +13.4] (n=276) | +11.5 [+7.4, +15.6] (n=391) | +14.9 [+9.1, +20.8] (n=154) | +10.7 [+8.3, +13.1] (n=900) |
  | V-soft | 60 | (23 tasks) | +5.1 [+0.0, +10.9] (n=138) | +11.0 [+5.8, +16.8] (n=191) | +11.3 [+6.9, +16.1] (n=248) | +9.3 [+6.5, +12.2] (n=600) |
  | V-soft | 90 | (13 tasks) | (24 tasks) | +11.5 [+3.3, +21.3] (n=61) | +20.8 [+14.4, +27.2] (n=202) | +16.7 [+12.0, +21.7] (n=300) |
  | V-hard | 20 | +1.4 [+0.4, +2.3] (n=1152) | +4.9 [+3.1, +6.9] (n=829) | +5.7 [+1.9, +10.4] (n=106) | (13 tasks) | +3.0 [+2.0, +3.9] (n=2100) |
  | V-hard | 30 | +0.1 [-0.4, +0.7] (n=726) | +3.5 [+1.4, +5.8] (n=573) | +11.9 [+8.3, +15.4] (n=421) | +1.2 [-5.0, +7.5] (n=80) | +4.0 [+2.9, +5.2] (n=1800) |
  | V-hard | 45 | +0.7 [-0.2, +1.9] (n=414) | +7.7 [+4.3, +10.8] (n=324) | +13.3 [+9.5, +17.4] (n=391) | +13.5 [+9.7, +17.5] (n=371) | +8.7 [+7.0, +10.3] (n=1500) |
  | V-hard | 60 | +0.5 [-0.5, +1.6] (n=385) | +8.6 [+3.7, +13.9] (n=187) | +7.0 [+2.7, +11.4] (n=298) | +13.3 [+10.3, +16.4] (n=630) | +8.2 [+6.5, +9.9] (n=1500) |
  | V-hard | 90 | +0.0 [-2.0, +2.0] (n=151) | +6.2 [+0.0, +13.8] (n=65) | +12.2 [+6.8, +18.2] (n=148) | +17.2 [+14.4, +20.0] (n=836) | +13.8 [+11.7, +15.8] (n=1200) |

What this says
- Mostly yes. At every size the lead is small on the shortest routes (T up to 30: +0.0 to +2.5 on V-hard, +2.5 to
  +5.8 on V-soft) and grows with T, and a 20 x 20 chip has almost no task with T above 60. On V-hard, tasks of the
  same length gain about as much on 20 x 20 as on larger chips (T 31-60: +4.9 against +3.5 to +8.6).
- On V-soft part of it is the chip itself: at T 31-60 ours gains +6.0 [+3.6, +8.3] on 20 x 20 against +10.2 [+6.7,
  +13.7] on 30 x 30, with intervals that barely overlap. Not checked why; a small soft chip offers fewer ways round
  a worn patch.

Files: `experiments/exp216_size_vs_length.py`, `results/chip_size/SUMMARY_size_vs_length.md`, `results/chip_size/V-*_size_long.csv`.

## 2026-12-29 (103): the tight-deadline lead on the walled Elfar board with five dice (Experiment 215)

Exp 181 found ours only +3.3 [-0.3, +7.3] over health-aware A* on V-hard-elfar at a 1.25 T deadline, from one headline
setting and one run of the executor's random numbers. Dice 3 and 4 added for ours, health-aware A* and Shiro 2022 (dice
0-2 were stored); tiers at each deadline from die 0's five-planner results; per-task on-time rate averaged over the
dice; paired task bootstrap:
  | deadline | headline levels | dice | ours | health-aware A* | Shiro 2022 | ours minus health-aware A* | ours minus Shiro 2022 |
  |---|---|---|---|---|---|---|---|
  | 1.25 T | b0.02 | 1 | 14.3 % | 11.0 % | 7.3 % | +3.3 [-0.3, +7.3] | +7.0 [+3.3, +10.7] |
  | 1.25 T | b0.02 | 5 | 12.3 % | 8.7 % | 7.2 % | +3.5 [+2.0, +5.2] | +5.1 [+3.5, +6.5] |
  | 1.5 T | b0.02, b0.04, b0.06, b0.08, b0.10 | 1 | 30.9 % | 21.9 % | 19.5 % | +8.9 [+7.1, +10.7] | +11.4 [+9.3, +13.3] |
  | 1.5 T | b0.02, b0.04, b0.06, b0.08, b0.10 | 5 | 30.1 % | 21.1 % | 19.2 % | +8.9 [+7.9, +10.0] | +10.9 [+9.8, +11.9] |

What this says
- The tight-deadline lead is real but small: with five dice it is +3.5 [+2.0, +5.2] over health-aware A* and +5.1
  [+3.5, +6.5] over Shiro 2022, both clear of zero. The interval that crossed zero came from the executor's luck on
  one setting of 300 tasks, not from ours being level. At the v1.0 deadline five dice give the same lead as one
  (+8.9) with an interval half as wide.

Files: `experiments/exp215_tight_deadline_dice.py`, `results/deadline_sensitivity/SUMMARY_tight_dice.md`,
`results/deadline_sensitivity/V-hard-elfar_five_long.csv`, `results/benchmark/V-hard-elfar/*.die3.*`, `*.die4.*`.

## 2026-12-29 (102): every known limit in one place

New `docs/research/limits.md` collects every limit found so far, each with its numbers and experiment: where the
lead is small or zero (loose deadlines on walled mean-health chips, clustered faults on soft chips, a tight deadline
on the walled Elfar board, steps easier than modelled, small chips), what no router here handles (sensor-missed
defects; a low-reading sensor without self-calibration), and the limits of the evidence (simulation only, wear
constants from PCB DMFBs, baseline fidelity, move-model choices, coordination headroom). Every number is copied
from the findings and the summaries they cite; nothing was rescored.

## 2026-12-29 (101): every frozen track still builds the same tasks

`experiments/check_frozen_tasks.py` rebuilds the first and last task of every level (or chip) of every frozen track
and compares its fingerprint with `medabench/tasks/*.json`. After today's simulator options (width, diagonal and
reshape rules in single and multi-droplet tasks, sensor faults, fault clusters): 1,910 fingerprints over all 188
frozen tracks, 0 mismatches. The options are all off by default, and this confirms that no earlier track changed.

## 2026-12-29 (100): several droplets with walls in 2 x 2 clusters (Experiment 214)

The walled multi-droplet task builder now takes the `cluster` option (default 1; frozen tracks unchanged, tests pass).
Track M-hard-r-c2 (frozen): M-hard-r with walls of the same density in aligned 2 x 2 blocks. Mean on time over all
settings at the 2 x deadline:
  | router | scattered (frozen) | 2 x 2 clusters |
  |---|---|---|
  | Joint planning (ours) | 93.8 % | 97.5 % |
  | Sequential reshaping (ours) | 68.6 % (-25.1 [-28.0, -22.2]) | 73.5 % (-24.0 [-26.9, -21.1]) |
  | Shiro 2022 (sequential) | 66.6 % (-27.1 [-30.1, -24.1]) | 73.9 % (-23.6 [-26.6, -20.6]) |
  | Health-aware A* (sequential) | 48.9 % (-44.9 [-48.1, -41.6]) | 69.5 % (-28.0 [-31.0, -25.0]) |
  
  Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.

What this says
- Joint planning keeps a lead of about 24 points over every sequential router with clustered walls (+24.0 over
  sequential reshaping, against +25.1 scattered). Clustering helps health-aware A* most (48.9 to 69.5 %), as with
  one droplet on soft chips, but it stays 28 points behind joint planning.
- Per setting (Exp 207 with this set): ahead in all 24 comparisons; over the eleven multi-droplet sets, 229 ahead,
  11 level, 0 behind. Holm with these 3 claims: 183 of 183, 294 of 294 in all.

Files: `medabench/tracks.py` (cluster for walled multi tasks, M-hard-r-c2), `medabench/tasks/M-hard-r-c2.json`,
`experiments/exp214_multi_c2.py`, `results/m_hard/SUMMARY_multi_c2.md`, `results/m_hard/M-hard-r*_c2_long.csv`,
`results/benchmark/M-hard-r-c2/`, `experiments/exp207_per_setting_multi.py`, `results/gain_by_level/SUMMARY_multi.md`,
`experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (99): the robustness figure now shows fault clusters

`figures/fig_robustness.*` gains two groups, "faults in clusters" under the mean-health and the Elfar move model,
with the lead of ours over the next best router at 2 x 2 and 4 x 4 clusters (Exp 212), read from
`results/clusters/SUMMARY_size.md`. Also corrected the docstring of `experiments/exp209_multi_ds.py`, which named the
wrong chip size and task count (M-hard-r is 30 x 30 with 100 tasks per setting; the results were not affected).

Files: `experiments/make_figures.py`, `figures/fig_robustness.png`, `figures/fig_robustness.pdf`, `experiments/exp209_multi_ds.py`.

## 2026-12-29 (98): why the soft-chip lead narrows with clustered faults (Experiment 213)

Exp 35's eight corners (the three ablation routers added) on the four 4 x 4-cluster boards, tiers from Exp 212's
five-planner results. Main effects (points, 95 % paired bootstrap CI), with the scattered boards (Exp 35) in brackets:
  | board | health | speed | shape |
  |---|---|---|---|
  | V-soft-c4 | +23.6 [+21.5, +25.7] (+15.8) | +3.1 [+2.2, +4.0] (+8.3) | +1.0 [+0.5, +1.5] (+2.3) |
  | V-hard-c4 | +14.7 [+13.4, +15.9] (+6.0) | +11.9 [+10.9, +13.0] (+5.8) | +3.8 [+3.2, +4.3] (+9.6) |
  | V-soft-elfar-c4 | +27.5 [+25.4, +29.6] (+26.3) | +4.3 [+3.5, +5.1] (+10.2) | +1.6 [+1.1, +2.1] (+3.8) |
  | V-hard-elfar-c4 | +21.9 [+20.4, +23.4] (+13.4) | +9.5 [+8.6, +10.4] (+5.5) | +4.2 [+3.5, +4.8] (+5.1) |
Corner tables and interactions: `results/ablation/SUMMARY_c4.md`.

What this says
- With large clusters on a soft chip, nearly all of the gain is from reading health (+23.6), and speed and shape add
  little (+3.1, +1.0). Health-aware A* already reads health, and the part of our lead over it that comes from speed
  and shape is what shrinks. That accounts for Exp 212's narrowing (+9.6 to +2.7). A likely reason, not tested: the
  faults are few, large and easy to route around once seen, so how fast or in which shape the droplet goes round
  them matters less.
- On the walled boards clustering moves the gain from shape to speed (V-hard: shape +9.6 to +3.8, speed +5.8 to
  +11.9). Every part still helps on every board (all twelve effects clear of zero).

Files: `experiments/exp213_ablation_c4.py`, `results/ablation/SUMMARY_c4.md`, `results/ablation/V-*-c4_abl_long.csv`,
`results/benchmark/V-*-c4/abl-*.*`.

## 2026-12-29 (97): the lead against fault cluster size (Experiment 212)

Tracks (frozen) V-soft-c4, V-hard-c4, V-soft-elfar-c4 and V-hard-elfar-c4: dead electrodes in aligned 4 x 4 blocks of
the same density. Five planners; v1.0 scoring with each set's own tiers; lead of ours over the best other planner:
  | board | scattered (frozen) | 2 x 2 clusters | 4 x 4 clusters |
  |---|---|---|---|
  | V-soft | +9.6 [+7.2, +11.9] | +6.3 [+4.2, +8.4] | +2.7 [+1.6, +3.8] |
  | V-hard (vs Shiro 2022) | +4.0 [+2.8, +5.2] | +7.1 [+5.9, +8.2] | +9.3 [+8.0, +10.6] |
  | V-soft-elfar | +9.2 [+6.8, +11.7] | +5.9 [+3.6, +8.2] | +3.6 [+2.2, +5.1] |
  | V-hard-elfar | +8.9 [+7.1, +10.7] | +6.5 [+5.1, +8.1] | +9.4 [+7.8, +11.0] |
(best other: health-aware A* except where named.) Ours and the best other at 4 x 4: V-soft 40.9 against 38.2 %,
V-hard 75.8 against 66.5 %, V-soft-elfar 43.6 against 40.0 %, V-hard-elfar 44.1 against 34.7 %. Per setting at 4 x 4:
136 comparisons, 118 ahead, 18 level, 0 behind. Holm with the 16 claims: 180 of 180, 291 of 291 in all.

What this says
- Ours is first at every cluster size, but on the soft chips (dead electrodes crossable) the lead over health-aware
  A* falls steadily as faults clump (+9.6, +6.3, +2.7). On the walled chips it grows (+4.0, +7.1, +9.3 against
  Shiro 2022 on the mean-health board). A soft chip whose faults come in large blocks is the setting where ours
  gains least; worth stating as a limit in the paper. The cause was not checked.

Files: `medabench/tracks.py` (V-*-c4), `medabench/tasks/V-*-c4.json`, `experiments/exp212_cluster_size.py`,
`results/clusters/SUMMARY_size.md`, `results/clusters/SUMMARY_per_setting_c4.md`, `results/benchmark/V-*-c4/`,
`experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (96): 2 x 2 fault clusters on the 30 x 60 chip (Experiment 211)

Tracks (frozen) V-soft-30x60-c2, V-hard-30x60-c2, V-soft-elfar-30x60-c2 and V-hard-elfar-30x60-c2, scored and
reported with Exp 210 (`experiments/exp210_clusters.py` now covers both chip shapes):
  | board | ours, scattered -> clusters | lead, scattered | lead, 2 x 2 clusters |
  |---|---|---|---|
  | V-soft-30x60 | 43.3 -> 51.9 % | +12.7 [+10.3, +15.1] vs health-aware A* | +9.3 [+6.9, +11.8] vs health-aware A* |
  | V-hard-30x60 | 57.5 -> 62.0 % | +8.4 [+6.8, +10.1] vs Shiro 2022 | +10.5 [+9.2, +11.9] vs Shiro 2022 |
  | V-soft-elfar-30x60 | 48.0 -> 52.8 % | +21.3 [+15.7, +27.0] vs health-aware A* | +13.0 [+10.3, +15.7] vs health-aware A* |
  | V-hard-elfar-30x60 | 26.1 -> 34.2 % | +11.3 [+9.5, +13.2] vs health-aware A* | +15.0 [+13.1, +16.8] vs health-aware A* |
Router order unchanged on three boards (tau 1.00); on V-hard-elfar-30x60 only Keszocze 2017 and A* swap, tied at
4.0 % (tau 0.80). Per setting: with the four 30 x 30 boards, 272 comparisons, 213 ahead, 59 level, 0 behind (worst
-0.3 [-1.0, +0.0], one task at 70 % on V-soft-30x60-c2). Holm with these 16 claims: 164 of 164, 275 of 275 in all.

What this says
- The clustered-fault result holds on the real chip's shape too: ours first everywhere, with the same pattern as on
  30 x 30 (the lead narrows on soft boards and widens on walled ones).
- The chip-life tracks have no faults at the start (only wear), so clustering does not apply to them.

Files: `medabench/tracks.py` (V-*-30x60-c2), `medabench/tasks/V-*-30x60-c2.json`, `experiments/exp210_clusters.py`,
`results/clusters/`, `results/benchmark/V-*-30x60-c2/`, `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (95): dead electrodes in 2 x 2 clusters (Experiment 210)

Track option `cluster` (default 1, so every frozen track is unchanged): dead electrodes come in aligned c x c blocks of
the same density, drawn from their own random numbers so that starts, goals and wear are those of the base track.
Elfar et al. use uniform and 2 x 2-clustered faults (TCAD 2022 Sec. VII; `docs/research/realism.md`). Tracks (frozen)
V-soft-c2, V-hard-c2, V-soft-elfar-c2, V-hard-elfar-c2; five planners; v1.0 scoring with each set's own tiers:
  | board | ours | next best | lead, scattered (frozen) | lead, 2 x 2 clusters | router order |
  |---|---|---|---|---|---|
  | V-soft | 47.1 -> 49.3 % | health-aware A* 37.6 -> 43.0 % | +9.6 [+7.2, +11.9] | +6.3 [+4.2, +8.4] | same (tau 1.00) |
  | V-hard | 52.1 -> 63.3 % | Shiro 2022 48.1 -> 56.2 % | +4.0 [+2.8, +5.2] | +7.1 [+5.9, +8.2] | same |
  | V-soft-elfar | 46.4 -> 47.9 % | health-aware A* 37.2 -> 42.0 % | +9.2 [+6.8, +11.7] | +5.9 [+3.6, +8.2] | same |
  | V-hard-elfar | 30.9 -> 34.8 % | health-aware A* 21.9 -> 28.3 % | +8.9 [+7.1, +10.7] | +6.5 [+5.1, +8.1] | same |
Per setting (Exp 205's check): 136 comparisons, 106 ahead, 30 level, 0 behind. Holm (Exp 177) with the 16 claims of
this experiment: 148 of 148, and 259 of 259 in all.

What this says
- With clustered faults the router order is unchanged on all four boards and ours stays first with a clear lead.
- At the same density, clusters make every board easier for nearly every router, and most for health-aware A*: on
  the soft boards its gap to ours shrinks by about 3 points. On the walled mean-health board the lead grows instead
  (+4.0 to +7.1), with Shiro 2022 still second. Why the two board types move in opposite directions was not checked.

Files: `medabench/tracks.py` (cluster, V-*-c2), `medabench/tasks/V-*-c2.json`, `experiments/exp210_clusters.py`,
`results/clusters/`, `results/benchmark/V-*-c2/`, `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (94): several droplets under Shiro et al.'s diagonal rule (Experiment 209)

The multi-droplet executor (`medabench/multi.py`) and task builder now honour the chip's diagonal and reshape rules
(the flags are off by default, so every frozen multi-droplet track and its fingerprints are unchanged; tests pass).
Track M-hard-r-ds (frozen): M-hard-r with a diagonal move taking h + w steps; the same tasks (routability does not
depend on the rule), with ideal times recomputed under it. Mean on time over all settings at the 2 x deadline:
  | router | max(h, w) (frozen) | h + w |
  |---|---|---|
  | Joint planning (ours) | 93.8 % | 95.4 % |
  | Sequential reshaping (ours) | 68.6 % (-25.1 [-28.0, -22.2]) | 71.6 % (-23.8 [-26.6, -20.9]) |
  | Shiro 2022 (sequential) | 66.6 % (-27.1 [-30.1, -24.1]) | 69.1 % (-26.2 [-29.2, -23.2]) |
  | Health-aware A* (sequential) | 48.9 % (-44.9 [-48.1, -41.6]) | 32.8 % (-62.6 [-65.9, -59.4]) |
  
  Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.

What this says
- Joint planning keeps its lead over every sequential router under Shiro et al.'s rule (+23.8 over sequential
  reshaping, against +25.1 with the benchmark's rule). Health-aware A*, which ignores move time, falls furthest, as
  with one droplet (Exp 190).
- Per setting (Exp 207 rerun with this set): joint planning is ahead in all 24 comparisons; over the ten
  multi-droplet sets, 205 ahead, 11 level, 0 behind. Holm (Exp 177) with these 3 claims: 132 of 132, and 243 of 243
  in all.

Files: `medabench/multi.py`, `medabench/tracks.py` (M-hard-r-ds), `medabench/tasks/M-hard-r-ds.json`,
`experiments/exp209_multi_ds.py`, `results/m_hard/SUMMARY_multi_ds.md`, `results/m_hard/M-hard-r*_ds_long.csv`,
`results/benchmark/M-hard-r-ds/`, `experiments/exp207_per_setting_multi.py`, `results/gain_by_level/SUMMARY_multi.md`,
`experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (93): a figure of on time against blockage level (figure 10)

`figures/fig_blockage.*`: on time (deadline ceil(1.5 T)) against the share of dead electrodes on the four frozen
30 x 30 boards, for ours, health-aware A*, Shiro 2022 and A*, with each board's headline (medium + hard) levels
shaded; read from results/published_v1, nothing rescored. Keszocze 2017 and the rebuilt Elfar 2023 stay in the
board tables to keep the figure to four colours. The figure shows what Exps 206 and 208 test: ours is never
below another curve by more than 0.3 points (one task in 300, V-hard-elfar at 20 %), the gap is widest at the medium
levels, and the curves meet at the easiest and the stress levels.

Files: `experiments/make_figures.py` (fig_blockage), `figures/fig_blockage.png`, `figures/fig_blockage.pdf`.

## 2026-12-29 (92): the per-setting check at other deadlines (Experiment 208)

Exp 205's check on the frozen 30 x 30 boards and the four 30 x 60 boards (68 settings, 340 comparisons with the five
or six planners) at deadlines of 1.25, 2 and 3 times the ideal time, 95 % paired bootstrap CI per setting, no
correction:
  | deadline | pairs ahead (CI > 0) | level | behind (CI < 0) | worst pair |
  |---|---|---|---|---|
  | 1.25 T | 184 | 156 | 0 | -0.3 points (one task in 300), three pairs, every CI reaching 0 or above |
  | 2 T | 235 | 105 | 0 | no pair below 0.0 |
  | 3 T | 213 | 127 | 0 | no pair below 0.0 |
Per-board tables: `results/gain_by_level/SUMMARY_slack{125,2,3}.md`.

What this says
- At every deadline tested, ours is never behind any published planner on any single setting of the frozen or the
  30 x 60 boards. With Exps 205-207, that is 0 behind in 1,994 per-setting comparisons. More settings are level at
  tight deadlines (no one is on time at the hard levels) and at loose ones (everyone who can reach the goal is).

Files: `experiments/exp208_per_setting_slack.py`, `results/gain_by_level/SUMMARY_slack*.md`.

## 2026-12-29 (91): the per-setting check with several droplets (Experiment 207)

Joint planning (ours) against the three sequential routers (health-aware A*, Shiro 2022 and our single-droplet
router, each run droplet by droplet) on every setting (2 or 3 droplets x wall level) of nine stored multi-droplet
sets, on time at the 2 x deadline, 95 % paired bootstrap CI over that setting's tasks, no correction:
  | board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
  |---|---|---|---|---|---|
  | M-hard | 8 | 24 | 0 | 0 | k2_b0.08 (medium) vs Sequential reshaping (ours): +9.0 [+4.0, +15.0] |
  | M-hard-r | 8 | 24 | 0 | 0 | k2_b0.02 (easy) vs Sequential reshaping (ours): +11.0 [+5.0, +18.0] |
  | M-hard-r2 | 4 | 12 | 0 | 0 | k2_b0.10 (easy) vs Sequential reshaping (ours): +22.0 [+13.0, +31.0] |
  | M-hard-r-s60 | 4 | 12 | 0 | 0 | k2_b0.06 (easy) vs Shiro 2022 (sequential): +12.0 [+4.0, +22.0] |
  | M-hard-r-m07 | 8 | 24 | 0 | 0 | k2_b0.02 (easy) vs Shiro 2022 (sequential): +8.0 [+3.0, +13.0] |
  | M-hard-r-m15 | 8 | 23 | 1 | 0 | k2_b0.02 (medium) vs Sequential reshaping (ours): +8.0 [+0.0, +16.0] |
  | M-hard-r-30x60 | 8 | 20 | 4 | 0 | k2_b0.02 (easy) vs Sequential reshaping (ours): +4.0 [+0.0, +10.0] |
  | M-hard-r-elfar-30x60 | 8 | 22 | 2 | 0 | k2_b0.02 (easy) vs Sequential reshaping (ours): +8.0 [+2.0, +16.0] |
  | M-hard-r-30x60-alt1 | 8 | 20 | 4 | 0 | k2_b0.02 (easy) vs Sequential reshaping (ours): +2.0 [+0.0, +6.0] |
All sets: 181 (setting, router) pairs ahead, 11 level, 0 behind.

What this says
- Joint planning is never behind a sequential router on any multi-droplet setting (64 settings, 192 comparisons),
  on 30 x 30, 60 x 60 and 30 x 60, under both move models, with a wrong move model and on fresh task sets. The
  smallest gain anywhere is +2.0 [+0.0, +6.0] on the easiest 30 x 60 setting, where nearly every router is on time.

Files: `experiments/exp207_per_setting_multi.py`, `experiments/exp205_per_setting_30x60.py` (takes the router, deadline
and comparison set), `results/gain_by_level/SUMMARY_multi.md`.

## 2026-12-29 (90): regression check of the analysis scripts added since Experiment 195

Reran exps 196-200 and 202-206, the Holm script (Exp 177) and `make_figures.py` from a clean tree: every script
exited without error, every stored summary, long table and PNG figure rebuilt byte for byte, and the PDF figures
differ only in their embedded creation date (left as committed). Exp 201 measures time and is machine-dependent, so
it was not part of the check.

## 2026-12-29 (89): the per-setting check on the frozen 30 x 30 boards (Experiment 206)

Exp 205's check on the frozen benchmark boards (results/published_v1; all six single-droplet planners, the rebuilt
Elfar 2023 included) and Exp 41's fresh task sets (five planners there): ours minus each other planner on every
blockage level, 95 % paired bootstrap CI over that level's tasks, no multiple-testing correction:
  | board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
  |---|---|---|---|---|---|
  | V-soft | 9 | 33 | 21 | 0 | b0.70 (stress) vs Health-aware A*: +0.0 [+0.0, +0.0] |
  | V-hard | 8 | 40 | 8 | 0 | b0.15 (excluded) vs Shiro 2022: +0.0 [-1.0, +1.0] |
  | V-soft-elfar | 9 | 28 | 26 | 0 | b0.60 (stress) vs A*: +0.0 [+0.0, +0.0] |
  | V-hard-elfar | 8 | 40 | 8 | 0 | b0.20 (excluded) vs Health-aware A*: -0.3 [-1.7, +0.7] |
  | V-soft-alt1 | 9 | 26 | 19 | 0 | b0.60 (stress) vs Health-aware A*: +0.0 [-1.7, +1.7] |
  | V-soft-alt2 | 9 | 29 | 16 | 0 | b0.80 (stress) vs A*: +0.0 [+0.0, +0.0] |
  | V-hard-alt1 | 8 | 31 | 9 | 0 | b0.20 (excluded) vs Keszocze 2017: +0.0 [+0.0, +0.0] |
  | V-hard-alt2 | 8 | 33 | 7 | 0 | b0.20 (excluded) vs Keszocze 2017: +0.3 [+0.0, +1.0] |
All boards: 260 (level, planner) pairs ahead, 114 level, 0 behind.

What this says
- On the benchmark as frozen, too, ours is never behind any published planner on any single setting (68 settings,
  374 comparisons, every tier). With Exp 205 that is 782 comparisons over 170 settings and none behind.

Files: `experiments/exp206_per_setting_30x30.py`, `experiments/exp205_per_setting_30x60.py` (now takes the file list),
`results/gain_by_level/SUMMARY_30x30.md`.

## 2026-12-29 (88): is ours ever behind on a single setting of the 30 x 60 boards? (Experiment 205)

Every blockage level of the four 30 x 60 boards (Exp 182), the four boards with Shiro et al.'s diagonal rule (Exp 190)
and the four fresh 30 x 60 task sets (Exp 203), all tiers including easy, stress and excluded: ours minus each
other planner, on time at the v1.0 deadline, 95 % paired bootstrap CI over that level's tasks (not corrected for
multiple testing, which only makes "behind" easier to find):
  | board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |
  |---|---|---|---|---|---|
  | V-soft-30x60 | 9 | 20 | 16 | 0 | b0.60 (stress) vs Health-aware A*: +0.0 [-1.0, +1.0] |
  | V-hard-30x60 | 8 | 22 | 10 | 0 | b0.15 (excluded) vs Health-aware A*: +0.0 [-1.0, +1.0] |
  | V-soft-elfar-30x60 | 9 | 18 | 18 | 0 | b0.60 (stress) vs Health-aware A*: +0.0 [+0.0, +0.0] |
  | V-hard-elfar-30x60 | 8 | 24 | 8 | 0 | b0.15 (excluded) vs Health-aware A*: +0.0 [-1.0, +1.0] |
  | V-soft-ds | 9 | 19 | 17 | 0 | b0.10 (easy) vs Shiro 2022: +0.0 [+0.0, +0.0] |
  | V-hard-ds | 8 | 27 | 5 | 0 | b0.20 (excluded) vs Shiro 2022: +0.0 [+0.0, +0.0] |
  | V-soft-elfar-ds | 9 | 20 | 16 | 0 | b0.70 (stress) vs A*: +0.0 [+0.0, +0.0] |
  | V-hard-elfar-ds | 8 | 27 | 5 | 0 | b0.15 (excluded) vs Shiro 2022: +0.0 [-1.7, +2.0] |
  | V-soft-30x60-alt1 | 9 | 21 | 15 | 0 | b0.10 (easy) vs Health-aware A*: +0.0 [+0.0, +0.0] |
  | V-hard-30x60-alt1 | 8 | 25 | 7 | 0 | b0.15 (excluded) vs Shiro 2022: +0.0 [+0.0, +0.0] |
  | V-soft-elfar-30x60-alt1 | 9 | 18 | 18 | 0 | b0.70 (stress) vs A*: +0.0 [+0.0, +0.0] |
  | V-hard-elfar-30x60-alt1 | 8 | 24 | 8 | 0 | b0.15 (excluded) vs Shiro 2022: -0.3 [-1.0, +0.0] |
All boards: 265 (level, planner) pairs ahead, 143 level, 0 behind.

What this says
- Across 102 settings and 408 comparisons, ours is never behind any other planner on any single setting, easy or
  stress levels included, with either diagonal rule and on a fresh task set. The worst pair anywhere is -0.3 points
  [-1.0, +0.0] (one task) against Shiro 2022 at 15 % walls on the fresh V-hard-elfar set. Where ours is only level,
  it is the easy levels (everyone on time) and the stress levels (no one on time).

Files: `experiments/exp205_per_setting_30x60.py`, `results/gain_by_level/SUMMARY_30x60.md`.

## 2026-12-29 (87): Holm with the claims of Experiments 203 and 204

Exp 177 now also tests ours against the four other planners on the four fresh 30 x 60 task sets (16 claims, leads
+8.1 to +42.4) and joint planning against the three sequential routers on the fresh M-hard-r-30x60 set (3 claims,
+18.5 to +39.2). All hold: 129 of 129 claims from Exps 172-204 after Holm at 0.05, and 240 of 240 with Exps 100,
102, 139, 154 and 169.

Files: `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (86): several droplets on the 30 x 60 chip, fresh task set (Experiment 204)

Track M-hard-r-30x60-alt1 (frozen): M-hard-r-30x60 with a fresh task set (seed offset 1e9), 50 tasks per setting.
Mean on time over all settings at the 2 x deadline:
  | router | frozen | fresh |
  |---|---|---|
  | Joint planning (ours) | 97.0 % | 98.0 % |
  | Sequential reshaping (ours) | 76.5 % (-20.5 [-24.2, -17.0]) | 79.5 % (-18.5 [-22.0, -15.2]) |
  | Shiro 2022 (sequential) | 76.0 % (-21.0 [-25.0, -17.2]) | 79.0 % (-19.0 [-22.5, -15.5]) |
  | Health-aware A* (sequential) | 55.5 % (-41.5 [-45.8, -37.2]) | 58.8 % (-39.2 [-43.0, -35.5]) |
  
  Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.

What this says
- Joint planning's lead over the best sequential router on the real chip's shape is the same on a fresh task set
  (+18.5 [+15.2, +22.0] against +20.5 on the frozen set), and the order of the four routers is unchanged.

Files: `medabench/tracks.py` (M-hard-r-30x60-alt1), `medabench/tasks/M-hard-r-30x60-alt1.json`,
`experiments/exp204_multi_30x60_fresh.py`, `results/m_hard/SUMMARY_multi_30x60_fresh.md`, `results/m_hard/M-hard-r-30x60*_fresh_long.csv`,
`results/benchmark/M-hard-r-30x60-alt1/`.

## 2026-12-29 (85): fresh task sets on the 30 x 60 chip (Experiment 203)

Tracks (frozen) V-soft-30x60-alt1, V-hard-30x60-alt1, V-soft-elfar-30x60-alt1 and V-hard-elfar-30x60-alt1: one fresh
task set per board (same generator, seed offset 1 million), five planners, v1.0 scoring with each set's own tiers
(as Exp 41). Headline on time, frozen set against fresh set:
  | board | ours | health-aware A* | Shiro 2022 | Keszocze 2017 | A* | lead of ours, frozen | lead of ours, fresh |
  |---|---|---|---|---|---|---|---|
  | V-soft-30x60 | 43.3 / 46.6 % | 30.7 / 32.2 % | 27.3 / 29.2 % | 13.3 / 15.0 % | 13.3 / 15.0 % | +12.7 [+10.3, +15.1] | +14.3 [+11.9, +16.9] |
  | V-hard-30x60 | 57.5 / 55.3 % | 38.1 / 35.1 % | 49.1 / 47.3 % | 33.9 / 31.1 % | 27.8 / 24.6 % | +8.4 [+6.8, +10.1] | +8.1 [+6.5, +9.6] |
  | V-soft-elfar-30x60 | 48.0 / 47.1 % | 26.7 / 31.9 % | 14.0 / 22.1 % | 2.3 / 4.7 % | 2.3 / 4.7 % | +21.3 [+15.7, +27.0] | +15.2 [+12.3, +18.0] |
  | V-hard-elfar-30x60 | 26.1 / 29.8 % | 14.8 / 15.0 % | 12.9 / 14.8 % | 5.5 / 5.6 % | 4.3 / 4.4 % | +11.3 [+9.5, +13.2] | +14.8 [+12.6, +17.2] |
(The lead is over the next best router on each set: Shiro 2022 on V-hard-30x60, health-aware A* elsewhere.)

What this says
- The 30 x 60 leaderboard is the same on a fresh task set: identical router order on all four boards (Kendall tau
  1.00; A* and Keszocze 2017 tie on the soft boards on both sets), and our lead holds with intervals well clear of
  zero (+8.1 to +15.2). The largest change is on V-soft-elfar-30x60, where the frozen set's lead (+21.3, one headline
  setting, wide interval) comes down to +15.2 on the fresh set.

Files: `medabench/tracks.py` (V-*-30x60-alt1), `medabench/tasks/V-*-30x60-alt1.json`, `experiments/exp203_fresh_30x60.py`,
`results/fresh_task_sets/SUMMARY_30x60.md`, `results/fresh_task_sets/V-*-30x60*_long.csv`, `results/benchmark/V-*-30x60-alt1/`.

## 2026-12-29 (84): the robustness figure now shows Shiro et al.'s diagonal rule

`figures/fig_robustness.*` gains a group "diagonal takes h + w (Shiro)" with the lead of ours over the next best
router under that rule on the mean-health and Elfar-model boards (Exp 190: V-soft +18.4 and +26.3, V-hard +5.7 and
+14.0). Every row of the figure is read from a stored summary; nothing was rescored.

Files: `experiments/make_figures.py`, `figures/fig_robustness.png`, `figures/fig_robustness.pdf`.

## 2026-12-29 (83): Holm with the claims of Experiment 202

Exp 177 now also tests ours against health-aware A* with sensor-missed defects on V-soft-elfar-30x60-h03 (+14.3),
V-hard-elfar-30x60-h03 (+6.7) and over chip life on L-elfar-30x60-h03 (+8.1). All hold: 110 of 110 claims from Exps
172-202 after Holm at 0.05, and 221 of 221 with Exps 100, 102, 139, 154 and 169.

Files: `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (82): defects the sensor misses, on the 30 x 60 chip (Experiment 202)

Tracks (frozen) V-soft-elfar-30x60-h03, V-hard-elfar-30x60-h03 and L-elfar-30x60-h03: 3 % of the working electrodes
dead but reading as before (start and goal footprints spared), as in Exps 159 and 161. Boards scored on the headline
settings of the board without missed defects:
  | track | ours | failure-aware | health-aware A* | Shiro 2022 | A* | ours minus health-aware A* | failure-aware minus ours |
  |---|---|---|---|---|---|---|---|
  | V-soft-elfar-30x60 | 48.0 % |  | 26.7 % | 14.0 % | 2.3 % | +21.3 [+15.7, +27.0] |  |
  | V-soft-elfar-30x60-h03 | 34.3 % | 35.3 % | 20.0 % | 11.7 % | 2.3 % | +14.3 [+9.3, +19.7] | +1.0 [-0.3, +2.3] |
  | V-hard-elfar-30x60 | 26.1 % |  | 14.8 % | 12.9 % | 4.3 % | +11.3 [+9.5, +13.2] |  |
  | V-hard-elfar-30x60-h03 | 18.3 % | 18.1 % | 11.6 % | 9.3 % | 3.6 % | +6.7 [+5.2, +8.3] | -0.3 [-0.5, -0.1] |
  
  Over a chip's life (10 chips x 1,000 jobs, per-job success):
  
  | track | ours | health-aware A* | ours minus health-aware A* (95 % CI, chips ahead) |
  |---|---|---|---|
  | L-elfar-30x60 | 31.5 % | 22.9 % | +8.6 [+7.4, +9.9], 10/10 |
  | L-elfar-30x60-h03 | 27.6 % | 19.5 % | +8.1 [+7.2, +9.1], 10/10 |

What this says
- On the real chip's shape the missed defects cost every router, ours most in points (48.0 to 34.3 % on the soft
  board), but ours keeps a clear lead over health-aware A* on both boards (+14.3 and +6.7) and over the chip's life
  (+8.1, 10 of 10 chips). The life lead barely moves (+8.6 without missed defects).
- Marking electrodes dead after unlikely failure runs (failure-aware) again adds nothing that holds (+1.0 with a CI
  through zero; -0.3 on the walled board), as on 30 x 30 (Exp 159). Missed defects stay an open limitation of every
  router here, not a reason to prefer another one.

Files: `medabench/tracks.py` (V-*-elfar-30x60-h03, L-elfar-30x60-h03), `medabench/tasks/*-30x60-h03.json`,
`experiments/exp202_hidden_30x60.py`, `results/stale_health/SUMMARY_hidden_30x60.md`,
`results/stale_health/*-30x60*_hid_long.csv`, `results/benchmark/*-30x60-h03/`.

## 2026-12-29 (81): planning time on the 30 x 60 chip and under Shiro et al.'s diagonal rule (Experiment 201)

Time of one `plan` call (ms, one core, other jobs running), 10 tasks per blockage level, tasks that have a route
(the top wall levels of the walled boards have none, so fewer tasks there):
  | board | ours median / p95 / max | Shiro 2022 median / p95 / max | health-aware A* median / p95 / max |
  |---|---|---|---|
  | V-soft (90 tasks) | 6.5 / 18.1 / 22.6 | 2.1 / 7.7 / 8.7 | 1.6 / 5.7 / 7.2 |
  | V-soft-30x60 (90 tasks) | 10.7 / 44.5 / 65.0 | 4.4 / 25.0 / 30.5 | 3.3 / 13.4 / 23.4 |
  | V-soft-ds (90 tasks) | 7.5 / 21.2 / 25.1 | 4.0 / 15.7 / 21.3 | 1.7 / 5.8 / 7.3 |
  | V-hard (45 tasks) | 2.8 / 10.1 / 13.3 | 1.5 / 5.4 / 7.1 | 0.6 / 2.6 / 4.3 |
  | V-hard-30x60 (43 tasks) | 5.5 / 22.8 / 24.2 | 2.6 / 13.3 / 25.7 | 1.4 / 6.6 / 6.9 |
  | V-hard-ds (45 tasks) | 3.4 / 12.7 / 14.8 | 2.3 / 9.2 / 10.1 | 0.6 / 2.6 / 4.3 |
  | V-soft-elfar-30x60 (90 tasks) | 27.4 / 100.0 / 190.0 | 9.3 / 55.7 / 81.0 | 7.1 / 30.7 / 57.3 |
  | V-hard-elfar-30x60 (43 tasks) | 10.4 / 42.5 / 50.4 | 6.1 / 25.2 / 41.7 | 2.7 / 11.3 / 13.5 |

What this says
- Ours plans a task on the fabricated chip's shape in a median of 5.5 to 27.4 ms and at most 190 ms (Elfar's model
  on a soft chip, where the frontier search is widest), 2 to 4 times Shiro 2022. Shiro et al.'s rule changes the
  time little (7.5 against 6.5 ms median on V-soft). Planning time is not an obstacle on the real chip, as on the
  larger square chips of Exp 126.

Files: `experiments/exp201_plan_time_30x60.py`, `results/planning_time_new/SUMMARY_30x60.md`.

## 2026-12-29 (80): deadline sensitivity on the 30 x 60 chip and under Shiro et al.'s diagonal rule (Experiment 200)

Exp 36's rescoring of stored per-task results at slacks 1.25, 1.5, 2 and 3, tiers recomputed at each slack, on the
four 30 x 60 boards (Exp 182) and the four boards with Shiro et al.'s rule (Exp 190). Ours minus the best other
planner on the headline (points, 95 % paired bootstrap CI over tasks):
  | board | 1.25x | 1.5x | 2x | 3x |
  |---|---|---|---|---|
  | V-soft-30x60 | +19.2 [+15.8, +22.3] | +12.7 [+10.4, +15.1] | +9.5 [+6.3, +12.8] | +12.3 [+7.7, +17.0] |
  | V-hard-30x60 | +5.1 [+3.8, +6.4] | +8.4 [+6.8, +10.0] | +0.4 [+0.1, +0.9] | +0.0 (tie) |
  | V-soft-elfar-30x60 | +15.0 [+12.0, +18.2] | +21.3 [+16.0, +26.7] | +19.0 [+15.7, +22.3] | +13.8 [+10.8, +17.3] |
  | V-hard-elfar-30x60 | +3.7 [+1.3, +6.0] | +11.3 [+9.5, +13.3] | +17.2 [+14.8, +19.8] | +3.8 [+2.3, +5.3] |
  | V-soft-ds | +12.8 [+10.3, +15.2] | +18.4 [+15.8, +21.2] | +22.7 [+19.2, +26.5] | +33.7 [+28.0, +39.7] |
  | V-hard-ds | +4.5 [+2.9, +6.1] | +5.7 [+4.4, +7.0] | +0.7 [+0.3, +1.2] | +0.0 (tie) |
  | V-soft-elfar-ds | +19.3 [+15.7, +23.3] | +26.3 [+22.5, +30.2] | +35.2 [+31.0, +39.3] | +20.2 [+17.0, +23.7] |
  | V-hard-elfar-ds | +7.5 [+5.7, +9.3] | +14.0 [+12.1, +16.0] | +7.5 [+6.1, +8.8] | +2.2 [+1.4, +3.1] |
Per-board scores and the best other planner at each slack: `results/deadline_sensitivity/SUMMARY_30x60_ds.md`.

What this says
- Ours is first, or tied first, on every board at every slack, under both chip shapes and both diagonal rules (32
  of 32). It is never behind.
- The one place the lead vanishes is the walled mean-health board at loose deadlines (2x and 3x): there the hard
  settings come down to whether a route exists at all, so every shape-changing planner delivers the same tasks (3x is
  an exact tie with Shiro 2022 and Keszocze 2017). The same happened on 30 x 30 (Exp 36, V-hard at 3x).
- On soft and Elfar-model chips the lead stays large at every slack (+3.7 to +35.2).

Files: `experiments/exp200_deadline_30x60.py`, `results/deadline_sensitivity/SUMMARY_30x60_ds.md`.

## 2026-12-29 (79): Holm with the claims of Experiments 198 and 199

Exp 177 now also tests self-calibration (window 500) against ours on L-elfar-ds-bm25 (+1.2 points) and on
L-elfar-30x60-step (+5.4 points). Both hold: 107 of 107 claims from Exps 172-199 hold after Holm at 0.05, and with
Exps 100, 102, 139, 154 and 169, 218 of 218. (Exps 194-197 are an optimum comparison and ablation main effects, not
"ours beats X" claims; their intervals are in their own summaries.)

Files: `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (78): a sudden sensor fault on the 30 x 60 chip (Experiment 199)

Track L-elfar-30x60-step (frozen): L-elfar-30x60 with the sensor correct for the first 150 jobs, then 0.25 low.
Per-job success over 10 chips x 1,000 jobs:
  | router | whole life | jobs 1-150 | jobs 151-200 | jobs 201-250 | jobs 251-300 | jobs 301-400 | jobs 401-1000 |
  |---|---|---|---|---|---|---|---|
  | ours | 26.4 % | 98.3 % | 72.2 % | 57.8 % | 41.4 % | 21.4 % | 1.6 % |
  | ours + self-calibration | 31.6 % | 97.9 % | 84.0 % | 78.6 % | 61.0 % | 36.1 % | 3.5 % |
  | ours + self-calibration, window 500 | 31.8 % | 98.2 % | 87.0 % | 79.6 % | 64.0 % | 35.1 % | 3.4 % |
  | health-aware A* | 19.1 % | 93.1 % | 50.8 % | 25.6 % | 12.2 % | 5.5 % | 0.2 % |
  | ours, sensor always correct (L-elfar-30x60) | 31.5 % | 98.3 % | 88.4 % | 77.6 % | 61.4 % | 34.6 % | 3.2 % |
  
  - ours + self-calibration minus ours, whole life: +5.2 [+4.4, +6.0], ahead on 10/10 chips
  - ours + self-calibration, window 500 minus ours, whole life: +5.4 [+4.7, +6.2], ahead on 10/10 chips
With a correct sensor (L-elfar-30x60) the calibrated routers score 31.8 % (window 2,000) and 31.7 % (window 500),
against 31.5 % for ours.

What this says
- On the real chip's shape, self-calibration recovers from a sudden fault to the correct-sensor level over the whole
  life (31.6 % and 31.8 % against 31.5 %), as on 30 x 30 (Exp 173), and it costs nothing when the sensor is right.
- The shorter window again recovers faster just after the fault (87.0 % against 84.0 % in jobs 151-200; correct
  sensor 88.4 %). Health-aware A* is 12.4 points below ours over the life even with the faulty sensor.

Files: `medabench/tracks.py` (L-elfar-30x60-step), `medabench/tasks/L-elfar-30x60-step.json`,
`experiments/exp199_sudden_fault_30x60.py`, `results/stale_health/SUMMARY_sudden_fault_30x60.md`,
`results/benchmark/L-elfar-30x60-step/`, `results/benchmark/L-elfar-30x60/hv-calibrated-chip.*`.

## 2026-12-29 (77): self-calibration under Shiro et al.'s diagonal rule (Experiment 198)

Track L-elfar-ds-bm25 (frozen): L-elfar-ds with the sensor 0.25 low. The calibrated routers' planning copies of the chip
now carry the chip's move rules (`medabench/routers.py: _copy_rules`; they used the default rule before, which mattered
on no earlier track since every earlier track uses the defaults). Per-job success over 10 chips x 1,000 jobs:
  | sensor | ours | ours + self-calibration (window 500) | calibrated minus ours (95 % CI, chips ahead) |
  |---|---|---|---|
  | correct | 32.0 % | 32.2 % | +0.2 [-0.2, +0.5], 5/10 |
  | 0.25 low | 30.9 % | 32.1 % | +1.2 [+0.7, +1.7], 9/10 |

What this says
- Self-calibration restores the correct-sensor level under Shiro et al.'s rule too (32.1 % against 32.0 %) and
  costs nothing with a correct sensor (+0.2).
- Under this rule the low-reading sensor costs ours much less than under the benchmark's rule (32.0 to 30.9 %,
  against 27.1 to 19.6 % on L-elfar). Not checked why; probably because the routes that win under h + w diagonals
  are straighter and depend less on how close a worn electrode is to the cut-off.

Files: `medabench/routers.py` (_copy_rules), `medabench/tracks.py` (L-elfar-ds-bm25), `medabench/tasks/L-elfar-ds-bm25.json`,
`experiments/exp198_calibration_ds.py`, `results/stale_health/SUMMARY_calibration_ds.md`, `results/benchmark/L-elfar-ds*/`.

## 2026-12-29 (76): the ablation under Shiro et al.'s diagonal rule (Experiment 197)

Exp 35's eight corners on V-soft-ds, V-hard-ds, V-soft-elfar-ds and V-hard-elfar-ds (a diagonal move takes h + w steps),
tiers from each board's five-planner results (Exp 190). Main effects (points, 95 % paired bootstrap CI over tasks):
  | board | health | speed | shape |
  |---|---|---|---|
  | V-soft-ds | +10.4 [+9.0, +11.8] | +24.1 [+22.2, +26.0] | +6.8 [+5.7, +7.8] |
  | V-hard-ds | +4.6 [+3.8, +5.4] | +21.4 [+20.1, +22.7] | +10.5 [+9.5, +11.5] |
  | V-soft-elfar-ds | +20.3 [+18.1, +22.5] | +21.6 [+19.5, +23.8] | +7.1 [+5.8, +8.5] |
  | V-hard-elfar-ds | +14.6 [+13.4, +15.7] | +16.8 [+15.7, +17.9] | +9.1 [+8.1, +10.0] |
Corner tables and interactions: `results/ablation/SUMMARY_ds.md`.

What this says
- With Shiro et al.'s rule every part still helps on every board (all twelve effects clear of zero), but speed
  becomes the largest part everywhere (+16.8 to +24.1, against +5.5 to +10.2 on the same
  boards with the benchmark's rule, Exp 35). Planning
  for time matters more when diagonal moves are slow, which is why health-aware A*, a time-blind router, collapses
  under this rule (Exp 190). The claim that all three parts are needed holds under both rules.

Files: `experiments/exp197_ablation_ds.py`, `results/ablation/SUMMARY_ds.md`, `results/ablation/*-ds_abl_long.csv`,
`results/benchmark/V-*-ds/abl-*.*`.

## 2026-12-29 (75): the health x speed x shape ablation on the 30 x 60 chip (Experiment 196)

Exp 35's eight corners (three ablation routers added on each board) on V-soft-30x60, V-hard-30x60, V-soft-elfar-30x60
and V-hard-elfar-30x60, tiers from each board's five-planner results (Exp 182). Main effects (points, 2^3 contrast / 4,
95 % paired bootstrap CI over tasks), with Exp 35's 30 x 30 values in brackets:
  | board | health | speed | shape |
  |---|---|---|---|
  | V-soft-30x60 | +16.5 [+14.5, +18.5] (30 x 30: +15.8) | +8.6 [+7.3, +9.9] (+8.3) | +4.8 [+3.9, +5.7] (+2.3) |
  | V-hard-30x60 | +10.1 [+8.8, +11.3] (+6.0) | +7.8 [+6.8, +8.8] (+5.8) | +12.6 [+11.2, +14.0] (+9.6) |
  | V-soft-elfar-30x60 (1 headline setting) | +26.4 [+22.7, +30.5] (+26.3) | +9.8 [+7.6, +12.1] (+10.2) | +6.8 [+5.1, +8.5] (+3.8) |
  | V-hard-elfar-30x60 | +11.1 [+9.8, +12.5] (+13.4) | +4.3 [+3.6, +5.1] (+5.5) | +5.6 [+4.8, +6.5] (+5.1) |
Full corner tables and interactions: `results/ablation/SUMMARY_30x60.md`.

What this says
- On the real chip's shape every part of our router helps on every board (all twelve main effects clear of zero),
  with the same pattern as on 30 x 30: health carries most on soft chips, shape most on walled mean-health chips.
  Shape counts for more on the wider chip (+4.8 against +2.3 on V-soft, +12.6 against +9.6 on V-hard).
- The full router is first on all four boards; the best corner without one of the three parts is 7.6 to 19.0 points behind it.

Files: `experiments/exp196_ablation_30x60.py`, `results/ablation/SUMMARY_30x60.md`, `results/ablation/*_abl_long.csv`,
`results/benchmark/V-*-30x60/abl-*.*`.

## 2026-12-29 (74): regression check of the analysis scripts added since Exp 162 (Experiment 195)

All 26 analysis scripts of Exps 163-193 that read stored results (163-166, 169, 172-185, 187-193, and 177 last) were
rerun on the current code: every one exits without error and rewrites its summaries and long CSVs byte for byte
(`git status` clean afterwards). Not rerun here: Exp 167's multi-droplet replays (about 50 min each) and the exact
optimum runs of Exps 186 and 194 (about 15 min each), which recompute rather than read.

What this says
- The new options (rectangular chips, move-model exponent, diagonal and reshape rules, sudden sensor faults) did not
  change any earlier result, and every table added today is rebuilt by the scripts in `experiments/reproduce_dec27.sh`.

## 2026-12-29 (73): ours is at 97-98 % of the exact optimum under Shiro et al.'s diagonal rule (Experiment 194)

Exp 137's exact values (no dice) on V-soft-ds and V-hard-ds (a diagonal move takes h + w steps), headline settings from
each board's own results:
  ## V-soft-ds (headline settings: 30%, 40%, 50%)
  
  | router | expected headline on time | gap to the optimum (pts) | share of the optimum |
  |---|---|---|---|
  | optimum (deadline-aware DP) | 49.9 % | 0.0 | 100 % |
  | Health- and velocity-aware reshaping (ours) | 48.3 % | 1.7 | 97 % |
  | Shiro 2022 | 31.3 % | 18.6 | 63 % |
  | Health-aware A* | 11.2 % | 38.8 | 22 % |
  | A* | 5.1 % | 44.8 | 10 % |
  | Keszocze 2017 | 5.1 % | 44.8 | 10 % |
  
  ## V-hard-ds (headline settings: 2%, 4%, 6%, 8%, 10%, 12%, 15%)
  
  | router | expected headline on time | gap to the optimum (pts) | share of the optimum |
  |---|---|---|---|
  | optimum (deadline-aware DP) | 47.7 % | 0.0 | 100 % |
  | Health- and velocity-aware reshaping (ours) | 46.7 % | 1.1 | 98 % |
  | Shiro 2022 | 41.3 % | 6.5 | 86 % |
  | Keszocze 2017 | 14.4 % | 33.3 | 30 % |
  | Health-aware A* | 13.9 % | 33.8 | 29 % |
  | A* | 10.6 % | 37.2 | 22 % |

What this says
- With Shiro et al.'s own rule ours is 1.7 and 1.1 points from the best possible headline (97 % and 98 % of it), as
  under the benchmark's rule (98-99 %); Shiro 2022 reaches 63 % and 86 %.

Files: `experiments/exp194_optimum_ds.py`, `results/chip_size/SUMMARY_optimum_ds.md`, `results/chip_size/V-*-ds_exact.npy`.

## 2026-12-29 (72): the published bioassays on 30 x 60 under Shiro et al.'s diagonal rule (Experiment 193); Holm 105 of 105

Tracks A-pcr/-invitro/-protein-30x60-ds (frozen; `diag_sum` now also in the bioassay chip and its ideal time): the most
realistic set-up here, the published assays on the fabricated chip's shape with Shiro et al.'s own diagonal rule. Chip
life in runs before the first late run, 20 chips:
  | assay | chip | ours | health-aware A* | Shiro 2022 | A* | ours minus the next best (runs, 95 % CI over chips) | successful runs, ours / next best |
  |---|---|---|---|---|---|---|---|
  | A-pcr | 30 x 60, diagonal max(h, w) | 19.2 | 13.4 | 13.1 | 6.8 | +5.8 [+4.9, +6.5] vs health-aware A*, ahead on 20/20 | 19.6 / 13.8 |
  | A-pcr | 30 x 60, diagonal h + w | 21.6 | 7.7 | 10.2 | 0.0 | +11.4 [+10.8, +12.0] vs Shiro 2022, ahead on 20/20 | 22.1 / 10.2 |
  | A-invitro | 30 x 60, diagonal max(h, w) | 5.0 | 3.8 | 3.0 | 2.0 | +1.2 [+1.1, +1.4] vs health-aware A*, ahead on 20/20 | 5.0 / 3.8 |
  | A-invitro | 30 x 60, diagonal h + w | 6.0 | 2.0 | 3.0 | 0.0 | +3.0 [+3.0, +3.0] vs Shiro 2022, ahead on 20/20 | 6.0 / 3.0 |
  | A-protein | 30 x 60, diagonal max(h, w) | 2.9 | 2.0 | 2.0 | 1.0 | +0.8 [+0.7, +1.0] vs health-aware A*, ahead on 17/20 | 2.9 / 2.0 |
  | A-protein | 30 x 60, diagonal h + w | 3.0 | 1.0 | 2.0 | 0.0 | +1.0 [+1.0, +1.0] vs Shiro 2022, ahead on 20/20 | 3.0 / 2.0 |

What this says
- Here ours more than doubles the PCR chip life of the next best router (21.6 runs against 10.2 for Shiro 2022,
  +11.4 [+10.8, +12.0], 20/20 chips) and doubles in-vitro (6.0 against 3.0); protein 3.0 against 2.0, 20/20.
  Health-aware A* falls to 7.7 PCR runs under this rule, and A* to 0.
- Exp 177 rerun with these 3 claims: 105 of 105 hold; with Exps 100, 102, 139, 154 and 169, 216 of 216 claims hold.

Files: `medabench/bioassay.py` (ideal_time diag_sum), `medabench/tracks.py` (A-*-30x60-ds), `medabench/tasks/A-*-30x60-ds.json`,
`experiments/exp193_assay_30x60_ds.py`, `results/assay_life/SUMMARY_30x60_ds.md`, `results/benchmark/A-*-30x60-ds/`,
`experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (71): v1.0 reshapes already keep the droplet in place (Experiment 192, check)

New `Track.reshape_anchor` (a reshape must keep the droplet's centre within half a cell; enforced by the planner's
moves and by the actuator) and tracks V-soft/V-hard(-elfar)-ra, L-simple-ra, L-elfar-ra (frozen). Every board and
both chip-life tracks give exactly the frozen numbers for all five planners (`results/chip_size/SUMMARY_reshape_anchor.md`;
e.g. V-soft ours 47.1 %, lead +9.6 [+7.2, +11.9]; L-elfar ours 27.1 %, lead +3.7).

What this says
- With the v1.0 shape library (3 x 4 and 4 x 3) the step rule (each edge moves at most one electrode) already allows
  only the four reshapes whose centre moves half a cell, so the anchor removes nothing: the main results do not use
  reshapes as moves.
- It also explains Exp 191: a reshape's half-cell drift adds up when reshapes cost one step, so two reshapes move the
  droplet one cell in two steps, cheaper than a 3- or 4-step move. At the v1.0 cost (4 steps a reshape) that never
  pays, as the 0.7-1.9 reshapes per task show.

Files: `medaroute/shapes.py`, `medabench/api.py` (reshape_anchor), `medabench/tracks.py` (Track.reshape_anchor, *-ra),
`medabench/tasks/*-ra.json`, `experiments/exp192_reshape_anchor.py`, `results/chip_size/SUMMARY_reshape_anchor.md`,
`results/chip_size/*_ra_long.csv`, `results/benchmark/*-ra/`.

## 2026-12-29 (70): one-step reshapes are degenerate in our move model (Experiment 191, diagnostic)

Shiro et al.'s 2025 text says morphing takes one unit of operation time; the benchmark charges a reshape the new
shape's longer side. New `Track.reshape_one` and tracks V-soft/V-hard(-elfar)-r1, L-simple-r1, L-elfar-r1 (frozen
after a fix: with one-step reshapes the planner's distance estimate must use 1 per cell, because a reshape can shift
the droplet, `medaroute/shapes.py: plan`). Headline on time (`results/chip_size/SUMMARY_reshape_one.md`): ours 50.7 /
42.8 / 54.7 / 46.6 % against Shiro 2022 30.3 / 37.6 / 13.7 / 27.0 %; health-aware A*, A* and Keszocze 2017 fall to
0.0-0.3 %; chip life ours 70.6 / 72.9 %, health-aware A* 0.0 / 0.4 %.

What this says
- These numbers do not test the main claim. In our move model a reshape may move each edge of the droplet by one
  electrode, so with reshapes at one step a droplet travels faster by reshaping than by moving: ours reshapes 27 times
  per V-soft task here against 0.7-1.9 on the frozen board, and the least time T halves (42 to 21 steps on a sample
  task), so every router that cannot reshape cheaply misses the deadline.
- So the one-step reading only makes sense if a reshape keeps the droplet in place (an anchored footprint), which
  our model does not enforce. The v1.0 rule (longer side of the new shape) stays; `baseline_fidelity.md` records
  the reshape rule as to be checked against the 2022 paper, together with whether morphing is anchored there.
- Not added to the Holm family and not counted for the claim.

Files: `medaroute/shapes.py` (reshape_one, heuristic fix), `medabench/api.py`, `medabench/tracks.py` (Track.reshape_one,
*-r1), `medabench/tasks/*-r1.json`, `experiments/exp191_reshape_one.py`, `results/chip_size/SUMMARY_reshape_one.md`,
`results/chip_size/*_r1_long.csv`, `results/benchmark/*-r1/`.

## 2026-12-29 (69): Shiro et al.'s diagonal rule (Experiment 190); Holm 102 of 102

The benchmark charges a diagonal move max(h, w) steps. Shiro et al. (as restated in their 2025 paper, PMC12385100,
Section 3.1) define it as a horizontal plus a vertical move, h + w steps (`docs/research/baseline_fidelity.md`). New
`Track.diag_sum` (planning and execution both use it; off on every earlier track) and tracks V-soft-ds, V-hard-ds,
V-soft-elfar-ds, V-hard-elfar-ds, L-simple-ds, L-elfar-ds (frozen: the same tasks, least times recomputed under the
rule). Five planners, v1.0 scoring with each board's own tiers; chip life over 10 chips x 1,000 jobs:
  ## V-soft
  
  | router | max(h, w) (frozen) | h + w |
  |---|---|---|
  | Health- and velocity-aware reshaping (ours) | 47.1 % | 47.9 % |
  | Health-aware A* | 37.6 % | 10.1 % |
  | Shiro 2022 | 32.9 % | 29.4 % |
  | A* | 21.2 % | 5.4 % |
  | Keszocze 2017 | 21.2 % | 5.4 % |
  
  Kendall tau against the frozen board: 0.80
  Lead of our router over the next best: max(h, w): +9.6 [+7.2, +11.9] vs Health-aware A*; h + w: +18.4 [+15.7, +21.2] vs Shiro 2022
  
  ## V-hard
  
  | router | max(h, w) (frozen) | h + w |
  |---|---|---|
  | Health- and velocity-aware reshaping (ours) | 52.1 % | 47.3 % |
  | Shiro 2022 | 48.1 % | 41.6 % |
  | Health-aware A* | 38.2 % | 14.1 % |
  | Keszocze 2017 | 37.9 % | 14.8 % |
  | A* | 31.1 % | 10.9 % |
  
  Kendall tau against the frozen board: 0.80
  Lead of our router over the next best: max(h, w): +4.0 [+2.8, +5.2] vs Shiro 2022; h + w: +5.7 [+4.4, +7.0] vs Shiro 2022
  
  ## V-soft-elfar
  
  | router | max(h, w) (frozen) | h + w |
  |---|---|---|
  | Health- and velocity-aware reshaping (ours) | 46.4 % | 49.0 % |
  | Health-aware A* | 37.2 % | 13.5 % |
  | Shiro 2022 | 25.4 % | 22.7 % |
  | A* | 6.7 % | 0.7 % |
  | Keszocze 2017 | 6.7 % | 0.7 % |
  
  Kendall tau against the frozen board: 0.80
  Lead of our router over the next best: max(h, w): +9.2 [+6.8, +11.7] vs Health-aware A*; h + w: +26.3 [+22.5, +30.2] vs Shiro 2022
  
  ## V-hard-elfar
  
  | router | max(h, w) (frozen) | h + w |
  |---|---|---|
  | Health- and velocity-aware reshaping (ours) | 30.9 % | 41.7 % |
  | Health-aware A* | 21.9 % | 14.7 % |
  | Shiro 2022 | 19.5 % | 27.7 % |
  | Keszocze 2017 | 8.7 % | 3.9 % |
  | A* | 7.1 % | 3.0 % |
  
  Kendall tau against the frozen board: 0.80
  Lead of our router over the next best: max(h, w): +8.9 [+7.1, +10.7] vs Health-aware A*; h + w: +14.0 [+12.1, +16.0] vs Shiro 2022
  
  ## Chip life (10 chips x 1,000 jobs, per-job success)
  
  | track | ours | health-aware A* | Shiro 2022 | ours minus health-aware A* (95 % CI, chips ahead) |
  |---|---|---|---|---|
  | L-simple | 48.7 % | 38.9 % | 36.4 % | +9.8 [+8.9, +10.8], 10/10 |
  | L-simple-ds | 46.4 % | 9.9 % | 30.7 % | +36.6 [+33.9, +39.4], 10/10 |
  | L-elfar | 27.1 % | 23.4 % | 21.7 % | +3.7 [+2.9, +4.5], 10/10 |
  | L-elfar-ds | 32.0 % | 16.1 % | 25.2 % | +15.9 [+14.8, +17.0], 10/10 |
  Chip life, ours minus Shiro 2022 (the next best with the rule): L-simple-ds +15.7 [+14.3, +17.4], L-elfar-ds +6.8
  [+6.0, +7.7], 10/10 chips each.

What this says
- With Shiro et al.'s rule ours is first on every board and both chip-life tracks, and the lead is larger than with
  the benchmark's rule: +18.4 (V-soft), +5.7 (V-hard), +26.3 (V-soft-elfar), +14.0 (V-hard-elfar) over the next best,
  and +15.7 / +6.8 over chip life.
- The routers that ignore time collapse: health-aware A* falls from 37.6 to 10.1 % on V-soft and from 38.9 to 9.9 %
  over chip life, probably because its fewest-failures routes are full of diagonals, which now cost h + w. Shiro 2022,
  which plans for time, becomes the next best everywhere (Kendall tau 0.80: health-aware A* and Shiro 2022 swap).
- So the diagonal rule in our simulator, which is more generous than Shiro et al.'s, does not inflate our lead; it
  understates it. The frozen v1.0 boards keep max(h, w); the rule is a documented deviation.
- Exp 177 rerun with these 20 claims: 102 of 102 hold; with Exps 100, 102, 139, 154 and 169, 213 of 213 claims hold.

Files: `medaroute/shapes.py`, `medabench/api.py` (diag_sum in transitions, step_duration and ChipView),
`medabench/tracks.py` (Track.diag_sum, *-ds), `medabench/tasks/*-ds.json`, `experiments/exp190_diagonal_rule.py`,
`results/chip_size/SUMMARY_diagonal_rule.md`, `results/chip_size/*_ds_long.csv`, `results/benchmark/*-ds/`,
`docs/research/baseline_fidelity.md`, `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (68): several droplets on the 30 x 60 chip under Elfar's move model (Experiment 189); Holm 82 of 82

Track M-hard-r-elfar-30x60 (frozen): Exp 184's track with Elfar's frontier move model and a 3-bit sensor, 50 tasks per
setting. Mean on time over all settings at the 2 x deadline:
  | router | mean-health model | Elfar's model |
  |---|---|---|
  | Joint-on-time, CBS limit 5 | 97.8 % (+0.8 [-0.5, +2.0]) | 88.7 % (+4.2 [+2.0, +6.7]) |
  | Joint planning (ours) | 97.0 % | 84.5 % |
  | Sequential reshaping (ours) | 76.5 % (-20.5 [-24.2, -17.0]) | 66.8 % (-17.8 [-22.0, -13.7]) |
  | Shiro 2022 (sequential) | 76.0 % (-21.0 [-25.0, -17.2]) | 31.8 % (-52.8 [-57.8, -47.5]) |
  | Health-aware A* (sequential) | 55.5 % (-41.5 [-45.8, -37.2]) | 35.5 % (-49.0 [-54.0, -43.8]) |
  
  Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.

What this says
- Under Elfar's model joint planning leads sequential reshaping by +17.8 [+13.7, +22.0] on the real chip's shape, and
  the health-blind Shiro 2022 falls to 31.8 % (from 76.0 % under the mean-health model), below health-aware A*.
  Choosing the joint plan by its on-time probability gains +4.2 [+2.0, +6.7] here, more than under the mean-health
  model (+0.8), as with harder moves in Exp 180.
- Exp 177 rerun with these 3 claims: 82 of 82 hold; with Exps 100, 102, 139, 154 and 169, 193 of 193 claims hold.

Files: `medabench/tracks.py` (M-hard-r-elfar-30x60), `medabench/tasks/M-hard-r-elfar-30x60.json`,
`experiments/exp189_multi_elfar_30x60.py`, `results/m_hard/SUMMARY_multi_elfar_30x60.md`,
`results/m_hard/M-hard-r*-30x60_rc_long.csv`, `results/benchmark/M-hard-r-elfar-30x60/`,
`experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (67): self-calibration on the bioassays at 30 x 60 (Experiment 188); Holm 79 of 79

Tracks A-pcr/-invitro/-protein-30x60-bm25 (frozen): Exp 187's bioassay tracks with the sensor reading 0.25 low.
Chip life in runs before the first late run, 20 chips, ours and ours + self-calibration (window 500):
  | assay | ours, correct sensor | + calibration, correct | ours, 0.25 low | + calibration, 0.25 low | calibration gain, 0.25 low (runs, 95 % CI, chips ahead) | calibration gain, correct |
  |---|---|---|---|---|---|---|
  | pcr | 19.2 | 19.3 | 15.1 | 19.1 | +4.0 [+3.5, +4.5], 20/20 | +0.1 [-0.5, +0.8], 4/20 |
  | invitro | 5.0 | 5.0 | 4.0 | 5.0 | +1.1 [+1.0, +1.1], 20/20 | +0.0 [+0.0, +0.0], 0/20 |
  | protein | 2.9 | 3.0 | 2.0 | 3.0 | +0.9 [+0.8, +1.0], 19/20 | +0.1 [-0.1, +0.3], 3/20 |

What this says
- The low-reading sensor costs ours a fifth of its PCR chip life on the real chip's shape (19.2 to 15.1 runs) and
  a run of the shorter assays; self-calibration gives all of it back (19.1, 5.0, 3.0 runs; 19-20 of 20 chips each)
  and changes nothing with a correct sensor.
- Exp 177 rerun with these 3 claims: 79 of 79 hold; with Exps 100, 102, 139, 154 and 169, 190 of 190 claims hold.

Files: `medabench/tracks.py` (A-*-30x60-bm25), `medabench/tasks/A-*-30x60-bm25.json`,
`experiments/exp188_assay_calibration_30x60.py`, `results/stale_health/SUMMARY_assay_calibration_30x60.md`,
`results/benchmark/A-*-30x60*/`, `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (66): the published bioassays on the 30 x 60 chip (Experiment 187); Holm 76 of 76

Tracks A-pcr-30x60, A-invitro-30x60, A-protein-30x60 (frozen; `width` in `ElfarChip`, the bioassay layout and its
ideal time; the square bioassay fingerprints are unchanged): the A tracks' assays, deadline and runs on a 30 x 60
chip with 20 chips, the set-up of Liang et al.'s simulations. Chip life in runs before the first late run:
  | assay | chip | ours | health-aware A* | Shiro 2022 | A* | ours minus the next best (runs, 95 % CI over chips) | successful runs, ours / next best |
  |---|---|---|---|---|---|---|---|
  | A-pcr | 24 x 24, 20 chips | 13.2 | 11.5 | 9.8 | 7.7 | +1.7 [+1.1, +2.3] vs health-aware A*, ahead on 14/20 | 13.4 / 11.8 |
  | A-pcr | 30 x 60, 20 chips | 19.2 | 13.4 | 13.1 | 6.8 | +5.8 [+4.9, +6.5] vs health-aware A*, ahead on 20/20 | 19.6 / 13.8 |
  | A-invitro | 24 x 24, 20 chips | 3.0 | 3.0 | 2.5 | 1.9 | +0.1 [+0.0, +0.1] vs health-aware A*, ahead on 1/20 | 3.0 / 3.0 |
  | A-invitro | 30 x 60, 20 chips | 5.0 | 3.8 | 3.0 | 2.0 | +1.2 [+1.1, +1.4] vs health-aware A*, ahead on 20/20 | 5.0 / 3.8 |
  | A-protein | 24 x 24, 20 chips | 2.0 | 2.0 | 1.0 | 1.0 | +0.0 [+0.0, +0.0] vs health-aware A*, ahead on 0/20 | 2.0 / 2.0 |
  | A-protein | 30 x 60, 20 chips | 2.9 | 2.0 | 2.0 | 1.0 | +0.8 [+0.7, +1.0] vs health-aware A*, ahead on 17/20 | 2.9 / 2.0 |

What this says
- On the real chip's shape the bioassay lead grows on all three assays. PCR: 19.2 runs per chip against 13.4 for
  health-aware A* (+5.8 [+4.9, +6.5], 20/20 chips; 44 % more runs, against +1.7 on 24 x 24). In-vitro and protein
  were ties on 24 x 24 and now lead too (+1.2, 20/20; +0.8, 17/20).
- Exp 177 rerun with these 3 claims (runs, paired over chips): 76 of 76 hold; with Exps 100, 102, 139, 154 and 169,
  187 of 187 claims hold.

Files: `medabench/bioassay.py` (layout, ElfarChip and ideal_time take a width), `medabench/tracks.py` (A-*-30x60),
`medabench/tasks/A-*-30x60.json`, `experiments/exp187_assay_30x60.py`, `results/assay_life/SUMMARY_30x60.md`,
`results/benchmark/A-*-30x60/`, `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (65): ours is at 98-99 % of the exact optimum on the 30 x 60 chip (Experiment 186)

Exp 137's exact values (no dice: the deadline-aware DP's on-time probability, each planner's fixed route evaluated
exactly) on V-soft-30x60 and V-hard-30x60, headline settings from each board's own results:
  ## V-soft-30x60 (headline settings: 30%, 40%, 50%)
  
  | router | expected headline on time | gap to the optimum (pts) | share of the optimum |
  |---|---|---|---|
  | optimum (deadline-aware DP) | 47.1 % | 0.0 | 100 % |
  | Health- and velocity-aware reshaping (ours) | 46.1 % | 1.0 | 98 % |
  | Health-aware A* | 33.0 % | 14.1 | 70 % |
  | Shiro 2022 | 29.0 % | 18.1 | 62 % |
  | A* | 14.2 % | 32.9 | 30 % |
  | Keszocze 2017 | 14.2 % | 32.9 | 30 % |
  
  ## V-hard-30x60 (headline settings: 2%, 4%, 6%, 8%, 10%)
  
  | router | expected headline on time | gap to the optimum (pts) | share of the optimum |
  |---|---|---|---|
  | optimum (deadline-aware DP) | 57.6 % | 0.0 | 100 % |
  | Health- and velocity-aware reshaping (ours) | 57.2 % | 0.5 | 99 % |
  | Shiro 2022 | 49.5 % | 8.2 | 86 % |
  | Health-aware A* | 37.9 % | 19.7 | 66 % |
  | Keszocze 2017 | 33.0 % | 24.6 | 57 % |
  | A* | 26.6 % | 31.0 | 46 % |

What this says
- On the fabricated chip's shape ours is 1.0 and 0.5 points from the best possible headline (98 % and 99 % of it),
  as on every square size from 30 x 30 to 90 x 90 (96-99 %, Exps 56, 137). The next best routers reach 70 % and
  86 %.

Files: `experiments/exp186_optimum_30x60.py`, `results/chip_size/SUMMARY_optimum_30x60.md`,
`results/chip_size/V-*-30x60_exact.npy`.

## 2026-12-29 (64): self-calibration on the 30 x 60 chip (Experiment 185); Holm 73 of 73

Track L-elfar-30x60-bm25 (frozen): L-elfar-30x60 with the sensor reading 0.25 low. Per-job success over 10 chips x
1,000 jobs:
  | sensor | ours | ours + self-calibration (window 500) | health-aware A* | calibrated minus ours (95 % CI, chips ahead) |
  |---|---|---|---|---|
  | correct | 31.5 % | 31.7 % | 22.9 % | +0.2 [-0.4, +0.8], 5/10 |
  | 0.25 low | 23.5 % | 31.5 % | 18.4 % | +8.0 [+7.1, +8.8], 10/10 |

What this says
- On the real chip's shape the low-reading sensor costs ours 8 points (31.5 to 23.5 %), and self-calibration with a
  500-attempt window brings it back exactly (31.5 %, +8.0 [+7.1, +8.8], 10/10 chips). With a correct sensor it
  costs nothing (+0.2 [-0.4, +0.8]).
- Exp 177 rerun with this claim: 73 of 73 hold; 184 of 184 in all.

Files: `medabench/tracks.py` (L-elfar-30x60-bm25), `medabench/tasks/L-elfar-30x60-bm25.json`,
`experiments/exp185_calibration_30x60.py`, `results/stale_health/SUMMARY_calibration_30x60.md`,
`results/benchmark/L-elfar-30x60*/`, `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (63): several droplets on the 30 x 60 chip (Experiment 184); Holm 72 of 72

Track M-hard-r-30x60 (frozen; `Track.width` now also in the walled multi-droplet tasks, square tracks unchanged):
M-hard-r on a 30 x 60 chip, 50 tasks per setting. Mean on time over all settings at the 2 x deadline:
  | router | 30 x 30 (frozen) | 30 x 60 |
  |---|---|---|
  | Joint-on-time, CBS limit 5 | 95.7 % (+2.0 [+0.9, +3.2]) | 97.8 % (+0.8 [-0.5, +2.0]) |
  | Joint planning (ours) | 93.8 % | 97.0 % |
  | Sequential reshaping (ours) | 68.6 % (-25.1 [-28.0, -22.2]) | 76.5 % (-20.5 [-24.2, -17.0]) |
  | Shiro 2022 (sequential) | 66.6 % (-27.1 [-30.1, -24.1]) | 76.0 % (-21.0 [-25.0, -17.2]) |
  | Health-aware A* (sequential) | 48.9 % (-44.9 [-48.1, -41.6]) | 55.5 % (-41.5 [-45.8, -37.2]) |
  
  Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.

What this says
- Joint planning's lead over the best sequential router holds on the real chip's shape: +20.5 [+17.0, +24.2] over
  sequential reshaping, against +25.1 on 30 x 30 (the intervals overlap). With twice the room every sequential
  router gains 6.6 to 9.4 points, so the gap narrows a little; the order is the same. The plan-choosing joint router is
  level with joint planning here (+0.8 [-0.5, +2.0]).
- Exp 177 rerun with these 3 claims: 72 of 72 hold; with Exps 100, 102, 139, 154 and 169, 183 of 183 claims hold.

Files: `medaroute/multi.py` (sample_task width), `medabench/tracks.py` (M-hard-r-30x60), `medabench/tasks/M-hard-r-30x60.json`,
`experiments/exp184_multi_30x60.py`, `results/m_hard/SUMMARY_multi_30x60.md`, `results/m_hard/M-hard-r*_rc_long.csv`,
`results/benchmark/M-hard-r-30x60/`, `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (62): chip life on the 30 x 60 chip (Experiment 183); Holm 69 of 69

Tracks L-simple-30x60 and L-elfar-30x60 (frozen; `Track.width` now also in `WearingChip` and the site placement, and
the square lifetime tracks' fingerprints are unchanged): six sites on a 30 x 60 chip, 10 chips x 1,000 jobs:
  | track | ours | health-aware A* | Shiro 2022 | A* |
  |---|---|---|---|---|
  | L-simple | 48.7 % | 38.9 % (ours +9.8 [+8.9, +10.8], 10/10) | 36.4 % (ours +12.3 [+11.0, +13.5], 10/10) | 20.6 % (ours +28.2 [+25.6, +30.6], 10/10) |
  | L-simple-30x60 | 50.8 % | 35.9 % (ours +14.9 [+12.7, +16.7], 10/10) | 31.9 % (ours +18.9 [+16.9, +20.9], 10/10) | 15.5 % (ours +35.3 [+32.4, +37.7], 10/10) |
  | L-elfar | 27.1 % | 23.4 % (ours +3.7 [+2.9, +4.5], 10/10) | 21.7 % (ours +5.5 [+4.7, +6.2], 10/10) | 10.8 % (ours +16.3 [+14.9, +17.9], 10/10) |
  | L-elfar-30x60 | 31.5 % | 22.9 % (ours +8.6 [+7.4, +9.9], 10/10) | 21.3 % (ours +10.2 [+9.1, +11.3], 10/10) | 10.1 % (ours +21.4 [+20.2, +22.4], 10/10) |

What this says
- On the real chip's shape the chip-life lead is larger than on 30 x 30 under both wear models: over health-aware
  A* +14.9 against +9.8 (mean-health wear) and +8.6 against +3.7 (Elfar's), ahead on 10/10 chips each. Ours gets
  more jobs out of the wider chip (50.8 / 31.5 %) while the others get fewer.
- Exp 177 rerun with these 6 claims: 69 of 69 hold; with Exps 100, 102, 139, 154 and 169, 180 of 180 claims hold.

Files: `medabench/tracks.py` (width in WearingChip and make_ports; L-*-30x60), `medabench/tasks/L-*-30x60.json`,
`experiments/exp183_life_30x60.py`, `results/chip_size/SUMMARY_life_30x60.md`, `results/benchmark/L-*-30x60/`,
`experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (61): the fabricated chip's shape, 30 x 60 (Experiment 182); Holm 63 of 63

Every track so far is square. The fabricated MEDA biochip in Liang et al. (TCAD 2020, Fig. 1) has 60 x 30
microelectrodes, and their simulations use a 30 x 60 chip. New `Track.width` (0 = square; square tracks draw exactly
as before) and boards V-soft-30x60, V-hard-30x60, V-soft-elfar-30x60, V-hard-elfar-30x60 (frozen), the five planners,
v1.0 scoring with each board's own tiers:
  ## V-soft
  
  | router | 30 x 30 (frozen) | 30 x 60 |
  |---|---|---|
  | Health- and velocity-aware reshaping (ours) | 47.1 % | 43.3 % |
  | Health-aware A* | 37.6 % | 30.7 % |
  | Shiro 2022 | 32.9 % | 27.3 % |
  | A* | 21.2 % | 13.3 % |
  | Keszocze 2017 | 21.2 % | 13.3 % |
  
  Kendall tau against the frozen board: 1.00
  Lead of our router over the next best: 30 x 30: +9.6 [+7.2, +11.9] vs Health-aware A*; 30 x 60: +12.7 [+10.3, +15.1] vs Health-aware A*
  
  ## V-hard
  
  | router | 30 x 30 (frozen) | 30 x 60 |
  |---|---|---|
  | Health- and velocity-aware reshaping (ours) | 52.1 % | 57.5 % |
  | Shiro 2022 | 48.1 % | 49.1 % |
  | Health-aware A* | 38.2 % | 38.1 % |
  | Keszocze 2017 | 37.9 % | 33.9 % |
  | A* | 31.1 % | 27.8 % |
  
  Kendall tau against the frozen board: 1.00
  Lead of our router over the next best: 30 x 30: +4.0 [+2.8, +5.2] vs Shiro 2022; 30 x 60: +8.4 [+6.8, +10.1] vs Shiro 2022
  
  ## V-soft-elfar
  
  | router | 30 x 30 (frozen) | 30 x 60 |
  |---|---|---|
  | Health- and velocity-aware reshaping (ours) | 46.4 % | 48.0 % |
  | Health-aware A* | 37.2 % | 26.7 % |
  | Shiro 2022 | 25.4 % | 14.0 % |
  | A* | 6.7 % | 2.3 % |
  | Keszocze 2017 | 6.7 % | 2.3 % |
  
  Kendall tau against the frozen board: 1.00
  Lead of our router over the next best: 30 x 30: +9.2 [+6.8, +11.7] vs Health-aware A*; 30 x 60: +21.3 [+15.7, +27.0] vs Health-aware A*
  
  ## V-hard-elfar
  
  | router | 30 x 30 (frozen) | 30 x 60 |
  |---|---|---|
  | Health- and velocity-aware reshaping (ours) | 30.9 % | 26.1 % |
  | Health-aware A* | 21.9 % | 14.8 % |
  | Shiro 2022 | 19.5 % | 12.9 % |
  | Keszocze 2017 | 8.7 % | 5.5 % |
  | A* | 7.1 % | 4.3 % |
  
  Kendall tau against the frozen board: 1.00
  Lead of our router over the next best: 30 x 30: +8.9 [+7.1, +10.7] vs Health-aware A*; 30 x 60: +11.3 [+9.5, +13.2] vs Health-aware A*

What this says
- On the real chip's shape the order of the five planners is the same as on 30 x 30 on all four boards (Kendall
  tau 1.00), and our lead is larger on every board: +12.7 (V-soft), +8.4 (V-hard), +21.3 (V-soft-elfar), +11.3
  (V-hard-elfar), against +4.0 to +9.6 on 30 x 30. The longer routes a 60-wide chip allows fit Exp 129 (the lead
  grows with route length).
- Exp 177 rerun with these 16 claims (ours against each other planner on the four boards): 63 of 63 hold; with
  Exps 100, 102, 139, 154 and 169, 174 of 174 claims hold.

Files: `medabench/tracks.py` (Track.width, V-*-30x60), `medabench/tasks/V-*-30x60.json`, `experiments/exp182_chip_30x60.py`,
`results/chip_size/SUMMARY_30x60.md`, `results/chip_size/*_rc_long.csv`, `results/benchmark/V-*-30x60/`,
`experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.
Source: Liang et al., IEEE TCAD 2020, Fig. 1 ("60x30 Microelectrodes", 1,800 cells) and its simulation set-up
("a 30 x 60 MEDA biochip"), read from the Duke CPSL copy (liang_tcad20.pdf); title and authors to be checked
against the published version before citing.

## 2026-12-29 (60): the lead by deadline on v1.0's own measure (Experiment 181)

Exps 132 and 144 measured the lead by deadline over every task some router meets at that deadline, which is not
v1.0's headline (V-hard-elfar at 1.5 T: +25.0 there against +8.9 on the headline). Here the same deadlines on the
headline (tiers from each deadline's results, medium + hard), five planners, lead over the next best router:
  | track | s = 1.25 | s = 1.5 | s = 2 | s = 3 |
  |---|---|---|---|---|
  | V-soft | +10.0 [+7.6, +12.4] vs Shiro 2022 (3 settings) | +9.6 [+7.2, +11.9] vs Health-aware A* (3 settings) | +7.3 [+4.7, +10.0] vs Health-aware A* (2 settings) | +6.2 [+3.5, +9.0] vs Health-aware A* (2 settings) |
  | V-soft-s60 | +22.2 [+18.5, +26.0] vs Shiro 2022 (2 settings) | +9.3 [+6.5, +12.2] vs Health-aware A* (2 settings) | +9.0 [+6.2, +12.0] vs Health-aware A* (2 settings) | +10.7 [+6.3, +15.0] vs Health-aware A* (1 settings) |
  | V-soft-s90 | +25.0 [+21.3, +28.8] vs Shiro 2022 (2 settings) | +16.7 [+12.0, +21.7] vs Health-aware A* (1 settings) | +12.0 [+9.0, +15.2] vs Health-aware A* (2 settings) | +16.7 [+12.0, +21.7] vs Health-aware A* (1 settings) |
  | V-hard | +4.3 [+3.0, +5.6] vs Shiro 2022 (5 settings) | +4.0 [+2.8, +5.2] vs Shiro 2022 (6 settings) | +0.3 [+0.1, +0.7] vs Shiro 2022 (4 settings) | +0.0 [+0.0, +0.0] vs Keszocze 2017 (4 settings) |
  | V-hard-s60 | +7.0 [+5.1, +8.9] vs Shiro 2022 (3 settings) | +8.2 [+6.5, +9.9] vs Shiro 2022 (5 settings) | +0.2 [+0.0, +0.5] vs Shiro 2022 (2 settings) | +0.0 [+0.0, +0.0] vs Keszocze 2017 (2 settings) |
  | V-hard-s90 | +5.2 [+3.0, +7.5] vs Shiro 2022 (2 settings) | +13.8 [+11.8, +15.9] vs Shiro 2022 (4 settings) | +0.0 [+0.0, +0.0] vs Shiro 2022 (2 settings) | +0.0 [+0.0, +0.0] vs Keszocze 2017 (2 settings) |
  | V-soft-elfar | +9.2 [+6.5, +12.0] vs Health-aware A* (2 settings) | +9.2 [+6.8, +11.7] vs Health-aware A* (3 settings) | +9.8 [+6.8, +13.0] vs Health-aware A* (2 settings) | +7.7 [+5.2, +10.3] vs Health-aware A* (2 settings) |
  | V-soft-elfar-s60 | +11.8 [+8.8, +15.0] vs Health-aware A* (2 settings) | +19.3 [+14.0, +24.7] vs Health-aware A* (1 settings) | +11.0 [+7.7, +14.3] vs Health-aware A* (2 settings) | +13.3 [+9.0, +17.7] vs Health-aware A* (1 settings) |
  | V-hard-elfar | +3.3 [-0.3, +7.3] vs Health-aware A* (1 settings) | +8.9 [+7.1, +10.7] vs Health-aware A* (5 settings) | +9.7 [+8.2, +11.3] vs Shiro 2022 (5 settings) | +3.2 [+2.2, +4.2] vs Shiro 2022 (4 settings) |
  | V-hard-elfar-s60 | no medium or hard setting | +11.8 [+9.7, +13.9] vs Health-aware A* (4 settings) | +23.1 [+20.3, +26.1] vs Shiro 2022 (3 settings) | +4.8 [+3.2, +6.7] vs Shiro 2022 (2 settings) |

What this says
- The conclusions of Exps 132 and 144 stand on the headline measure. On soft chips ours leads at every deadline and
  chip size (+6.2 to +25.0). On walled mean-health chips the lead vanishes at 2 x and looser (+0.0 to +0.3, level
  with Shiro 2022), and under Elfar's move model it holds there (+9.7 at 2 x, +3.2 at 3 x on 30 x 30).
- At 1.25 x few settings are medium or hard (one on V-hard-elfar, whose CI touches zero; none on V-hard-elfar-s60).
- `fig_robustness` now takes its deadline rows from this table, so every row is on the headline measure.

Files: `experiments/exp181_deadline_headline.py`, `results/chip_size/SUMMARY_deadline_headline.md`,
`experiments/make_figures.py`, `figures/fig_robustness.*`.

## 2026-12-29 (59): several droplets with a wrong move model (Experiment 180); Holm 47 of 47

Tracks M-hard-r-m07 / -m15 (frozen): M-hard-r (routable tasks, walls 2-8 %, 2 and 3 droplets, 100 tasks per setting)
with the true step success p ** 0.7 or p ** 1.5 while every router plans with p. Mean on time over all settings at
the 2 x deadline:
  | router | p ** 0.7 | p (frozen) | p ** 1.5 |
  |---|---|---|---|
  | Joint-on-time, CBS limit 5 | 98.2 % (+0.5 [-0.0, +1.1]) | 95.7 % (+2.0 [+0.9, +3.2]) | 77.9 % (+3.8 [+1.9, +5.6]) |
  | Joint planning (ours) | 97.7 % | 93.8 % | 74.1 % |
  | Sequential reshaping (ours) | 72.6 % (-25.1 [-28.1, -22.2]) | 68.6 % (-25.1 [-28.0, -22.2]) | 52.4 % (-21.8 [-24.9, -18.7]) |
  | Shiro 2022 (sequential) | 71.1 % (-26.6 [-29.6, -23.6]) | 66.6 % (-27.1 [-30.1, -24.1]) | 44.5 % (-29.6 [-33.0, -26.1]) |
  | Health-aware A* (sequential) | 53.5 % (-44.2 [-47.4, -41.0]) | 48.9 % (-44.9 [-48.1, -41.6]) | 34.5 % (-39.6 [-43.2, -35.9]) |
  
  Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks.

What this says
- Joint planning's lead over the best sequential router holds whichever way the model is wrong: +25.1 (easier),
  +25.1 (right), +21.8 (harder) over sequential reshaping, the closest. Choosing the joint plan by its on-time
  probability gains most when steps are harder than modelled (+3.8 [+1.9, +5.6]), where the deadline binds most.
- Exp 177 rerun with these 6 claims (joint against the three sequential routers on both tracks): 47 of 47 hold;
  with Exps 100, 102, 139, 154 and 169, 158 of 158 claims hold.

Files: `medabench/tracks.py` (move_exp in make_multi; M-hard-r-m07/-m15), `medabench/tasks/M-hard-r-m*.json`,
`experiments/exp180_model_mismatch_multi.py`, `results/m_hard/SUMMARY_model_mismatch_multi.md`,
`results/m_hard/M-hard-r*_mm_long.csv`, `results/benchmark/M-hard-r-m*/`, `experiments/exp177_holm_dec29.py`,
`results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (58): calibrating the move model too; telling the planner the true model (Experiment 179)

New routers (not published): `hv-calibrated2` estimates a sensor offset d (as before) and a move-model exponent k
(grid 0.5, 0.7, 1, 1.4, 2) together, per chip, window 500, and plans with p(d) ** k; `hv-known-k07` / `-k15` plan with
the true model of L-elfar-m07 / -m15 (p ** 0.7 / p ** 1.5). Per-job success over 10 chips x 1,000 jobs:
  | setting | ours | one offset (window 500) | offset + exponent | two minus one | two minus ours |
  |---|---|---|---|---|---|
  | correct sensor and model | 27.1 % | 27.8 % | 28.0 % | +0.2 [-0.3, +0.7], 6/10 | +0.9 [+0.2, +1.6], 9/10 |
  | true success p ** 0.7 | 37.2 % | 38.9 % | 39.8 % | +0.9 [+0.3, +1.4], 9/10 | +2.6 [+2.1, +3.2], 10/10 |
  | true success p ** 1.5 | 18.5 % | 18.4 % | 18.5 % | +0.1 [-0.3, +0.4], 6/10 | +0.0 [-0.5, +0.5], 4/10 |
  | sensor 0.25 low | 19.6 % | 27.8 % | 27.9 % | +0.1 [-0.5, +0.6], 6/10 | +8.3 [+7.8, +8.9], 10/10 |
  | sensor gain 0.5 | 19.0 % | 27.0 % | 27.1 % | +0.1 [-0.2, +0.5], 6/10 | +8.1 [+7.2, +9.1], 10/10 |
  
  | setting | ours told the true model | minus ours |
  |---|---|---|
  | true success p ** 0.7 | 38.9 % | +1.7 [+1.1, +2.3], 9/10 |
  | true success p ** 1.5 | 17.8 % | -0.6 [-1.0, -0.3], 1/10 |

What this says
- The second parameter is safe (+0.1 to +0.2 where the model is right) and adds +0.9 [+0.3, +1.4] over the one
  offset when steps are easier than modelled, about the gain of being told the true model (+1.7 over ours for
  the oracle, +2.6 for the two-parameter estimate).
- When steps are harder than modelled there is nothing for a calibrator to recover: planning with the true
  model is itself 0.6 points worse than planning with Elfar's p (-0.6 [-1.0, -0.3], 1/10 chips). Expected time,
  the planner's cost, is not the on-time optimum, so a truer model does not always give better choices. The
  remaining loss on L-elfar-m15 is the chips being harder, not ours deciding worse.

Files: `medabench/routers.py` (_PowProxy, hv-calibrated2, hv-known-k07/-k15), `medaroute/shapes.py` (p clipped at 0
before the exponent), `experiments/exp179_calibration_two.py`, `results/stale_health/SUMMARY_calibration_two.md`,
`results/benchmark/L-elfar*/hv-calibrated2.*`, `hv-known-k*.*`.

## 2026-12-29 (57): Holm extended to Exp 178: 41 of 41 hold (Experiment 177, rerun)

Exp 177 rerun with Exp 178's 18 claims added (ours against the four other planners on V-soft/V-hard-m07/-m15, and
against health-aware A* over chip life on L-simple-m07/-m15). All 41 hold, the narrowest being V-hard-m07 against
Shiro 2022 (+1.1 points). With Exps 100, 102, 139, 154 and 169: 152 of 152 claims hold.

Files: `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (55): Holm over the claims of Exps 172-176: 23 of 23 hold (Experiment 177)

Exp 100's one-sided shifted bootstrap, Holm over 23 claims: self-calibration beats ours under the four other wear
settings with the sensor 0.25 low (4) and after a sudden fault, window 500 (1); ours beats health-aware A* over chip
life with true step success p ** 0.7 and p ** 1.5 (2); ours beats each of the four other planners on the four
single-droplet Elfar boards with a wrong move model (16). All 23 hold (Holm p 0.0012 each; the smallest lead is
+2.4 points, L-elfar-m15).
- With Exps 100, 102, 139, 154 and 169: 134 of 134 claims hold.

Files: `experiments/exp177_holm_dec29.py`, `results/holm/SUMMARY_dec29b.md`.

## 2026-12-29 (54): the single-droplet lead under a wrong move model (Experiment 176)

Boards V-soft-elfar-m07/-m15 and V-hard-elfar-m07/-m15 (frozen): the Elfar boards with the true step success p ** 0.7
or p ** 1.5 while every router plans with p; the five planners, v1.0 scoring with each board's own tiers. Headline on
time (the columns use different tiers, so compare within a column, not across):
  ## V-soft-elfar
  
  | router | p ** 0.7 | p (frozen) | p ** 1.5 |
  |---|---|---|---|
  | Health- and velocity-aware reshaping (ours) | 40.9 % | 46.4 % | 34.8 % |
  | Health-aware A* | 32.7 % | 37.2 % | 25.0 % |
  | Shiro 2022 | 19.2 % | 25.4 % | 12.8 % |
  | A* | 5.1 % | 6.7 % | 2.0 % |
  | Keszocze 2017 | 5.1 % | 6.7 % | 2.0 % |
  
  Kendall tau against the frozen board: 1.00, 1.00
  Lead of our router over the next best: p ** 0.7: +8.2 [+5.8, +10.7] vs Health-aware A*; p: +9.2 [+6.8, +11.7] vs Health-aware A*; p ** 1.5: +9.8 [+6.8, +12.8] vs Health-aware A*
  
  ## V-hard-elfar
  
  | router | p ** 0.7 | p (frozen) | p ** 1.5 |
  |---|---|---|---|
  | Health- and velocity-aware reshaping (ours) | 46.2 % | 30.9 % | 13.4 % |
  | Health-aware A* | 34.5 % | 21.9 % | 9.9 % |
  | Shiro 2022 | 37.7 % | 19.5 % | 6.9 % |
  | Keszocze 2017 | 21.3 % | 8.7 % | 1.9 % |
  | A* | 16.9 % | 7.1 % | 1.7 % |
  
  Kendall tau against the frozen board: 0.80, 1.00
  Lead of our router over the next best: p ** 0.7: +8.5 [+6.7, +10.3] vs Shiro 2022; p: +8.9 [+7.1, +10.7] vs Health-aware A*; p ** 1.5: +3.6 [+1.8, +5.3] vs Health-aware A*

What this says
- Ours is first on all six boards and the order of the rest is unchanged except that Shiro 2022 passes health-aware
  A* on V-hard-elfar when steps are easier than modelled (Kendall tau 0.80). The lead holds at +8.2 to +9.8 on
  V-soft-elfar and +8.5 / +3.6 on V-hard-elfar; it is smallest when steps are harder than modelled on walled
  chips, where every router is low (ours 13.4 %).

Files: `medabench/tracks.py` (move_exp in make_single; V-*-elfar-m07/-m15), `medabench/tasks/V-*-elfar-m*.json`,
`experiments/exp176_model_mismatch_boards.py`, `results/stale_health/SUMMARY_model_mismatch_boards.md`,
`results/stale_health/*_mm_long.csv`, `results/benchmark/V-*-elfar-m*/`.

## 2026-12-29 (53): the lead and self-calibration under a wrong move model (Experiment 175)

Tracks L-elfar-m07 / -m15 (frozen; `Track.move_exp`, `FrontierChip(move_exp=...)`): L-elfar with a correct sensor, but
a step truly succeeds with probability p ** 0.7 or p ** 1.5, p being Elfar's frontier-set probability that every router
plans with. Per-job success over 10 chips x 1,000 jobs (brackets: 95 % CI over chips, chips ahead):
  | true step success | ours | + calibration (2,000) | + calibration (500) | health-aware A* | ours minus health-aware A* | calibration (500) minus ours |
  |---|---|---|---|---|---|---|
  | p ** 0.7 (easier than modelled) | 37.2 % | 39.0 % | 38.9 % | 32.6 % | +4.6 [+3.2, +5.6], 9/10 | +1.7 [+1.1, +2.4], 10/10 |
  | p (the model is right) | 27.1 % | 27.5 % | 27.8 % | 23.4 % | +3.7 [+2.9, +4.5], 10/10 | +0.7 [+0.1, +1.2], 8/10 |
  | p ** 1.5 (harder than modelled) | 18.5 % | 18.3 % | 18.4 % | 16.0 % | +2.4 [+1.6, +3.2], 9/10 | -0.1 [-0.4, +0.2], 3/10 |

What this says
- Ours leads health-aware A* whichever way the move model is wrong (+4.6 when steps are easier than modelled, +2.4
  when harder; +3.7 when right), so the main claim does not rest on Elfar's model being exact.
- Self-calibration absorbs part of an optimistic error in the model (+1.7, 10/10 chips) and is neutral under a
  pessimistic one (-0.1). Its single additive offset probably cannot mimic p ** 1.5, which lowers good electrodes
  little and poor ones a lot. It never costs anything here.

Files: `medaroute/shapes.py` (move_exp), `medabench/tracks.py` (Track.move_exp, L-elfar-m07/-m15),
`medabench/tasks/L-elfar-m07.json`, `-m15.json`, `experiments/exp175_model_mismatch.py`,
`results/stale_health/SUMMARY_model_mismatch.md`, `results/benchmark/L-elfar-m07/`, `-m15/`.

## 2026-12-29 (52): a 500-attempt calibration window is safe on every sensor tested (Experiment 174)

hv-calibrated-chip-w500-e8 against the default hv-calibrated-chip (window 2,000) on 12 L-elfar sensor tracks, per-job
success over 10 chips x 1,000 jobs, paired over chips:
  | sensor | track | ours | window 2,000 | window 500 | 500 minus 2,000 (95 % CI) | chips 500 ahead |
  |---|---|---|---|---|---|---|
  | correct | L-elfar | 27.1 % | 27.5 % | 27.8 % | +0.3 [-0.3, +0.8] | 7/10 |
  | 0.25 high | L-elfar-bp25 | 27.4 % | 26.8 % | 27.2 % | +0.5 [+0.1, +0.8] | 7/10 |
  | 0.1 low | L-elfar-bm10 | 25.6 % | 27.6 % | 27.7 % | +0.1 [-0.4, +0.7] | 3/10 |
  | 0.25 low | L-elfar-bm25 | 19.6 % | 27.7 % | 27.8 % | +0.1 [-0.3, +0.5] | 4/10 |
  | 0.4 low | L-elfar-bm40 | 17.5 % | 27.9 % | 27.7 % | -0.2 [-0.6, +0.1] | 4/10 |
  | N(-0.25, 0.15) per electrode | L-elfar-bm25-sd15 | 20.8 % | 26.8 % | 27.1 % | +0.2 [-0.5, +0.9] | 6/10 |
  | N(0, 0.2) per electrode | L-elfar-sd20 | 25.7 % | 26.6 % | 26.5 % | -0.1 [-0.5, +0.4] | 4/10 |
  | drifting to 0.4 low | L-elfar-drift | 25.4 % | 27.6 % | 27.4 % | -0.2 [-0.6, +0.1] | 2/10 |
  | correct, then 0.25 low after job 150 | L-elfar-step | 22.8 % | 27.2 % | 28.0 % | +0.8 [+0.4, +1.2] | 8/10 |
  | gain 0.7 | L-elfar-x07 | 19.7 % | 27.6 % | 27.5 % | -0.1 [-0.4, +0.2] | 4/10 |
  | gain 0.5 | L-elfar-x05 | 19.0 % | 26.8 % | 27.0 % | +0.2 [-0.2, +0.7] | 6/10 |
  | 1-bit | L-elfar-b1 | 17.8 % | 25.6 % | 25.2 % | -0.4 [-1.0, +0.2] | 4/10 |

What this says
- The shorter window is within -0.4 to +0.8 points of the default on all 12 sensors. It is ahead with a CI clear of
  zero on the sudden fault (+0.8 [+0.4, +1.2]) and the sensor reading 0.25 high (+0.5 [+0.1, +0.8]), and behind with
  a CI clear of zero nowhere. A 500-attempt window is the better default for a v1.1 calibrated router; the
  published `hv-calibrated-chip` keeps 2,000 so that earlier results reproduce.

Files: `experiments/exp174_window_500.py`, `results/stale_health/SUMMARY_window_500.md`,
`results/benchmark/L-elfar*/hv-calibrated-chip-w500-e8.*`.

## 2026-12-29 (51): a sensor that fails suddenly; a shorter calibration window recovers faster (Experiment 173)

Track L-elfar-step (frozen): L-elfar with the health sensor correct for each chip's first 150 jobs, then reading 0.25
low; 10 chips x 1,000 jobs, per-job success:
  | router | whole life | jobs 1-150 | 151-200 | 201-250 | 251-300 | 301-400 | 401-1000 |
  |---|---|---|---|---|---|---|---|
  | ours | 22.8 % | 97.4 % | 55.6 % | 41.2 % | 24.2 % | 15.5 % | 0.9 % |
  | ours + self-calibration (window 2,000) | 27.2 % | 97.6 % | 70.2 % | 63.6 % | 42.2 % | 26.0 % | 2.0 % |
  | ours + self-calibration, window 500 | 28.0 % | 98.1 % | 79.0 % | 68.0 % | 44.0 % | 25.5 % | 2.0 % |
  | health-aware A* | 19.9 % | 94.5 % | 52.2 % | 27.4 % | 15.0 % | 7.7 % | 0.4 % |
  | ours, sensor always correct (L-elfar) | 27.1 % | 97.4 % | 80.4 % | 62.0 % | 39.0 % | 22.9 % | 1.9 % |
- Calibrated minus ours, whole life: +4.5 [+3.8, +5.1] (window 2,000), +5.3 [+4.6, +6.1] (window 500), 10/10 chips.
- Window 500 minus window 2,000: jobs 151-200 +8.8 [+4.8, +12.8] (8/10 chips), jobs 151-250 +6.6 [+3.8, +9.5]
  (10/10), whole life +0.8 [+0.4, +1.2].
- Window 500 with a correct sensor (L-elfar): 27.8 %, +0.3 [-0.3, +0.8] against window 2,000 and +0.7 [+0.1, +1.2]
  against ours (8/10 chips); on a steady fault or a slow drift the two windows are within 0.2 points (Exp 158).

What this says
- After a sudden fault, ours alone drops from 80 to 56 % in the next 50 jobs. With self-calibration it recovers to
  the correct-sensor level, but the default window of 2,000 attempts lags for about 50 jobs (70 % against 80 %).
  A window of 500 attempts closes most of that gap (79 %) and costs nothing on a correct, steady or drifting
  sensor, so 500 is the better default. Over the whole life both stay at or above the correct-sensor level.

Files: `medabench/tracks.py` (Track.bias_step, L-elfar-step), `medabench/tasks/L-elfar-step.json`,
`experiments/exp173_sudden_fault.py`, `results/stale_health/SUMMARY_sudden_fault.md`,
`results/benchmark/L-elfar-step/`, `results/benchmark/L-elfar/hv-calibrated-chip-w500-e8.*`.

## 2026-12-29 (50): first figures for the main findings (backlog T3)

`experiments/make_figures.py` rebuilds nine figures (PNG at 200 dpi and PDF, in `figures/`) from stored results only:
- `fig_chip_size`: lead of ours against chip side, V-soft (vs health-aware A*) and V-hard (vs Shiro 2022), with
  95 % CIs (Exp 143's table): +4.5 / +3.0 at 20 x 20 up to +16.7 / +13.8 at 90 x 90.
- `fig_route_length`: lead against the task's least time T, pooled over 30, 60 and 90 (Exp 129's table).
- `fig_chip_life`: per-job success over 1,000 jobs in 25-job bins, L-simple and L-elfar, ours, health-aware A*,
  Shiro 2022 and A* (results/benchmark; whole-life means in the legend).
- `fig_self_calibration`: chip-life success on L-elfar under six sensors (correct, 0.25 low, 0.4 low, per-electrode,
  drifting, gain 0.5), ours, ours + self-calibration and health-aware A* (Exps 148-156).
- `fig_droplets`: joint planning's lead over sequential reshaping by droplet count (means +11.8, +26.9, +32.7 for
  2, 3, 4 droplets over 18, 17, 3 settings) and against crowding (Exp 142's table).
- `fig_ablation`: main effects of health, speed and shape (Exp 35's 2 x 2 x 2 ablation) on V-soft and V-hard
  under both move models, with 95 % CIs; every part helps everywhere, health most on V-soft, shape most on V-hard.
- `fig_sudden_fault` (added with Exp 173): success per 25-job bin when the sensor fails at job 150, ours, with
  self-calibration (windows 2,000 and 500) and ours with a correct sensor.
- `fig_robustness` (added with Exp 178): our lead over the next best router with 95 % CIs on V-soft and V-hard,
  across chip sizes (Exp 143), deadlines under both move models (Exps 132, 144) and a wrong move model under both
  (Exps 176, 178). The deadline rows count every task some router meets at that deadline, the others v1.0's
  headline tiers, so the two kinds of row are not on one scale (V-hard-elfar at 1.5 T: +25.0 against +8.9).
- `fig_bioassays` (added with Exp 187): bioassay chip life, runs before the first late run, mean over 20 chips
  with 95 % bootstrap CIs, on 24 x 24 and 30 x 60, the four planners.
Colours follow one fixed order (ours blue, health-aware A* orange, Shiro 2022 green, A* yellow).

## 2026-12-29 (49): self-calibration holds under every wear rate and depth tested (Experiment 172)

Tracks L-elfar-w05/-w2/-t35/-t79-bm25 (frozen): Exps 103-104's wear variants with the sensor reading 0.25 low;
per-job success over 10 chips x 1,000 jobs:
  | wear | ours, correct sensor | ours, 0.25 low | self-calibrating, 0.25 low | calibrated minus ours (95 % CI) |
  |---|---|---|---|---|
  | twice as fast | 13.8 % | 10.1 % | 14.2 % | +4.1 [+3.8, +4.5], 10/10 chips |
  | Elfar's rates | 27.1 % | 19.6 % | 27.7 % | +8.1 [+7.5, +8.8], 10/10 |
  | half as fast | 53.0 % | 37.8 % | 53.7 % | +15.9 [+15.0, +16.9], 10/10 |
  | tau 0.3-0.5 (deeper) | 15.6 % | 11.1 % | 15.7 % | +4.6 [+4.1, +5.0], 10/10 |
  | tau 0.7-0.9 (shallower) | 60.3 % | 44.0 % | 62.1 % | +18.1 [+17.1, +19.2], 10/10 |

What this says
- Under every wear setting the self-calibrating router reaches (or slightly passes) the correct-sensor level, ahead
  on every chip. The fault costs most on chips that wear slowly or shallowly, probably because electrodes spend long in
  the partly-worn band that a low reading pushes towards "dead"; there calibration is worth +16 to +18 points.

Files: `medabench/tracks.py` (L-elfar-*-bm25 wear variants), `medabench/tasks/L-elfar-*-bm25.json`,
`experiments/exp172_calibration_wear.py`, `results/stale_health/SUMMARY_calibration_wear.md`, `results/benchmark/L-elfar-*-bm25/`.

## 2026-12-29 (48): self-calibration extends to joint planning of several droplets (Experiment 171)

New multi-droplet router `joint-on-time-fast-calibrated` (`medabench/multi.py`): joint-on-time-fast planning on the
sensed health shifted by one chip-wide offset, estimated from the outcomes of every droplet's attempts exactly as
hv-calibrated-chip does (grid -0.5 to +0.5, last 2,000 attempts, update every 8); one router object per chip.
Exp 170's replay (two droplets per job, L-elfar chips, sensor 0.25 low, 500 jobs; `CAL=1 TRACK=L-elfar-bm25`):
  | router | sensor 0.25 low | jobs 1-100 | 101-200 | 201-300 | correct sensor (Exp 167) |
  |---|---|---|---|---|---|
  | joint-on-time-fast-calibrated | 39.4 % | 99.7 % | 77.3 % | 19.0 % | |
  | joint-on-time-fast | 33.6 % | 98.9 % | 61.5 % | 7.6 % | 39.5 % |
Calibrated minus plain: +5.8 [+5.1, +6.5], ahead on 10/10 chips.

What this says
- Learning the offset from all droplets' moves gives the joint planner back the whole chip-life loss of a
  low-reading sensor (39.4 % against 39.5 % with a correct sensor). The calibration step works the same way for one
  droplet and for several, so it can sit under any health-aware planner (with Exp 157).
- With a correct sensor (`CAL=1`, L-elfar) it costs nothing: 39.5 % against 39.5 % (+0.0 [-0.5, +0.4], 5/10 chips).

Files: `medabench/multi.py` (JointOnTimeFastCalibrated), `experiments/exp167_multi_life.py` (CAL),
`results/multi_life/L-elfar-bm25/calibrated/`, `results/multi_life/calibrated/`.

## 2026-12-29 (47): a low-reading sensor costs joint planning as much as single-droplet routing (Experiment 170)

Exp 167's two-droplet chip-life replay on L-elfar-bm25 (sensor 0.25 low; `TRACK=L-elfar-bm25`):
  | router | correct sensor (Exp 167) | sensor 0.25 low | joint minus this, 0.25 low (95 % CI over chips) |
  |---|---|---|---|
  | joint-on-time-fast | 39.5 % | 33.6 % | |
  | sequential reshaping | 38.0 % | 32.0 % | +1.6 [+1.0, +2.3], 9/10 chips |
  | sequential health-aware A* | 32.0 % | 28.2 % | +5.4 [+4.3, +6.4], 10/10 chips |

What this says
- The fault costs joint planning 5.9 points and sequential reshaping 6.0, so the joint-planning gain is unaffected
  but the chip-life loss is as large as with one droplet; a multi-droplet version of self-calibration (sharing one
  chip offset with the joint planner) is the natural next step and is not built yet.

Files: `experiments/exp167_multi_life.py` (TRACK), `results/multi_life/L-elfar-bm25/`.

## 2026-12-29 (46): the claims added after Exp 139 survive a Holm correction (Experiment 169)

Exp 100's one-sided shifted bootstrap, Holm over 20 claims (the 20th, the self-calibrating joint planner against
the plain one with a low-reading sensor, Exp 171, added after that experiment): ours against the four published planners on the
60 x 60 Elfar boards (8), joint planning against the three sequential routers on M-hard-r-s60 (3), joint against
both sequential routers over a chip's life with two and three droplets (4), and ours + self-calibration against
health-aware A* + self-calibration on four sensors (4). All 20 hold (Holm p 0.0010 each); the smallest effect is
+1.5 points (two droplets over a chip's life).
- With Exps 100, 102, 139 and 154: 111 of 111 claims hold.

Files: `experiments/exp169_holm_late.py`, `results/holm/SUMMARY_late.md`.

## 2026-12-29 (45): with three droplets per job the joint-planning gain over a chip's life triples (Experiment 168)

Exp 167's replay with three droplets per job (all six sites in use every job: three starts and three goals),
300 jobs per chip (`K=3 python experiments/exp167_multi_life.py`):
  | router | all 300 jobs | jobs 1-100 | 101-200 | 201-300 | joint minus this (95 % CI over chips) |
  |---|---|---|---|---|---|
  | joint-on-time-fast | 42.7 % | 97.4 % | 30.4 % | 0.3 % | |
  | sequential reshaping | 37.9 % | 86.7 % | 26.8 % | 0.2 % | +4.8 [+3.3, +6.0], 9/10 chips |
  | sequential health-aware A* | 31.3 % | 79.9 % | 13.8 % | 0.1 % | +11.4 [+10.4, +12.5], 10/10 chips |

What this says
- With three droplets the joint-planning gain over a chip's life rises from +1.5 (two droplets, Exp 167) to +4.8
  points, and +10.7 in the first 100 jobs, when the chip is fresh and conflicts rather than wear decide; as with
  the M tracks (Exp 142), the gain follows the number of droplets. Three droplets per job use the chip up within
  about 200 jobs.

Files: `experiments/exp167_multi_life.py` (K), `results/multi_life/k3/`.

## 2026-12-29 (44): two droplets per job over a chip's life (Experiment 167)

`MultiActuator` and `run_multi` take an optional wear hook (called after every attempt; earlier multi-droplet
results reproduce exactly, checked on M-hard-r). Replay on L-elfar's 10 chips, six sites and Elfar wear: every job
moves two droplets at once between two disjoint site pairs (from the chip's own random stream), deadline 2 x the
larger least time; 500 jobs per chip. Per-job on-time success:
  | router | all 500 jobs | jobs 1-100 | 101-200 | 201-300 | joint minus this (95 % CI over chips) |
  |---|---|---|---|---|---|
  | joint-on-time-fast | 39.5 % | 99.7 % | 78.5 % | 18.3 % | |
  | sequential reshaping | 38.0 % | 96.8 % | 73.3 % | 18.9 % | +1.5 [+1.1, +1.9], 10/10 chips |
  | sequential health-aware A* | 32.0 % | 95.4 % | 57.2 % | 7.0 % | +7.5 [+6.3, +8.6], 10/10 chips |

What this says
- With two droplets on six well-separated sites the droplets seldom meet, so joint planning adds only 1.5 points
  over sequential reshaping (ahead on every chip); the bigger gap is health- and shape-aware routing against
  health-aware A* (+6.0 between the two sequential routers). Two droplets per job also wear the chip faster:
  joint planning is on time in 18.3 % of jobs 201-300, against 50.5 % for ours with one droplet per job (Exp 164).
- In line with Exp 142: the joint-planning gain needs droplets that compete for space.

Files: `medabench/multi.py` (wear hook), `experiments/exp167_multi_life.py`, `results/multi_life/`.

## 2026-12-29 (43): ours reshapes about once or twice per task (Experiment 166)

On the tasks every one of the five planners delivers, mean reshapes and mean time per task:
  | track | tasks | ours | Shiro 2022 | Keszocze 2017 | health-aware A* | A* |
  |---|---|---|---|---|---|---|
  | V-soft | 2106 | 0.85 / 89 | 0.71 / 105 | 0.00 / 117 | 0.00 / 95 | 0.00 / 117 |
  | V-hard | 1085 | 0.87 / 74 | 0.94 / 77 | 0.19 / 82 | 0.00 / 80 | 0.00 / 85 |
  | V-soft-elfar | 821 | 0.98 / 63 | 0.70 / 79 | 0.00 / 101 | 0.00 / 67 | 0.00 / 101 |
  | V-hard-elfar | 1066 | 1.51 / 88 | 0.94 / 111 | 0.18 / 137 | 0.00 / 95 | 0.00 / 141 |
  | V-hard 90 x 90 | 925 | 1.79 / 225 | 1.75 / 236 | 0.59 / 257 | 0.00 / 257 | 0.00 / 276 |
(reshapes / time steps)

What this says
- Ours is the fastest on every board on the same tasks, with about one reshape per task on 30 x 30 chips (1.5 under
  Elfar's model with walls, 1.8 on 90 x 90), close to Shiro 2022's count. The gain does not come from reshaping
  much more often; it comes from choosing where to reshape with the health map. (Each reshape is one move in the
  executor; its wear is counted in the chip-life tracks, where ours still leads.)

Files: `experiments/exp166_reshape_count.py`, `results/chip_size/SUMMARY_reshapes.md`.

## 2026-12-29 (42): per-task self-calibration on 60 x 60 chips is still mixed (Experiment 165, mixed)

Tracks V-soft-elfar-s60-bm25 and V-hard-elfar-s60-bm25 (frozen; Exp 140's 60 x 60 Elfar boards with the sensor
reading 0.25 low). hv-calibrated (offset estimate per task, as in Exp 147) on the biased and correct tracks, on the
correct tracks' headline settings:
  | track | sensor | ours | self-calibrating | health-aware A* | calibrated minus ours | minus health-aware A* |
  |---|---|---|---|---|---|---|
  | V-soft-elfar-s60 | correct | 49.7 % | 46.7 % | 30.3 % | -3.0 [-6.0, -0.3] | +16.3 |
  | V-soft-elfar-s60 | 0.25 low | 46.3 % | 45.3 % | 29.0 % | -1.0 [-5.0, +3.0] | +16.3 |
  | V-hard-elfar-s60 | correct | 24.3 % | 23.4 % | 12.6 % | -0.9 [-2.2, +0.3] | +10.8 |
  | V-hard-elfar-s60 | 0.25 low | 15.4 % | 20.2 % | 9.9 % | +4.7 [+3.0, +6.6] | +10.2 |

What this says
- Longer routes do not make a per-task estimate reliable: it still costs up to 3 points with a correct sensor and
  gains only where the fault hurts most (walls, +4.7). Exp 147's reading holds on large chips; the estimate needs
  to live across tasks (per chip, Exps 148-158). Without walls a low reading costs ours only 3.4 points here, much
  less than on chip life, because these chips' health is mostly 0 or 1.

Files: `medabench/tracks.py` (V-*-elfar-s60-bm25), `medabench/tasks/V-*-elfar-s60-bm25.json`,
`experiments/exp165_calibration_large_chip.py`, `results/stale_health/SUMMARY_calibration_large.md`,
`results/stale_health/V-*-elfar-s60*_cal_long.csv`, `results/benchmark/V-*-elfar-s60*/`.

## 2026-12-29 (41): self-calibration pays from the first hundred jobs, most in mid-life (Experiment 164)

Per-job success, hv-calibrated-chip minus ours, by 100-job block (10 chips):
  | track | 1-100 | 101-200 | 201-300 | 301-400 | 401-500 | 501-600 |
  |---|---|---|---|---|---|---|
  | L-elfar (correct sensor) | +0.3 | -0.1 | +2.4 | +1.9 | -0.6 | +0.2 |
  | L-elfar-bm25 (0.25 low) | +11.2 | +27.1 | +23.9 | +11.5 | +4.2 | +1.7 |
  | L-elfar-bm40 (0.4 low) | +15.5 | +31.0 | +28.3 | +17.8 | +7.8 | +2.0 |
(ours alone with the sensor 0.25 low: 88.3 % in jobs 1-100, 30.0 % in jobs 201-300.)

What this says
- The estimate is useful within the first hundred jobs (+11 to +16 points), so a chip does not have to be run
  long before calibration helps; the gain is largest in jobs 101-300, where worn electrodes make the route choice
  matter most, and fades once the sites are worn out (Exp 135).

Files: `experiments/exp164_calibration_by_age.py`, `results/stale_health/SUMMARY_calibration_age.md`.

## 2026-12-29 (40): the learned Elfar 2023 router with a faulty sensor (Experiment 163)

Rebuilt Elfar 2023 policy (Exp 34) on L-elfar with a correct sensor, reading 0.25 low, gain 0.5 and 1 bit; per-job
success, 10 chips x 1,000 jobs:
  | sensor | Elfar 2023 (learned) | health-aware A* | ours | ours + self-calibration |
  |---|---|---|---|---|
  | correct | 9.0 % | 23.4 % | 27.1 % | 27.5 % |
  | 0.25 low | 8.0 % | 19.2 % | 19.6 % | 27.7 % |
  | gain 0.5 | 6.5 % | 11.1 % | 19.0 % | 26.8 % |
  | 1 bit | 8.0 % | 19.6 % | 17.8 % | 25.6 % |

What this says
- The learned policy is far below the planners whatever the sensor and loses 1.0-2.5 points to a faulty one; it
  was trained on a correct sensor and has no way to notice the fault. Self-calibrated ours is 3-4 x its chip life
  under every sensor.

Files: `experiments/exp163_learned_faulty_sensor.py`, `results/stale_health/SUMMARY_learned_sensor.md`,
`results/benchmark/L-elfar-{bm25,x05}/elfar2023.*`.

## 2026-12-29 (39): regression check after today's code changes (Experiment 162)

Every analysis script of today that reads stored results (Exps 127-134, 138-161; not the replays 135-137, which
re-simulate for 5-25 minutes) was re-run on the current code (with the sensor bias, gain, drift and hidden-defect
options and the calibrating routers added). All 32 ran without error and every summary file they write is byte for
byte unchanged (git shows no difference). The new options default to off, and the frozen fingerprints of every
earlier track are unchanged (no task file changed).

## 2026-12-29 (38): over a chip's life, a defect belief still does not help (Experiment 161, negative)

`WearingChip.set_hidden` and Track `hidden` for chip life: a fixed 3 % of the electrodes (sites spared) are dead but
read as their wear alone would make them. Track L-elfar-h03, frozen. New `hv-defect-posterior-chip`: Exp 160's
belief kept across the chip's jobs. Per-job success, 10 chips x 1,000 jobs:
  | track | ours | defect belief (per chip) | health-aware A* | belief minus ours | chips ahead |
  |---|---|---|---|---|---|
  | L-elfar | 27.1 % | 27.0 % | 23.4 % | -0.1 [-0.7, +0.4] | 4/10 |
  | L-elfar-h03 | 23.9 % | 22.7 % | 20.5 % | -1.2 [-1.8, -0.7] | 1/10 |

What this says
- Sensor-missed defects cost ours 3.2 points of chip life and health-aware A* 2.9; ours keeps its lead (+3.4).
  Even with thousands of attempts the belief loses 1.2 points, probably because it is updated against the
  readings of partly worn electrodes and so also blames worn-but-working electrodes (not checked electrode by
  electrode). Unlike a
  constant sensor offset (Exps 148-158), per-electrode defects are not worth modelling with this move model; the
  paper can say so and leave it.

Files: `medabench/tracks.py` (set_hidden; L-elfar-h03), `medabench/tasks/L-elfar-h03.json`,
`medabench/routers.py` (per_chip belief; HVDefectPosteriorChip), `experiments/exp161_defects_life.py`,
`results/stale_health/SUMMARY_defects_life.md`, `results/benchmark/L-elfar*/hv-defect-posterior-chip.*`.

## 2026-12-29 (37): a per-electrode defect belief does not help either (Experiment 160, negative)

New router `hv-defect-posterior`: ours with a per-electrode probability (prior 2 %) that an electrode is a dead
electrode the sensor misses, updated by Bayes' rule after every attempt from the electrodes the move adds (one
electrode at a time, the others as read); it plans on reading x P(alive) and re-plans once an electrode of a
failing move is more likely dead than alive (re-planning after every failure was too slow on dense chips).
On Exp 159's tracks and the defect-free boards:
  | track | ours | defect posterior | health-aware A* | posterior minus ours |
  |---|---|---|---|---|
  | V-soft-elfar | 46.4 % | 46.2 % | 37.2 % | -0.2 [-1.4, +1.0] |
  | V-soft-elfar-h03 | 38.9 % | 36.8 % | 29.0 % | -2.1 [-3.7, -0.6] |
  | V-hard-elfar | 30.9 % | 30.6 % | 21.9 % | -0.3 [-0.9, +0.3] |
  | V-hard-elfar-h03 | 25.0 % | 24.3 % | 18.7 % | -0.7 [-1.3, -0.1] |

What this says
- Within one task there are too few attempts per electrode to tell a dead electrode from bad luck, and acting on
  the belief sends the droplet on detours that cost more than the defects do. With Exp 159 this closes the
  hidden-defect line for single tasks: ours as it is keeps its lead, and the defect cost is shared by every router.
  A belief carried over a chip's life (as self-calibration is) would see far more attempts; not tried.

Files: `medabench/routers.py` (HVDefectPosterior), `experiments/exp160_defect_posterior.py`,
`results/stale_health/SUMMARY_defect_posterior.md`, `results/benchmark/V-*-elfar*/hv-defect-posterior.*`.

## 2026-12-29 (36): defects the sensor misses cost every router alike; marking them after failures does not help (Experiment 159, partly negative)

New hidden defects (`FrontierChip(hidden=, hidden_reads=)`, Track field `hidden`): a share of the working
electrodes is dead (true health 0) but reads as before; start and goal footprints are spared. Tracks
V-soft-elfar-h03 and V-hard-elfar-h03 (3 %), frozen. New router `hv-failaware`: ours, which after n failures of the
same move with (1 - p)^n < 0.01 (n >= 3) marks the electrodes that move adds as dead and re-plans. v1.0 scoring on
the unbiased boards' headline settings:
  | track | ours | failure-aware | health-aware A* | Shiro 2022 | A* | ours minus health-aware A* | failure-aware minus ours |
  |---|---|---|---|---|---|---|---|
  | V-soft-elfar | 46.4 % | | 37.2 % | 25.4 % | 6.7 % | +9.2 [+6.8, +11.7] | |
  | V-soft-elfar-h03 | 38.9 % | 38.3 % | 29.0 % | 20.7 % | 4.4 % | +9.9 [+7.2, +12.6] | -0.6 [-1.2, -0.0] |
  | V-hard-elfar | 30.9 % | | 21.9 % | 19.5 % | 7.1 % | +8.9 [+7.1, +10.7] | |
  | V-hard-elfar-h03 | 25.0 % | 24.9 % | 18.7 % | 16.2 % | 5.7 % | +6.3 [+4.7, +8.1] | -0.1 [-0.3, +0.1] |

What this says
- 3 % hidden dead electrodes cost every router 6-8 points, ours included, and ours keeps its lead (+9.9 and +6.3
  over health-aware A*). Under Elfar's move model a step succeeds with the mean health of the electrodes it adds,
  so one dead electrode in a 3- or 4-electrode frontier lowers the odds but rarely blocks the step; ours still
  delivers almost every droplet.
- Marking all the electrodes a failing move adds does not help (-0.6 and -0.1 points): it cannot tell which one is
  dead, so it also discards healthy ones. A per-electrode posterior from every move that touched an electrode is
  the obvious refinement; not built.

Files: `medaroute/shapes.py` (hidden defects), `medabench/tracks.py` (hidden; V-*-elfar-h01, -h03; h03 frozen),
`medabench/routers.py` (HVFailAware), `medabench/tasks/V-*-elfar-h03.json`, `experiments/exp159_hidden_defects.py`,
`results/stale_health/SUMMARY_hidden.md`, `results/benchmark/V-*-elfar-h03/`.

## 2026-12-29 (35): self-calibration hardly depends on its settings (Experiment 158)

Variants of hv-calibrated-chip with the window (most recent move attempts used) at 500 / 2,000 / 8,000 and the
update every 2 / 8 / 32 attempts, on L-elfar-bm25 and L-elfar-drift; per-job success, minus the default
(window 2,000, every 8), 95 % CI over 10 chips:
  | settings | sensor 0.25 low | drifting sensor |
  |---|---|---|
  | default | 27.7 % | 27.6 % |
  | window 500 | +0.1 [-0.3, +0.5] | -0.2 [-0.6, +0.1] |
  | window 8,000 | -0.3 [-0.6, -0.1] | -0.5 [-0.7, -0.3] |
  | every 32 | +0.0 [-0.3, +0.3] | -0.3 [-0.6, -0.0] |
  | every 2 | +0.1 [-0.4, +0.4] | -0.1 [-0.3, +0.2] |

What this says
- Every setting is within 0.5 points of the default. A very long window is slightly worse, most with the drifting
  sensor (it keeps old evidence); nothing needs tuning per chip. The default stays.
- Cost: scoring 10 chips x 1,000 jobs with 4 processes took 96.6 s for hv-calibrated-chip against 85.6 s for ours
  on L-elfar (95.8 against 105.8 s on L-elfar-bm25; wall-clock, other jobs running), so the overhead is within the
  run-to-run spread of these timings.

Files: `medabench/routers.py` (hv-calibrated-chip-w*-e* variants), `experiments/exp158_calibration_settings.py`,
`results/stale_health/SUMMARY_calibration_settings.md`, `results/benchmark/L-elfar-{bm25,drift}/hv-calibrated-chip-w*`.

## 2026-12-29 (34): self-calibration is a general add-on; it also rescues health-aware A* (Experiment 157)

`HVCalibrated` now takes the planner's step cost as a class attribute (hv-calibrated-chip's results reproduce
exactly, checked); new `health-astar-calibrated-chip`: health-aware A* (fixed shape, cost 1 / p) with the same
per-chip offset estimate. L-elfar tracks, per-job success, calibrated minus plain (95 % CI over 10 chips):
  | sensor | health-aware A* | + calibration | difference | ours | + calibration | difference |
  |---|---|---|---|---|---|---|
  | correct | 23.4 % | 23.9 % | +0.5 [+0.2, +0.9] | 27.1 % | 27.5 % | +0.4 [-0.3, +1.0] |
  | 0.25 low | 19.2 % | 24.0 % | +4.8 [+4.3, +5.2] | 19.6 % | 27.7 % | +8.1 [+7.5, +8.8] |
  | gain 0.5 | 11.1 % | 23.1 % | +12.1 [+11.3, +12.9] | 19.0 % | 26.8 % | +7.8 [+6.9, +8.6] |
  | 1 bit | 19.6 % | 21.3 % | +1.7 [+1.2, +2.3] | 17.8 % | 25.6 % | +7.8 [+6.9, +8.8] |

What this says
- The calibration step is independent of the planner: health-aware A* with it gets back to its correct-sensor
  level under every faulty sensor (23.1-24.0 % against 23.4 %). The two contributions add up: ours with
  calibration stays 3.6-4.3 points ahead of calibrated health-aware A* under every sensor, so the routing gain is
  not an artefact of how either reads the sensor.

Files: `medabench/routers.py` (plan_cost; HealthAStarCalibratedChip), `experiments/exp157_calibration_astar.py`,
`results/stale_health/SUMMARY_calibration_astar.md`, `results/benchmark/L-elfar*/health-astar-calibrated-chip.*`.

## 2026-12-29 (33): an additive offset also corrects a wrong sensor gain (Experiment 156)

New sensor gain (`FrontierChip(scale=)`, Track field `scale`): every reading multiplied by it before clipping and
rounding. Tracks L-elfar-x07 and L-elfar-x05 (gain 0.7 and 0.5), frozen; 10 chips x 1,000 jobs, per-job success:
  | sensor gain | ours | ours, midpoint | self-calibrating | health-aware A* | calibrated minus ours | minus midpoint |
  |---|---|---|---|---|---|---|
  | 1.0 | 27.1 % | 27.8 % | 27.5 % | 23.4 % | +0.4 [-0.3, +1.0] | -0.2 |
  | 0.7 | 19.7 % | 22.7 % | 27.6 % | 19.1 % | +7.8 [+7.3, +8.4] | +4.9 [+4.3, +5.5] |
  | 0.5 | 19.0 % | 19.1 % | 26.8 % | 11.1 % | +7.8 [+6.9, +8.6] | +7.6 [+7.0, +8.3] |

What this says
- The router's error model is one additive offset, yet a multiplicative gain error is corrected almost fully
  (27.6 and 26.8 % against 27.1 % with a correct sensor), probably because the electrodes that matter for routing
  sit in a narrow band of health where a gain error looks like an offset. The midpoint rule, which assumes only
  rounding, does not help with a gain error (19.1 % at 0.5).

Files: `medaroute/shapes.py` (sensor gain), `medabench/tracks.py` (scale; L-elfar-x07, -x05),
`medabench/tasks/L-elfar-x0*.json`, `experiments/exp156_calibration_gain.py`,
`results/stale_health/SUMMARY_calibration_gain.md`, `results/benchmark/L-elfar-x0*/`.

## 2026-12-29 (32): with a noisy (zero-mean) sensor, self-calibration is level with the midpoint rule (Experiment 155)

hv-calibrated-chip on L-elfar-n05/-n10/-n20 (every reading gets fresh N(0, sigma) noise, Exp 55); per-job success:
  | noise | ours | ours, midpoint | self-calibrating | health-aware A* | calibrated minus ours | minus midpoint |
  |---|---|---|---|---|---|---|
  | 0 | 27.1 % | 27.8 % | 27.5 % | 23.4 % | +0.4 [-0.3, +1.0] | -0.2 [-0.8, +0.3] |
  | 0.05 | 27.1 % | 27.8 % | 27.5 % | 23.8 % | +0.5 [-0.1, +1.0] | -0.3 |
  | 0.10 | 26.6 % | 27.5 % | 27.5 % | 23.4 % | +0.9 [+0.4, +1.4] | -0.1 |
  | 0.20 | 26.0 % | 26.3 % | 26.5 % | 22.4 % | +0.5 [-0.1, +1.0] | +0.3 [-0.2, +0.7] |

What this says
- Zero-mean noise costs little (at most 1.1 points at sigma 0.2), and neither a learned offset nor the midpoint
  rule gains much; the two are level everywhere. Self-calibration matters where the error has a direction (Exps
  148-153), and is harmless where it does not.

Files: `experiments/exp155_calibration_noise.py`, `results/stale_health/SUMMARY_calibration_noise.md`,
`results/benchmark/L-elfar-n*/hv-calibrated-chip.*`.

## 2026-12-29 (31): every self-calibration claim survives a Holm correction (Experiment 154)

"hv-calibrated-chip beats ours" on the ten tracks with a faulty or coarse sensor (L-elfar -bm40, -bm25, -bm10,
-bm25-sd15, -sd20, -drift, -b1; A-pcr/A-invitro/A-protein-c20-bm25), Exp 100's one-sided shifted bootstrap over
chips, Holm over the ten: all hold. Largest Holm p: A-protein-c20-bm25 +0.20 runs (p 0.032), L-elfar-sd20 +0.9
points (0.0019); all others 0.0005. (On L-elfar-b1 the comparison is with ours planning on the bin's lower edge;
against the midpoint rule it is level, Exp 153.)

Files: `experiments/exp154_holm_calibration.py`, `results/holm/SUMMARY_calibration.md`.

## 2026-12-29 (30): with a 1-bit sensor, self-calibration finds the midpoint correction by itself (Experiment 153)

L-elfar-b1 (L-elfar with a 1-bit sensor), 10 chips x 1,000 jobs, per-job success:
  | router | per-job success | self-calibrating minus this (95 % CI over chips) |
  |---|---|---|
  | ours (plans on the bin's lower edge) | 17.8 % | +7.8 [+6.9, +8.8], 10/10 chips |
  | ours with the bin midpoint (Exp 49) | 25.3 % | +0.3 [-0.6, +1.2], 4/10 |
  | self-calibrating (per chip) | 25.6 % | |
  | health-aware A* | 19.6 % | +6.0 [+4.6, +7.2] |
  | health-aware A* with the midpoint | 21.4 % | +4.1 [+2.7, +5.3] |

What this says
- A 1-bit reading is a sensor that reads low by up to half a bin. Without being told the sensor's resolution, the
  self-calibrating router learns an offset from its moves that does as well as the hand-made midpoint rule
  (level, CI includes 0). So one mechanism covers both the quantisation loss (Exps 49, 113) and the
  miscalibration loss (Exps 146-152).

Files: `experiments/exp153_calibration_1bit.py`, `results/stale_health/SUMMARY_calibration_1bit.md`,
`results/benchmark/L-elfar-b1/hv-calibrated-chip.*`.

## 2026-12-29 (29): self-calibration follows a drifting sensor (Experiment 152)

New Track field `bias_drift` (`WearingChip.refresh`, called once after every job, adds it to the sensor offset).
Track L-elfar-drift (frozen): L-elfar with the reading 0.0004 lower after every job (0 at the start, 0.1 low by
job 250, 0.4 low by job 1,000). Per-job success by block:
  | track | router | jobs 1-250 | 251-500 | 501-750 | whole life |
  |---|---|---|---|---|---|
  | L-elfar | ours | 86.9 % | 20.3 % | 1.1 % | 27.1 % |
  | L-elfar | self-calibrating (per chip) | 87.7 % | 21.1 % | 1.3 % | 27.5 % |
  | L-elfar-drift | ours | 85.2 % | 15.7 % | 0.4 % | 25.4 % |
  | L-elfar-drift | self-calibrating (per chip) | 86.9 % | 21.9 % | 1.6 % | 27.6 % |
  | L-elfar-drift | health-aware A* | 78.8 % | 10.5 % | 0.3 % | 22.4 % |
Calibrated minus ours over the life: +2.3 [+1.5, +3.0], 10/10 chips (unbiased L-elfar: +0.4).

What this says
- Because the estimate uses only the most recent 2,000 move attempts, it follows a sensor that drifts by 0.4 over
  the chip's life: the self-calibrating router keeps the unbiased chip's success in every block (21.9 % against
  21.1 % in jobs 251-500), while ours loses 4.6 points there. Drift costs less than a constant offset here because
  most of the chip's useful life is over before the offset grows large (Exp 135).

Files: `medabench/tracks.py` (bias_drift; L-elfar-drift), `medabench/tasks/L-elfar-drift.json`,
`experiments/exp152_drifting_sensor.py`, `results/stale_health/SUMMARY_drift.md`, `results/benchmark/L-elfar-drift/`.

## 2026-12-29 (28): self-calibration on the published bioassays (Experiment 151)

`ElfarChip` (bioassays) takes the sensor bias; tracks A-pcr/A-invitro/A-protein-c20-bm25 (frozen; Exp 66's 20-chip
assay tracks with the sensor reading 0.25 low). Chip life in runs before the first late run:
  | assay | sensor | ours | self-calibrating (per chip) | health-aware A* | calibrated minus ours | chips ahead / level |
  |---|---|---|---|---|---|---|
  | PCR | unbiased | 13.2 | 13.3 | 11.5 | +0.1 [-0.2, +0.4] | 5 / 13 |
  | PCR | 0.25 low | 10.2 | 13.2 | 10.4 | +2.9 [+2.4, +3.5] | 20 / 0 |
  | in-vitro | unbiased | 3.0 | 3.0 | 3.0 | +0.0 | 0 / 20 |
  | in-vitro | 0.25 low | 2.3 | 3.0 | 2.5 | +0.7 [+0.5, +0.9] | 14 / 6 |
  | protein | unbiased | 2.0 | 2.0 | 2.0 | +0.0 | 0 / 20 |
  | protein | 0.25 low | 1.8 | 2.0 | 1.5 | +0.2 [+0.1, +0.4] | 4 / 16 |

What this says
- On the real assays a low-reading sensor takes ours below health-aware A* on PCR (10.2 against 10.4 runs);
  self-calibration restores the unbiased chip life on all three assays (13.2, 3.0, 2.0 runs) and changes nothing
  with an unbiased sensor (no chip worse). The result of Exps 148-150 carries to the bioassay tracks.

Files: `medabench/bioassay.py` (ElfarChip bias), `medabench/tracks.py` (A-*-c20-bm25), `medabench/tasks/A-*-c20-bm25.json`,
`experiments/exp151_calibration_assays.py`, `results/stale_health/SUMMARY_calibration_assays.md`,
`results/benchmark/A-*-c20-bm25/`, `results/benchmark/A-*-c20/hv-calibrated-chip.*`.

## 2026-12-29 (27): self-calibration with per-electrode sensor errors (Experiment 150)

New Track field `bias_sd`: each electrode's reading is off by a fixed amount drawn from N(bias, bias_sd) for the
chip (`WearingChip`; `FrontierChip` takes an array bias). Tracks L-elfar-bm25-sd15 (N(-0.25, 0.15)) and
L-elfar-sd20 (N(0, 0.2)), frozen; 10 chips x 1,000 jobs, per-job success:
  | reading error | ours | self-calibrating (per chip) | health-aware A* | calibrated minus ours | chips ahead |
  |---|---|---|---|---|---|
  | none | 27.1 % | 27.5 % | 23.4 % | +0.4 [-0.3, +1.0] | 7/10 |
  | -0.25 everywhere | 19.6 % | 27.7 % | 19.2 % | +8.1 [+7.5, +8.8] | 10/10 |
  | N(-0.25, 0.15) per electrode | 20.8 % | 26.8 % | 18.4 % | +6.0 [+5.4, +6.7] | 10/10 |
  | N(0, 0.2) per electrode | 25.7 % | 26.6 % | 22.4 % | +0.9 [+0.2, +1.5] | 9/10 |

What this says
- One chip-wide offset still removes most of a low average error when electrodes differ (+6.0 of the 6.3 points
  lost), and does no harm, even a little good, when the errors average zero. What is left (about 0.5-1 point
  below the unbiased chip) is the per-electrode spread, which a single offset cannot learn; a per-region or
  per-electrode estimate is the next step if the paper wants it.
- Ours stays ahead of health-aware A* under every sensor error tested; with self-calibration the lead is +4.1 to
  +8.5 points (difference of the means).

Files: `medaroute/shapes.py` (array bias), `medabench/tracks.py` (bias_sd; L-elfar-bm25-sd15, L-elfar-sd20),
`medabench/tasks/L-elfar-*sd*.json`, `experiments/exp150_calibration_per_electrode.py`,
`results/stale_health/SUMMARY_calibration_per_electrode.md`, `results/benchmark/L-elfar-*sd*/`.

## 2026-12-29 (26): per-chip self-calibration holds from -0.4 to +0.25 sensor offset (Experiment 149)

Tracks L-elfar-bm40, -bm10 and -bp25 (frozen; L-elfar with the sensor reading -0.4, -0.1, +0.25 off), with Exp 148's
-0.25 and the unbiased L-elfar; per-job success over 10 chips x 1,000 jobs:
  | sensor offset | ours | self-calibrating (per chip) | health-aware A* | calibrated minus ours (95 % CI) | chips ahead |
  |---|---|---|---|---|---|
  | -0.40 | 17.5 % | 27.9 % | 13.8 % | +10.4 [+9.6, +11.4] | 10/10 |
  | -0.25 | 19.6 % | 27.7 % | 19.2 % | +8.1 [+7.5, +8.8] | 10/10 |
  | -0.10 | 25.6 % | 27.6 % | 22.8 % | +2.0 [+1.5, +2.4] | 10/10 |
  | 0 | 27.1 % | 27.5 % | 23.4 % | +0.4 [-0.3, +1.0] | 7/10 |
  | +0.25 | 27.4 % | 26.8 % | 21.0 % | -0.7 [-1.2, -0.2] | 2/10 |

What this says
- The self-calibrating router keeps 26.8-27.9 % at every offset tested, flat to within about 1 point, while ours
  falls to 17.5 % with a sensor 0.4 low and health-aware A* to 13.8 %. Its only cost is 0.7 points when the sensor
  reads high, which costs ours nothing anyway. A sensor that reads low by 0.1, a modest miscalibration, already
  costs ours 1.5 points that self-calibration recovers.
- The method claim stands for constant offsets on one wear model; noise that drifts or differs per electrode is
  not tested.

Files: `medabench/tracks.py` (L-elfar-bm10, -bp25, -bm40), `medabench/tasks/L-elfar-b*.json`,
`experiments/exp149_calibration_bias_sizes.py`, `results/stale_health/SUMMARY_calibration_sizes.md`,
`results/benchmark/L-elfar-b*/`.

## 2026-12-29 (25): carried across a chip's life, the offset estimate removes a biased sensor's whole cost (Experiment 148)

`hv-calibrated` now stores, for each attempt, the outcome's log-likelihood under every grid offset as predicted at
that moment (identical results on V tracks, checked); new `hv-calibrated-chip` keeps those attempts (last 2,000)
and its estimate across the tasks of a chip. Track L-elfar-bm25 (frozen): L-elfar's chips, sites and jobs with the
health sensor reading 0.25 low (`WearingChip` and `make_lifetime` take the bias; every frozen track unchanged):
  | router | per-job success | successful jobs per chip | minus ours (95 % CI over chips) |
  |---|---|---|---|
  | ours | 19.6 % | 196 | |
  | hv-calibrated (per task) | 22.8 % | 228 | +3.2 [+2.7, +3.6], 10/10 chips |
  | hv-calibrated-chip | 27.7 % | 277 | +8.1 [+7.5, +8.8], 10/10 chips |
  | health-aware A* | 19.2 % | 192 | -0.4 [-1.3, +0.7] |
With an unbiased sensor (L-elfar): ours 27.1 %, hv-calibrated-chip 27.5 % (+0.4 [-0.3, +1.0], 7/10 chips).

What this says
- A low-reading sensor takes ours from 27.1 % to 19.6 % over a chip's life, down to health-aware A*'s level.
  Estimating the offset from the droplet's own moves, and keeping the estimate for the whole chip, gives back all of
  it (27.7 %), and costs nothing when the sensor is right. Per task (Exp 147) there are too few moves to estimate it
  well; per chip there are thousands.
- A candidate method contribution beyond the routing cost: health-aware routing that calibrates its own sensor
  from move outcomes. Only one bias size and one wear model tested so far.

Files: `medabench/routers.py` (HVCalibrated, HVCalibratedChip), `medabench/tracks.py` (WearingChip bias,
L-elfar-bm25), `medabench/tasks/L-elfar-bm25.json`, `experiments/exp148_calibrated_life.py`,
`results/stale_health/SUMMARY_calibrated_life.md`, `results/benchmark/L-elfar-bm25/`, `results/benchmark/L-elfar/hv-calibrated-chip.*`.

## 2026-12-29 (24): a router that corrects a biased sensor itself recovers half the under-reading loss (Experiment 147, mixed)

New router `hv-calibrated` (`medabench/routers.py`): ours planning on the reading shifted by d (d = 0 at the start of
each task); every 8 move attempts it re-estimates d on a grid in [-0.5, 0.5] by the likelihood of the attempts seen
so far (Bernoulli outcome under the predicted step probability) and re-plans from where the droplet is if d moved.
On Exp 146's tracks, same headline settings:
  | track | sensor | ours | self-calibrating | self-calibrating minus ours | minus health-aware A* |
  |---|---|---|---|---|---|
  | V-soft-elfar | unbiased | 46.4 % | 45.6 % | -0.9 [-1.9, +0.1] | +8.3 |
  | V-soft-elfar | +0.25 | 45.6 % | 44.4 % | -1.1 [-2.1, -0.2] | +7.9 |
  | V-soft-elfar | -0.25 | 41.2 % | 42.6 % | +1.3 [-0.3, +2.9] | +4.8 |
  | V-hard-elfar | unbiased | 30.9 % | 29.3 % | -1.5 [-2.5, -0.6] | +7.4 |
  | V-hard-elfar | +0.25 | 30.5 % | 29.7 % | -0.7 [-1.5, +0.1] | +7.5 |
  | V-hard-elfar | -0.25 | 22.7 % | 26.5 % | +3.8 [+2.5, +5.2] | +7.0 |

What this says
- Under a pessimistic sensor on walled chips, estimating the offset from the droplet's own moves gives back 3.8 of
  the 8.2 points lost (Exp 146), and the self-calibrating router keeps a +7 lead over health-aware A* under every
  sensor. The price is 0.7-1.5 points when the sensor is unbiased or optimistic (a few tasks pay for wrong early
  estimates from too few moves).
- Not a default: use it only where the sensor is suspected to read low. A per-chip estimate carried across tasks
  (more moves, less noise) is the obvious next step and fits the chip-life tracks.

Files: `medabench/routers.py` (HVCalibrated), `experiments/exp147_self_calibrating.py`,
`results/stale_health/SUMMARY_calibrated.md`, `results/stale_health/*_cal_long.csv`,
`results/benchmark/V-*-elfar*/hv-calibrated.*`.

## 2026-12-29 (23): a biased health sensor; under-reading costs most, ours stays ahead (Experiment 146)

New `bias` on the frontier model (`FrontierChip`, Track field): every health reading is shifted before clipping and
rounding to 3 bits; execution uses true health. Tracks V-soft-elfar and V-hard-elfar -bp25 (reads +0.25: worn
electrodes look healthier) and -bm25 (reads -0.25), same tasks and executor, frozen. v1.0 scoring on the unbiased
board's headline settings:
  | track | sensor | ours | health-aware A* | Shiro 2022 | ours minus health-aware A* | ours minus Shiro 2022 |
  |---|---|---|---|---|---|---|
  | V-soft-elfar | unbiased | 46.4 % | 37.2 % | 25.4 % | +9.2 [+6.8, +11.7] | +21.0 |
  | V-soft-elfar | +0.25 | 45.6 % | 36.6 % | 25.4 % | +9.0 [+6.4, +11.4] | +20.1 |
  | V-soft-elfar | -0.25 | 41.2 % | 37.8 % | 25.4 % | +3.4 [+0.8, +6.1] | +15.8 |
  | V-hard-elfar | unbiased | 30.9 % | 21.9 % | 19.5 % | +8.9 [+7.1, +10.7] | +11.4 |
  | V-hard-elfar | +0.25 | 30.5 % | 22.2 % | 19.5 % | +8.3 [+6.6, +10.0] | +11.0 |
  | V-hard-elfar | -0.25 | 22.7 % | 19.5 % | 19.5 % | +3.2 [+1.4, +5.0] | +3.2 [+1.3, +5.1] |

What this says
- Reading health too high hardly matters (within 0.8 points): the 3-bit sensor already rounds down, and a
  too-hopeful map still ranks electrodes in the right order. Reading it too low costs ours 5 points without walls
  and 8 with walls, probably because electrodes that still work read as dead and the planner detours (not
  checked move by move); health-aware A* changes by -2.4 to +0.6 points. Ours stays significantly ahead of every
  router under both biases.
- Practical note for the paper: a calibrated or optimistic health reading is safer than a pessimistic one, in line
  with the bin-midpoint result (Exps 49, 113).

Files: `medaroute/shapes.py` (FrontierChip bias), `medabench/tracks.py` (bias; V-*-elfar-bp25, -bm25),
`medabench/tasks/V-*-elfar-b?25.json`, `experiments/exp146_sensor_bias.py`, `results/stale_health/SUMMARY_bias.md`,
`results/benchmark/V-*-elfar-b?25/`.

## 2026-12-29 (22): under Elfar's model the health-blind routers also lose droplets (Experiment 145)

Exp 131's breakdown on V-soft-elfar and V-hard-elfar, 30 x 30 and 60 x 60 pooled, tasks some router delivers on
time (on time / late / not delivered within the 10 x delivery budget):
  | router | soft, T < 80 | soft, T >= 160 | walls, T < 80 | walls, T >= 160 |
  |---|---|---|---|---|
  | ours | 93.2 / 6.8 / 0.0 % | 100.0 / 0.0 / 0.0 % | 85.8 / 14.2 / 0.0 % | 93.5 / 6.5 / 0.0 % |
  | health-aware A* | 82.4 / 17.6 / 0.0 % | 82.6 / 17.4 / 0.0 % | 63.4 / 28.8 / 7.8 % | 32.3 / 41.9 / 25.8 % |
  | Shiro 2022 | 64.6 / 27.6 / 7.8 % | 52.2 / 21.7 / 26.1 % | 58.3 / 41.3 / 0.4 % | 6.5 / 93.5 / 0.0 % |
  | A* | 30.7 / 53.6 / 15.8 % | 37.0 / 30.4 / 32.6 % | 22.7 / 68.7 / 8.6 % | 0.0 / 71.0 / 29.0 % |
(long-route bins hold 46 soft and 31 walled tasks; all bins in the summary file.)

What this says
- Under the mean-health model nearly every failure was a late arrival (Exp 131). Under Elfar's model the planners
  that ignore health also lose droplets outright on soft chips (Shiro 2022 8-26 %, A* 16-33 %), and on walled chips
  Shiro 2022 is late on 94 % of the long routes. Ours never loses a droplet on either model. This is why the
  walled-chip lead survives loose deadlines here (Exp 144).

Files: `experiments/exp145_late_or_lost_elfar.py`, `results/chip_size/SUMMARY_late_or_lost_elfar.md`.

## 2026-12-29 (21): under Elfar's move model the deadline limit of Exp 132 disappears (Experiment 144)

Exp 132's analysis (every task some router delivers on time at s x T, ours minus the best other router at that s,
paired bootstrap 95 % CI) on the Elfar-model boards at 30 x 30 and 60 x 60:
  | track | s = 1.25 | s = 1.5 | s = 2 | s = 3 |
  |---|---|---|---|---|
  | V-soft-elfar 30 | +21.5 | +12.1 | +7.3 | +4.7 [+3.4, +6.0] |
  | V-soft-elfar 60 | +25.9 | +13.5 | +7.8 | +5.6 [+4.3, +6.9] |
  | V-hard-elfar 30 | +13.8 [+5.3, +22.2] | +25.0 | +23.2 [+20.7, +25.9] | +9.6 [+8.1, +11.3] (Shiro 2022) |
  | V-hard-elfar 60 | +23.2 [+5.4, +39.3] | +43.1 | +30.3 [+27.4, +33.3] | +10.3 [+8.6, +12.1] (Shiro 2022) |
(next best is health-aware A* in every cell except V-hard-elfar at 3 x.)

What this says
- On the mean-health boards Shiro 2022 catches ours on walled chips once the deadline is 2 x or looser (Exp 132).
  Under Elfar's model, where a move succeeds only if the frontier electrodes fire and the health is read by a
  3-bit sensor, a health-blind planner keeps failing moves however long it is given, and ours leads by +23 to +30
  points at 2 x and +10 at 3 x on walled chips. So the limit belongs to the mean-health model; on the more
  realistic model the claim holds at every deadline tested. The paper should report both.

Files: `experiments/exp144_deadline_elfar.py`, `results/chip_size/SUMMARY_deadline_elfar.md`.

## 2026-12-29 (20): one scaling table (Experiment 143)

From stored results only (`results/chip_size/SUMMARY_scaling.md`):
  | setting | small chip | large chip(s) |
  |---|---|---|
  | V-soft, single droplet, lead over health-aware A* | 20: +4.5, 30: +9.6 | 45: +10.7, 60: +9.3, 90: +16.7 [+12.0, +21.7] |
  | V-hard, single droplet, lead over Shiro 2022 | 20: +3.0, 30: +4.0 | 45: +8.7, 60: +8.2, 90: +13.8 [+11.8, +15.9] |
  | ours' share of the exact optimum (V-soft / V-hard) | 30: 98 / 99 % | 60: 96 / 99 %, 90: 98 / 99 % |
  | chip life, per-job success over health-aware A* (L-simple / L-elfar) | 30: +9.8 / +3.7 | 60: +16.4 / +6.1 |
  | bioassay chip life, runs over health-aware A* (PCR / in-vitro / protein) | 24: +1.7 / +0.1 / +0.0 | 48: +2.9 / +0.5 / +1.0 |
  | several droplets, walls 6-8 %, joint minus sequential reshaping | 30: +30.2 [+26.0, +34.5] | 60: +18.5 [+13.5, +24.0] |

What this says
- Every single-droplet, chip-life and bioassay lead is larger on the largest chip tested than on the smallest, and
  ours stays at 96-99 % of the optimum. The growth is not monotone step by step without walls (V-soft 45: +10.7,
  60: +9.3), because each size is scored on its own headline settings; the paper should state the end points and
  the trend, not a law.
- The multi-droplet lead is the exception: with the same droplets it is smaller on the larger chip (Exps 141-142).

Files: `experiments/exp143_scaling_table.py`, `results/chip_size/SUMMARY_scaling.md`.

## 2026-12-29 (19): joint planning's lead follows the number of droplets, not area crowding (Experiment 142)

Every setting of the stored multi-droplet tracks (M-2to1, M-k4, M-hard, M-hard-r, M-hard-r2 on 30 x 30, M-hard-r-s60),
on time at 2 x, joint planning minus sequential reshaping, against crowding = droplet area / free electrodes:
- Spearman rho over all 43 settings -0.08 [-0.40, +0.26]; over the 38 settings where the better of the two is on
  time at least 20 % of the time (on the others nobody can deliver) +0.31 [-0.02, +0.56]. Area crowding explains
  little.
- By droplet count (those 38 settings): 2 droplets +11.8 points (18 settings), 3 droplets +26.9 (17), 4 droplets
  +32.7 (3). Walled tracks: 2 droplets +14.6 on 30 x 30 and +13.0 on 60 x 60; 3 droplets +32.6 and +24.0.

What this says
- The lead is set mainly by how many droplets must share the chip, and only partly by how much room they have:
  with two droplets the chip size makes no difference, with three the larger chip removes about a quarter of the
  lead. This refines Exp 141's reading ("crowding"): the paper should state the lead per droplet count.

Files: `experiments/exp142_crowding.py`, `results/m_hard/SUMMARY_crowding.md`.

## 2026-12-29 (18): with the same droplets on a 60 x 60 chip, joint planning's lead shrinks but stays large (Experiment 141)

Track M-hard-r-s60 (frozen): M-hard-r (routable tasks only) with walls 6 and 8 % on a 60 x 60 chip, 2 or 3
droplets, 50 tasks per setting (at 10-12 % walls almost no 60 x 60 task is routable, so M-hard-r2's levels could
not be used). v1.0 multi-droplet scoring; every setting falls in the easy tier, so per setting (on time at 2 x):
  | setting | health-aware A* (seq.) | Shiro 2022 (seq.) | sequential reshaping | joint planning | joint-on-time-fast |
  |---|---|---|---|---|---|
  | 2 droplets, 6 % | 48.0 % | 88.0 % | 86.0 % | 100.0 % | 100.0 % |
  | 2 droplets, 8 % | 16.0 % | 82.0 % | 86.0 % | 98.0 % | 98.0 % |
  | 3 droplets, 6 % | 26.0 % | 86.0 % | 84.0 % | 100.0 % | 100.0 % |
  | 3 droplets, 8 % | 6.0 % | 68.0 % | 64.0 % | 96.0 % | 96.0 % |
Mean over the four settings against joint planning: sequential reshaping -18.5 [-24.0, -13.5], Shiro 2022
-17.5 [-22.5, -12.5], health-aware A* -74.5. Same settings on 30 x 30 (Exp 115): sequential reshaping 79 / 75 /
46 / 38 % against joint 92 / 92 / 94 / 81 %.

What this says
- Joint planning delivers 96-100 % on time on the larger chip and is ahead of every sequential router in every
  setting. Its lead over sequential reshaping falls from about +30 points on 30 x 30 to +18.5 on 60 x 60 with the
  same number of droplets, because the droplets meet less often on a larger chip; the gain from joint planning is
  a gain from coordination and scales with crowding (as Exps 63 and 97 found with more droplets), not with size.
- Health-aware A* with a fixed shape falls further (24 %): on a large walled chip a fixed-shape droplet is
  blocked more often.

Files: `medabench/tracks.py` (M-hard-r-s60), `medabench/tasks/M-hard-r-s60.json`, `experiments/exp141_m_hard_s60.py`,
`results/m_hard/SUMMARY_M-hard-r-s60.md`, `results/m_hard/M-hard-r-s60_long.csv`, `results/benchmark/M-hard-r-s60/`.
Scoring time on this track (4 processes): joint-on-time-fast 577 s, joint planning 993 s, sequential reshaping 132 s.

## 2026-12-29 (17): under Elfar's move model the lead also grows on a 60 x 60 chip (Experiment 140)

Tracks V-soft-elfar-s60 and V-hard-elfar-s60 (frozen): the Elfar-model boards (frontier move model, 3-bit sensor) on
a 60 x 60 chip, the five planners, v1.0 protocol with each set's own tiers:
  | router | V-soft-elfar 30 / 60 | V-hard-elfar 30 / 60 |
  |---|---|---|
  | ours | 46.4 / 49.7 % | 30.9 / 24.3 % |
  | health-aware A* | 37.2 / 30.3 % | 21.9 / 12.6 % |
  | Shiro 2022 | 25.4 / 11.7 % | 19.5 / 10.4 % |
  | A* / Keszocze 2017 | 6.7 / 0.3 % | 7.1-8.7 / 2.1-2.6 % |
Ranking identical (Kendall tau 1.00). Lead over health-aware A*: soft +9.2 to +19.3 [+14.0, +24.7], walls +8.9 to
+11.8 [+9.7, +13.9].

What this says
- The growth of the lead with chip size (Exp 127) is not a feature of the mean-health model: under Elfar's model
  it roughly doubles without walls and grows by a third with walls. Health-blind planners nearly vanish on the
  larger chip (A* 0.3 % without walls).

Files: `medabench/tracks.py` (V-soft-elfar-s60, V-hard-elfar-s60), `medabench/tasks/V-*-elfar-s60.json`,
`experiments/exp140_elfar_large.py`, `results/chip_size/SUMMARY_elfar_s60.md`, `results/benchmark/V-*-elfar-s60/`.

## 2026-12-29 (16): every claim added today survives a Holm correction (Experiment 139)

Exp 100's one-sided shifted bootstrap (20,000 resamples) for "ours beats router X" on the tracks added today, Holm
over all 37 claims together: V-soft/V-hard at 60 x 60 and 90 x 90 against the four published planners (tasks
resampled within headline settings, own tiers; 16 claims), L-simple/L-elfar-s60 and -3k against health-aware A*,
Shiro 2022 and A* (per-chip mean success, chips resampled; 12), A-*-s48-c20 against the same three (chip life in
runs, chips resampled; 9).
- 37 of 37 hold (every raw p at the floor 1/20,001; Holm p 0.0019). Smallest effects: L-elfar-3k +1.2 points over
  health-aware A* (averaged over all 3,000 jobs, two thirds of them after every chip has stopped working),
  A-invitro-s48 +0.5 runs. On A-protein-s48 the difference is +1 run on every chip, so the bootstrap is degenerate;
  a sign test gives p = 2^-20 for that claim.
- With Exp 100 (34 board claims) and Exp 102 (10 chip-life claims), 81 of 81 "ours beats X" claims hold.

Files: `experiments/exp139_holm_new.py`, `results/holm/SUMMARY_dec29.md`.

## 2026-12-29 (15): the published bioassays on a 48 x 48 chip (Experiment 138)

`make_bioassay` takes the chip side from the new Track field `assay_size` (0 = 24 for every frozen A track; their
fingerprints are unchanged). Tracks A-pcr/A-invitro/A-protein-s48 (5 chips, the A tracks' runs) and -s48-c20
(20 chips, 40 / 15 / 15 runs, past every chip's life), frozen; the assay layout scales with the chip. Metric of
Exp 66: runs before the first late run (chip life); ours against the next best (health-aware A* everywhere),
paired bootstrap over chips:
  | assay, 20 chips | ours | health-aware A* | Shiro 2022 | A* | ours minus health-aware A* |
  |---|---|---|---|---|---|
  | PCR, 24 x 24 | 13.2 | 11.5 | 9.8 | 7.7 | +1.7 [+1.1, +2.3], ahead on 14/20 |
  | PCR, 48 x 48 | 19.6 | 16.6 | 12.9 | 8.4 | +2.9 [+2.4, +3.5], ahead on 20/20 |
  | in-vitro, 24 x 24 | 3.0 | 3.0 | 2.5 | 1.9 | +0.1 [+0.0, +0.1], 1/20 |
  | in-vitro, 48 x 48 | 5.3 | 4.8 | 3.0 | 2.0 | +0.5 [+0.2, +0.7], 10/20 |
  | protein, 24 x 24 | 2.0 | 2.0 | 1.0 | 1.0 | +0.0, 0/20 |
  | protein, 48 x 48 | 3.0 | 2.0 | 2.0 | 1.0 | +1.0 [+1.0, +1.0], 20/20 |
(5-chip tracks agree: PCR +2.0 to +3.4, protein +0.0 to +1.0.)

What this says
- On the real assays the larger chip lengthens every router's chip life and widens ours' lead: PCR +1.7 to +2.9
  runs (1.15 to 1.18 x health-aware A*), and on the two short assays, where 24 x 24 left no room to differ, ours is
  now ahead (protein 3 runs against 2 on every chip). This matches the synthetic tracks (Exps 127-128): the
  advantage shows where routes are long enough to choose between.

Files: `medabench/tracks.py` (assay_size; A-*-s48, A-*-s48-c20), `medabench/tasks/A-*-s48*.json`,
`experiments/exp138_assay_large.py`, `results/assay_life/SUMMARY_s48.md`, `results/benchmark/A-*-s48*/`.

## 2026-12-29 (14): on 60 x 60 and 90 x 90 chips ours is still within 1 point of the optimum (Experiment 137)

Exp 56's exact values (no dice: the deadline-aware DP's on-time probability at the start, and each planner's fixed
route evaluated exactly) on Exp 127's large tracks; headline settings from each track's own results:
  | track | optimum | ours (share) | next best (share) | health-aware A* | A* |
  |---|---|---|---|---|---|
  | V-soft 60 x 60 | 27.4 % | 26.4 % (96 %) | health-aware A* 15.6 % (57 %) | 15.6 % | 4.8 % |
  | V-hard 60 x 60 | 59.3 % | 58.9 % (99 %) | Shiro 2022 49.7 % (84 %) | 35.0 % | 23.2 % |
  | V-soft 90 x 90 | 45.9 % | 44.9 % (98 %) | health-aware A* 24.4 % (53 %) | 24.4 % | 5.8 % |
  | V-hard 90 x 90 | 70.6 % | 70.1 % (99 %) | Shiro 2022 55.6 % (79 %) | 36.7 % | 20.6 % |
(30 x 30, Exp 56: ours 98 % and 99 %.)

What this says
- The gap of ours to the provable best stays at 0.4-1.0 points from 30 x 30 to 90 x 90, while every other router's
  share of the optimum falls as the chip grows (health-aware A* 80 to 53 % without walls, Shiro 2022 89 to 79 % with
  walls). Statement 1's "98-99 % of the optimum" holds on large chips as 96-99 %, and the lead found in Exp 127 is
  close to all the lead there is.

Files: `experiments/exp137_optimum_large.py`, `results/chip_size/SUMMARY_optimum.md`, `results/chip_size/V-*-s60_exact.npy`,
`V-*-s90_exact.npy`.

## 2026-12-29 (13): a spare position per site gives 8-11 % more jobs with any router (Experiment 136)

Replay of the L-elfar and L-simple chips (the tracks' 10 chips, jobs, executor numbers and wear; the fixed-site runs
reproduce the stored results exactly). Each of the six sites gets a second footprint next to it (one footprint to
the right, left, below or above, on the chip and overlapping no other site). Before each job the controller picks,
for start and goal, the footprint with the higher sensed (3-bit) mean health; deadline 1.5 x the least time of the
chosen pair.
  | track | router | fixed sites | two per site | ratio of successful jobs [95 % CI], chips higher |
  |---|---|---|---|---|
  | L-elfar | ours | 27.1 % (last success 694) | 29.3 % (last 808) | x 1.08 [1.06, 1.10], 10/10 |
  | L-elfar | health-aware A* | 23.4 % (611) | 25.5 % (686) | x 1.09 [1.07, 1.11], 10/10 |
  | L-simple | ours | 48.7 % | 52.5 % | x 1.09 [1.03, 1.16], 8/10 |
  | L-simple | health-aware A* | 38.9 % | 42.6 % | x 1.11 [1.04, 1.18], 9/10 |
With spare sites ours still leads health-aware A* by 38 (L-elfar) and 99 (L-simple) successful jobs per chip,
ahead on 10/10 chips.

What this says
- As Exp 135 predicted, site wear limits life: a single spare footprint per site, chosen by health, adds 8-11 %
  successful jobs and about 110 jobs of useful life on L-elfar, for either router. The routing gain and the
  placement gain add up: ours with spare sites gets 1.25 x the jobs of health-aware A* with fixed sites
  (293 against 234 on L-elfar).
- This is a chip-design lever outside the benchmark's routing task (the task sets keep fixed sites); it belongs in
  the paper's discussion as the next step for chip life, not as a router result.

Files: `experiments/exp136_spare_sites.py`, `results/chip_death/SUMMARY_spare_L-elfar.md`, `SUMMARY_spare_L-simple.md`.
Correction to entry (12): its replay first used chip ids 0-3 rather than the track's chips; re-run on the
track's first four chips (the numbers above in that entry are the re-run's; the picture is unchanged).

## 2026-12-29 (12): L-elfar chips stop working because the sites wear out and no route can meet the deadline (Experiment 135)

Ours and health-aware A* replay the first four chips of L-elfar-3k for 1,000 jobs (same jobs, executor numbers and wear as
the scorer). Every 100 jobs: success in the block, mean true health under the six site footprints and over the
other electrodes the router has used, and the median ratio of the best expected route time on the worn chip (true
health, mean-health move model) to the health-blind least time T that sets the deadline (1.5 T):
  | jobs | ours: success / site health / other health / best time / T | health-aware A*: same |
  |---|---|---|
  | 100 | 99.5 % / 0.85 / 0.92 / 1.06 | 97.5 % / 0.85 / 0.92 / 1.06 |
  | 200 | 84.7 % / 0.71 / 0.85 / 1.21 | 77.5 % / 0.72 / 0.85 / 1.21 |
  | 300 | 49.2 % / 0.60 / 0.80 / 1.37 | 39.0 % / 0.62 / 0.79 / 1.38 |
  | 400 | 22.0 % / 0.51 / 0.75 / 1.54 | 15.5 % / 0.54 / 0.74 / 1.55 |
  | 600 | 1.8 % / 0.40 / 0.65 / 1.90 | 0.5 % / 0.43 / 0.64 / 1.91 |
  | 1000 | 0.5 % / 0.24 / 0.50 / 2.82 | 0.0 % / 0.25 / 0.49 / 2.86 |

What this says
- The six sites, where every job starts and ends, wear about twice as fast as the rest (health 0.85 to 0.24 against
  0.92 to 0.50 over 1,000 jobs), and both routers wear them the same. By about job 400 even the best route on the
  worn chip is expected to take more than 1.5 x the least time, so the deadline cannot be met whatever the router:
  the end of the chip's useful life is set by site wear and the deadline, not by routing.
- Ours' life gain (Exp 134) is earned in the window where a good route still fits (jobs 100-500: e.g. 49.2 against
  39.0 % in jobs 201-300). Extending life further is a placement question (moving or duplicating the sites), which
  agrees with the negative results of Exps 11 and 67 on wear-aware routing.

Files: `experiments/exp135_why_chips_die.py`, `results/chip_death/SUMMARY.md`.

## 2026-12-29 (11): a chip does 16-48 % more successful jobs over its whole life with ours (Experiment 134)

Tracks L-simple-3k and L-elfar-3k (frozen): the L tracks with 3,000 jobs per chip; the first 1,000 jobs reproduce
L-simple and L-elfar exactly (checked for all four routers). Per-job success by 1,000-job block (ours against each
router, 95 % CI over 10 chips, chips ours ahead):
  | track, jobs | ours | health-aware A* | Shiro 2022 | A* |
  |---|---|---|---|---|
  | L-simple 1-1000 | 48.7 % | 38.9 % (+9.8, 10/10) | 36.4 % (+12.3, 10/10) | 20.6 % (+28.2, 10/10) |
  | L-simple 1001-2000 | 23.0 % | 16.9 % (+6.2 [+5.0, +7.4], 10/10) | 13.8 % (+9.2, 10/10) | 6.3 % (+16.7, 10/10) |
  | L-simple 2001-3000 | 20.6 % | 14.7 % (+5.9 [+5.0, +6.9], 10/10) | 12.1 % (+8.4, 10/10) | 5.5 % (+15.1, 10/10) |
  | L-elfar 1001-3000 | 0.0 % | 0.0 % | 0.0 % | 0.0 % |
Successful jobs in all 3,000 (mean over chips; ratio ours / theirs, its range over chips) and mean index of the
last successful job:
  | track | ours | health-aware A* | Shiro 2022 | A* |
  |---|---|---|---|---|
  | L-simple | 923, last 2996 | 704 (x 1.33, 1.22-1.54), last 2988 | 624 (x 1.48), last 2993 | 324 (x 3.04), last 2980 |
  | L-elfar | 271, last 694 | 234 (x 1.16, 1.05-1.26), last 611 | 217 (x 1.25), last 648 | 108 (x 2.56), last 325 |

What this says
- Under Elfar wear every chip is used up within about 700 jobs whatever the router, so the 1,000-job L-elfar track
  already covers the whole life; ours keeps its chip useful longest (last success at job 694 against 611 for
  health-aware A*) and gets 16 % more successful jobs out of it (25 % more than Shiro 2022, 2.6 x A*).
- Under the simple wear model chips keep working at a low rate; ours stays ahead on every chip in every block
  and finishes 33 % more jobs over 3,000. The per-chip gain is a gain in useful life, not only in early success.

Files: `medabench/tracks.py` (L-simple-3k, L-elfar-3k), `medabench/tasks/L-*-3k.json`,
`experiments/exp134_life_3k.py`, `results/wear_rate/SUMMARY_3k.md`, `results/benchmark/L-*-3k/`.

## 2026-12-29 (10): with walls, joint planning's lead does not depend on the deadline (Experiment 133)

Stored results of M (2-3 droplets), M-k4, M-hard and M-hard-r2. On time: every droplet delivered, none merged,
makespan t <= ceil(s T). Tasks some router finishes on time at that s. Lead over the best sequential router
(sequential reshaping in every cell), paired bootstrap 95 % CI:
  | track | router | s = 1.5 | s = 2 (v1.0) | s = 3 | s = 5 |
  |---|---|---|---|---|---|
  | M | joint (ours) | +18.5 | +14.8 | +7.5 | +3.8 [+3.0, +4.6] |
  | M | joint-on-time-fast | +21.5 | +16.6 | +8.0 | +3.6 |
  | M-k4 | joint (ours) | +28.4 | +42.6 | +20.1 | +0.7 [+0.0, +1.7] |
  | M-k4 | joint-on-time-fast | +45.7 | +46.5 | +23.1 | +0.7 |
  | M-hard | joint (ours) | +22.4 | +24.0 | +12.5 | +7.2 [+5.2, +9.2] |
  | M-hard | joint-on-time-fast | +24.4 | +25.9 | +12.8 | +7.2 |
  | M-hard-r2 | joint (ours) | +34.2 | +35.4 | +38.9 | +38.1 [+33.3, +43.1] |
  | M-hard-r2 | joint-on-time-fast | +35.8 | +36.6 | +38.7 | +37.6 |

What this says
- Without walls, sequential routing loses time (one droplet waits for another), so a loose deadline closes most of
  the gap (M-k4: +46.5 at 2 x, +0.7 at 5 x). With walls, sequential routing deadlocks (Exp 91) and never delivers,
  so on the dense-wall track the lead stays at +38 even at 5 x. Unlike the single-droplet limit of Exp 132, the
  multi-droplet claim on walled chips is about delivery itself.
- joint-on-time-fast is at least as good as joint planning at every deadline.

Files: `experiments/exp133_multi_deadline.py`, `results/m_hard/SUMMARY_multi_deadline.md`.

## 2026-12-29 (9): the large-chip lead depends on the deadline; on walled chips it is gone at 2 x (Experiment 132)

V-soft and V-hard at 30 x 30, 60 x 60 and 90 x 90 (Exps 45, 127), every task some router delivers on time at that
deadline (no tiers, so the 1.5 x column differs from Exp 127's headline). On time means t <= ceil(s T). Lead of ours
over the best other router at that size and deadline, paired bootstrap 95 % CI:
  | track | s = 1.25 | s = 1.5 | s = 2 | s = 3 |
  |---|---|---|---|---|
  | V-soft 30 | +16.2 (Shiro) | +9.4 | +4.5 | +2.5 [+1.5, +3.5] |
  | V-soft 60 | +23.8 (Shiro) | +11.1 | +4.6 | +2.2 [+1.3, +3.1] |
  | V-soft 90 | +26.7 (Shiro) | +12.2 | +5.8 | +3.3 [+2.4, +4.3] |
  | V-hard 30 | +14.4 | +7.1 | +1.4 [+0.8, +2.1] | +0.0 |
  | V-hard 60 | +29.7 | +13.0 | +0.2 [-0.3, +0.7] | +0.1 |
  | V-hard 90 | +29.2 [+19.0, +39.4] | +18.5 | +0.4 [+0.1, +0.9] | +0.0 |
(next best is health-aware A* on V-soft at s >= 1.5, Shiro 2022 otherwise.)

What this says
- The tighter the deadline, the larger the lead, and the growth with chip size is strongest at tight deadlines
  (V-hard +14 to +29 at 1.25 x). This matches Exp 131: the others arrive at about 1.6 x the least time.
- Limit to state in the paper: on walled chips with a deadline of 2 x or looser, Shiro 2022 delivers as many
  droplets on time as ours (lead 0.0 to +1.4). Without walls ours keeps a small significant lead even at 3 x
  (+2.2 to +3.3), from health (fewer failed moves). The claim is about timely delivery, not delivery.

Files: `experiments/exp132_deadline_size.py`, `results/chip_size/SUMMARY_deadline.md`.

## 2026-12-29 (8): the other routers fail by arriving late, not by losing the droplet (Experiment 131)

V-soft and V-hard at 30 x 30, 60 x 60 and 90 x 90 pooled (Exps 45, 127), tasks some router delivers on time, by
least time T. Share on time / late (after ceil(1.5 T)) / not delivered, and median t / T of the late deliveries:
  | router | V-soft, T >= 160 | V-hard, T < 80 | V-hard, T >= 160 |
  |---|---|---|---|
  | ours | 98.8 / 1.2 / 0.0 % (1.52) | 95.4 / 4.6 / 0.0 % (1.58) | 97.4 / 2.6 / 0.0 % (1.52) |
  | Shiro 2022 | 76.5 / 23.5 / 0.0 % (1.64) | 87.8 / 12.2 / 0.0 % (1.61) | 77.3 / 22.7 / 0.0 % (1.56) |
  | health-aware A* | 84.4 / 15.6 / 0.0 % (1.59) | 73.7 / 17.2 / 9.1 % (1.61) | 35.9 / 35.1 / 29.0 % (1.63) |
  | Keszocze 2017 | 51.5 / 48.5 / 0.0 % (1.73) | 67.8 / 32.2 / 0.0 % (1.64) | 35.5 / 64.5 / 0.0 % (1.61) |
  | A* | 51.5 / 48.5 / 0.0 % (1.73) | 59.2 / 31.7 / 9.1 % (1.68) | 16.7 / 54.3 / 29.0 % (1.68) |
(full table, all three length bins, in the summary file.)

What this says
- Apart from the fixed-shape planners on walled chips (A*, health-aware A*: 9 % of short and 29 % of long walled
  tasks never delivered, because the droplet cannot pass a gap), every router delivers every droplet; the loss is
  time. Late deliveries take a median 1.5-1.7 x the least time, just past the 1.5 x deadline, and the late share of
  every other router grows with route length while ours falls (4.3 to 1.2 % soft, 4.6 to 2.6 % walled).
- So the benchmark's on-time metric is what separates the routers here; a delivery-only metric would show ours
  level with Shiro 2022 and Keszocze 2017 on these tracks.

Files: `experiments/exp131_late_or_lost.py`, `results/chip_size/SUMMARY_late_or_lost.md`.

## 2026-12-29 (7): all three parts gain on long routes; shape most on walled chips (Experiment 130)

Exp 35's 2 x 2 x 2 ablation (health, speed, shape switches; eight routers) on V-soft and V-hard at 30 x 30,
60 x 60 and 90 x 90 (the three ablation routers newly scored on the -s60 and -s90 tracks), tasks pooled and binned by
least time T; tasks no router delivers on time left out. Main effect of a switch on the on-time rate (points,
paired bootstrap 95 % CI):
  | track, route length | tasks | ours | health | speed | shape |
  |---|---|---|---|---|---|
  | V-soft, T < 80 | 1634 | 95.5 % | +19.1 | +10.7 | +2.4 |
  | V-soft, 80-160 | 1069 | 97.3 % | +26.5 | +14.3 | +4.1 |
  | V-soft, T >= 160 | 480 | 98.8 % | +26.8 [+23.9, +30.1] | +15.5 [+13.3, +17.7] | +4.2 [+3.0, +5.5] |
  | V-hard, T < 80 | 1286 | 94.9 % | +11.7 | +11.7 | +13.3 |
  | V-hard, 80-160 | 918 | 95.2 % | +18.0 | +17.5 | +26.0 |
  | V-hard, T >= 160 | 698 | 96.7 % | +19.8 [+17.7, +22.1] | +23.7 [+21.8, +25.6] | +36.9 [+34.1, +39.7] |

What this says
- Every part pays more on a longer route, so the growing lead of Exps 127-129 is not one mechanism. Without walls
  health matters most at every length; with walls shape matters most and its effect nearly triples from short to
  long routes (a long walled route passes more narrow gaps that need a reshape).

Files: `experiments/exp130_ablation_length.py`, `results/ablation/SUMMARY_length.md`,
`results/benchmark/V-*-s60/abl-*`, `-s90/abl-*`.

## 2026-12-29 (6): the lead grows with route length (Experiment 129)

All V-soft and V-hard tasks at 30 x 30, 60 x 60 and 90 x 90 (Exps 45, 127) pooled and binned by the least possible
time T (a proxy for route length); tasks no router delivers on time (unroutable ones carry T = 1) left out. On-time
rate (t <= ceil(1.5 T)), paired bootstrap 95 % CI:
  | T | V-soft: ours / health-aware A* / difference | V-hard: ours / Shiro 2022 / difference |
  |---|---|---|
  | 0-40 | 95.2 / 87.9 % / +7.2 [+4.3, +10.2] | 95.0 / 90.2 % / +4.8 [+2.0, +7.5] |
  | 40-80 | 96.0 / 85.9 % / +10.1 | 95.6 / 86.7 % / +8.9 |
  | 80-120 | 97.6 / 85.6 % / +12.0 | 95.7 / 82.0 % / +13.7 |
  | 120-160 | 97.7 / 85.5 % / +12.2 | 95.7 / 81.0 % / +14.7 |
  | 160-240 | 98.8 / 84.7 % / +14.1 | 96.9 / 78.1 % / +18.8 [+14.7, +23.0] |
  | 240+ | 98.5 / 82.4 % / +16.2 [+7.4, +26.5] (68 tasks) | 98.4 / 75.9 % / +22.4 [+17.1, +28.2] |

What this says
- Ours keeps a near-constant 95-99 % on-time rate however long the route, while the best other router loses
  ground on every longer bin. This is the mechanism behind Exps 127-128: larger chips have longer routes, and on a
  long route a planner that ignores health, speed or shape has more chances to lose time.

Files: `experiments/exp129_route_length.py`, `results/chip_size/SUMMARY_route_length.md`.

## 2026-12-29 (5): chip life on a 60 x 60 chip (Experiment 128)

`make_lifetime` now takes the chip side from the track (30 for every frozen lifetime track; fingerprints unchanged).
Tracks L-simple-s60 and L-elfar-s60 (frozen): the L tracks' construction on a 60 x 60 chip, 6 sites, 10 chips x
1,000 jobs. Mean per-job success; ours against each router (95 % CI over chips, chips ours ahead):
  | track | ours | health-aware A* | Shiro 2022 | A* |
  |---|---|---|---|---|
  | simple wear, 30 x 30 | 48.7 % | 38.9 % (+9.8, 10/10) | 36.4 % (+12.3, 10/10) | 20.6 % (+28.2, 10/10) |
  | simple wear, 60 x 60 | 59.3 % | 42.8 % (+16.4 [+15.4, +17.5], 10/10) | 35.6 % (+23.7, 10/10) | 15.1 % (+44.1, 10/10) |
  | Elfar wear, 30 x 30 | 27.1 % | 23.4 % (+3.7, 10/10) | 21.7 % (+5.5, 10/10) | 10.8 % (+16.3, 10/10) |
  | Elfar wear, 60 x 60 | 37.9 % | 31.8 % (+6.1 [+5.3, +6.8], 10/10) | 24.6 % (+13.3, 10/10) | 10.1 % (+27.8, 10/10) |

What this says
- Over a chip's whole life the lead also grows with the chip (+9.8 to +16.4 over health-aware A* with simple
  wear, +3.7 to +6.1 with Elfar wear), ours is ahead on every chip, and health-blind A* falls further behind on the
  larger chip. Together with Exp 127 the gains are not an artefact of the small benchmark chip.

Files: `medabench/tracks.py` (make_lifetime uses track.size; L-simple-s60, L-elfar-s60), `medabench/tasks/L-*-s60.json`,
`experiments/exp128_life_s60.py`, `results/wear_rate/SUMMARY_s60.md`, `results/benchmark/L-*-s60/`.

## 2026-12-29 (4): the single-droplet boards on 60 x 60 and 90 x 90 chips (Experiment 127)

Tracks V-soft/V-hard-s60 and -s90 (frozen; Exp 45's generator on larger chips), the five planners, v1.0 protocol
with tiers from each set's own results (so headline levels, and absolute rates, differ between sizes):
  | router | V-soft 30 / 60 / 90 | V-hard 30 / 60 / 90 |
  |---|---|---|
  | ours | 47.1 / 27.2 / 45.7 % | 52.1 / 59.3 / 70.2 % |
  | health-aware A* | 37.6 / 17.8 / 29.0 % | 38.2 / 35.6 / 35.2 % |
  | Shiro 2022 | 32.9 / 12.0 / 15.0 % | 48.1 / 51.1 / 56.3 % |
  | A*, Keszocze 2017 | 21.2 / 5.7 / 6.7 % | 31.1-37.9 / 23.3-31.8 / 20.0-29.2 % |
Ranking identical at every size (Kendall tau 1.00). Lead of ours over the next best router: V-soft +9.6, +9.3
[+6.5, +12.2], +16.7 [+12.0, +21.7] (over health-aware A*); V-hard +4.0, +8.2 [+6.5, +9.9], +13.8 [+11.8, +15.9]
(over Shiro 2022).

What this says
- With Exps 45 and 126, the single-droplet result holds from 20 x 20 to 90 x 90 and the lead grows with the chip:
  longer routes give more room for health, shape and speed to pay off. On large chips the planners that ignore
  health fall furthest (A* 7 % on 90 x 90 soft chips).

Files: `medabench/tracks.py` (V-soft/V-hard-s60, -s90), `medabench/tasks/V-*-s60.json`, `V-*-s90.json`,
`experiments/exp127_large_single.py`, `results/chip_size/SUMMARY_large.md`, `results/benchmark/V-*-s60/`, `-s90/`.

## 2026-12-29 (3): single-droplet planning time as the chip grows (Experiment 126)

V-hard's construction at 6 % walls on chips of 30 to 120 electrodes a side, 20 tasks per size; time of the plan
itself (ms, one core; the DP as in Exp 69: tables and backward pass to the deadline):
  | chip | ours, median | ours, max | health-aware A*, median | deadline-dp, median | deadline-dp, max |
  |---|---|---|---|---|---|
  | 30 x 30 | 2 | 8 | 1 | 20 | 35 |
  | 60 x 60 | 6 | 13 | 2 | 120 | 186 |
  | 90 x 90 | 16 | 88 | 4 | 484 | 796 |
  | 120 x 120 | 59 | 132 | 19 | 1359 | 1877 |

What this says
- Ours stays well under a fifth of a second per plan even on a 120 x 120 chip (14,400 electrodes, 16 x the
  benchmark chip), about 3 x the time of health-aware A*. The deadline-aware DP grows with states x deadline and
  needs about 1.4 s there; it remains the bound to report, and ours the router to run on a large chip.

Files: `experiments/exp126_plan_time_size.py`, `results/planning_time_new/SUMMARY_size.md`.

## 2026-12-29 (2): regression check of the analysis scripts (Experiment 125)

All 35 analysis-only scripts of `experiments/reproduce_dec27.sh` (those not marked "runs" and not needing extra
router results) were re-run on the current code, after the code changes of Exps 84-124 (node limits, the fallback
cap, the die option, routable-only tracks, the size and seed-offset options of make_multi).
- Every script ran without error.
- No stored number changed. Seven summary files differed only in layout: sections that a later experiment appends
  (for example Exp 86's 5-dice table in results/m_hard/SUMMARY.md) were dropped because the base script rewrote the
  file without its appending successor being re-run, and two tables gained rows for routers added after they were
  first written. In a full run of the script, in its order, the sections are appended again; the stored files are
  kept as they were.

What this says
- The code changes since 27 December left every earlier result reproducible.

Files: none changed (results restored after the check).

## 2026-12-29 (1): the frozen Elfar-model boards with 3 dice (Experiment 124)

V-soft-elfar and V-hard-elfar scored with `--die 1` and `--die 2` (7 routers); v1.0 headline levels of the stored
one-die board; paired task bootstrap against health-aware A*:
  | router | V-soft-elfar | vs health A* | V-hard-elfar | vs health A* |
  |---|---|---|---|---|
  | deadline-dp | 47.7 % | +11.0 [+9.5, +12.5] | 31.9 % | +10.6 [+9.4, +11.9] |
  | ours | 46.1 % | +9.3 [+7.9, +10.9] | 30.1 % | +8.8 [+7.6, +10.0] |
  | health-aware A* | 36.7 % | +0.0 | 21.3 % | +0.0 |
  | Shiro 2022 | 25.6 % | -11.2 [-13.1, -9.2] | 18.9 % | -2.3 [-3.7, -1.0] |
  | Keszocze 2017 | 7.1 % | -29.6 | 8.6 % | -12.7 |
  | A* | 7.1 % | -29.6 | 7.2 % | -14.1 |
  | Elfar 2023 | 7.1 % | -29.6 | 4.5 % | -16.8 |
(One die, Exp 100: ours +9.2 and +8.9.)

What this says
- With this, every frozen v1.0 single-droplet board has a multi-dice version (V-soft and V-hard with 5 dice in
  Exp 64), and the one-die gains move by at most 0.1 point.

Files: `experiments/exp124_elfar_boards_dice.py`, `results/five_dice_board/SUMMARY_elfar_3dice.md`,
`results/benchmark/V-soft-elfar/*.die1/2.*`, `results/benchmark/V-hard-elfar/*.die1/2.*`.

## 2026-12-28 (88): the candidate single-droplet walled tracks with 3 dice (Experiment 123)

V-hard-r and V-hard-elfar-r scored with `--die 1` and `--die 2` for all 7 routers (die 0 is the stored run); all 8
levels, on time by the v1.0 rule, paired task bootstrap against health-aware A*:
  | router | V-hard-r | vs health A* | V-hard-elfar-r | vs health A* |
  |---|---|---|---|---|
  | deadline-dp | 73.6 % | +25.9 [+24.4, +27.3] | 40.4 % | +15.5 [+14.3, +16.6] |
  | ours | 72.8 % | +25.1 [+23.7, +26.6] | 37.8 % | +12.8 [+11.7, +13.9] |
  | Shiro 2022 | 67.2 % | +19.5 [+18.0, +21.0] | 26.4 % | +1.4 [+0.2, +2.6] |
  | Keszocze 2017 | 55.6 % | +7.9 [+6.4, +9.4] | 16.1 % | -8.9 [-10.1, -7.7] |
  | health-aware A* | 47.7 % | +0.0 | 25.0 % | +0.0 |
  | A* | 40.1 % | -7.6 [-8.4, -6.8] | 11.5 % | -13.5 [-14.5, -12.6] |
  | Elfar 2023 | 11.9 % | -35.8 [-37.2, -34.4] | 7.1 % | -17.9 [-19.0, -16.8] |

What this says
- The one-die boards of Exps 119-120 hold within a point, and the intervals shrink as Exp 121 predicted (about 1.5
  points half-width instead of 1.8). The candidate tracks give the same ranking with 3 dice.

Files: `experiments/exp123_routable_dice.py`, `results/reachable/SUMMARY_routable_dice.md`,
`results/benchmark/V-hard-r/*.die1/2.*`, `results/benchmark/V-hard-elfar-r/*.die1/2.*`.

## 2026-12-28 (87): a die option for the benchmark runner (Experiment 122)

`python -m medabench.score --router R --track T --die d` (`medabench/score.py`): scores single- and multi-droplet
tracks with die d of the executor, seed + 1 + 10,000,000 d (die 0 is the v1.0 run and the default; nothing changes
without the option), and stores the results as `<router>.die<d>.json/.npz` beside the die-0 files; the results
table skips them. Lifetime and bioassay tracks keep their one executor stream per chip.

Check: `--die 1` for hv-reshaping on V-hard reproduces die 1 of Exp 64's 5-dice board exactly on all 6 headline
levels (1,800 tasks, every on-time flag equal), and die 0 reproduces its die 0.

What this says
- Proposal 14 (3 dice per task) needs no new code from a submitter: run the three dice and average.

Files: `medabench/score.py`, `results/benchmark/V-hard/hv-reshaping.die1.*`.

## 2026-12-28 (86): how many dice a benchmark task needs (Experiment 121)

From the stored 5-dice results, the paired on-time difference split into task variance and die variance (within
each headline setting), and the 95 % CI half-width of the headline difference for D dice per task, against the
same number of runs spent on D x as many tasks with one die:
  | comparison | gain | share of variance from dice | half-width, D = 1 / 3 / 5 / 10 | D x tasks, D = 3 / 5 |
  |---|---|---|---|---|
  | V-soft: ours - health-aware A* | +8.4 | 90 % | 2.4 / 1.5 / 1.2 / 1.0 | 1.4 / 1.1 |
  | V-hard: ours - health-aware A* | +14.5 | 59 % | 1.8 / 1.4 / 1.3 / 1.2 | 1.0 / 0.8 |
  | M: our sequential - sequential health A* | +6.8 | 86 % | 2.4 / 1.6 / 1.3 / 1.1 | 1.4 / 1.1 |
  | M-hard: joint-on-time - joint planning | +1.7 | 63 % | 1.6 / 1.3 / 1.2 / 1.1 | 0.9 / 0.7 |
(The gains equal Exps 64, 70 and 86; the M-hard half-width at 5 dice, 1.2, matches its bootstrap CI.)

What this says
- On soft chips most of the noise in a paired difference is the dice, not the tasks: 3 dice per task cut the
  interval by 40 %, nearly as much as 3 x the tasks. On walled chips the task draw matters more and more tasks
  beat more dice. Beyond 5 dice little is gained.
- For v1.1: score with 3 dice per task on the frozen tasks (cheap, no new freezing), and grow the task count of
  the walled tracks if tighter intervals are needed (proposal 14).

Files: `experiments/exp121_dice_design.py`, `results/dice/SUMMARY_design.md`.

## 2026-12-28 (85): the routable-only walled track under Elfar's move model (Experiment 120)

Track `V-hard-elfar-r` (frozen): V-hard-elfar (frontier moves, 3-bit sensor) with only routable tasks. v1.0 rules;
every level 2-20 % is medium or hard, so the headline covers all 8:
  | router | headline on time | vs health-aware A* | time / health-aware A* |
  |---|---|---|---|
  | deadline-aware DP (ours) | 41.4 % | +15.8 [+14.1, +17.5] | 0.962 |
  | health- and velocity-aware reshaping (ours) | 38.5 % | +12.9 [+11.3, +14.6] | 0.950 |
  | Shiro 2022 | 27.0 % | +1.4 [-0.3, +3.1] | 1.108 |
  | health-aware A* | 25.6 % | +0.0 | 1.000 |
  | Keszocze 2017 | 16.7 % | -8.9 [-10.6, -7.2] | 1.283 |
  | A* | 12.0 % | -13.6 [-15.1, -12.2] | 1.307 |
  | Elfar 2023 (deep RL, rebuilt) | 6.7 % | -18.9 [-20.5, -17.3] | 1.370 |
(On V-hard-elfar as frozen: ours +8.9 over health-aware A*, Exp 100.)

What this says
- Under the second move model the routable-only board also keeps every level, the ranking is unchanged and ours'
  lead grows (+12.9, and +11.5 over Shiro 2022). Here the deadline-aware DP is clearly ahead of ours (+2.9), as on
  the frontier model before (Exps 56-58): with frontier moves the deadline matters more for the choice of route.

Files: `medabench/tracks.py` (V-hard-elfar-r), `medabench/tasks/V-hard-elfar-r.json`,
`experiments/exp120_v_hard_elfar_r.py`, `results/reachable/SUMMARY_V-hard-elfar-r.md`,
`results/benchmark/V-hard-elfar-r/`.

## 2026-12-28 (84): a routable-only single-droplet walled track (Experiment 119)

Track `V-hard-r` (frozen): V-hard where a task whose goal cannot be reached with reshaping is redrawn (`make_single`
now honours `routable_only`; seed + 10,000,000 x attempt; routable V-hard tasks unchanged). 7 routers, v1.0 rules
(1.5 x deadline). Every level, 2-20 % walls, is now medium, so the headline covers all 8:
  | router | headline on time | vs health-aware A* | time / health-aware A* |
  |---|---|---|---|
  | deadline-aware DP (ours) | 73.8 % | +25.6 [+23.8, +27.5] | 0.964 |
  | health- and velocity-aware reshaping (ours) | 73.3 % | +25.2 [+23.4, +27.0] | 0.954 |
  | Shiro 2022 | 67.8 % | +19.7 [+17.8, +21.7] | 0.978 |
  | Keszocze 2017 | 56.0 % | +7.9 [+6.0, +9.8] | 1.027 |
  | health-aware A* | 48.1 % | +0.0 | 1.000 |
  | A* | 40.6 % | -7.5 [-8.8, -6.3] | 1.042 |
  | Elfar 2023 (deep RL, rebuilt) | 12.2 % | -36.0 [-37.9, -34.0] | 1.381 |
(On V-hard as frozen, with the unroutable tasks in: ours +13.9 over health-aware A*, headline 2-12 %.)

What this says
- Removing impossible tasks keeps every wall level informative (none is excluded any more), the ranking is the
  same, and ours' lead over health-aware A* nearly doubles (+25.2) because the tasks that remain are the ones a
  router's choices decide. Over Shiro 2022, the closest published router, ours leads by 5.5 points.
- With M-hard-r2 this gives a routable-only walled track for one droplet and for several.

Files: `medabench/tracks.py` (make_single routable_only, V-hard-r), `medabench/tasks/V-hard-r.json`,
`experiments/exp119_v_hard_r.py`, `results/reachable/SUMMARY_V-hard-r.md`, `results/benchmark/V-hard-r/`.

## 2026-12-28 (83): a fresh task set for the dense-wall routable track (Experiment 118)

Track `M-hard-r2-alt1` (frozen): M-hard-r2 with a seed offset of 1,000,000,000 (`Track.seed_offset` now applies to
multi-droplet tracks; 0 for every frozen one). Same tiers (3-droplet settings are the headline), one die:
  | router | headline on time | vs joint planning (limit 5) | M-hard-r2 (Exp 116) |
  |---|---|---|---|
  | joint-on-time-fast | 76.0 % | +4.5 [+2.0, +7.5] | 73.5 % |
  | joint planning, limit 5 | 71.5 % | +0.0 | 70.0 % |
  | sequential reshaping (ours) | 35.5 % | -36.0 [-43.5, -28.5] | 34.5 % |
  | health-aware A* (sequential) | 6.5 % | -65.0 [-72.0, -58.0] | 10.5 % |

What this says
- A fresh draw reproduces the board within a few points for every router and the same ordering; the proposed track
  is not tied to its task draw.

Files: `medabench/tracks.py` (seed_offset for multi tracks, M-hard-r2-alt1), `medabench/tasks/M-hard-r2-alt1.json`,
`experiments/exp118_m_hard_r2_fresh.py`, `results/m_hard/SUMMARY_M-hard-r2-alt1.md`,
`results/benchmark/M-hard-r2-alt1/`.

## 2026-12-28 (82): M-hard-r2's headline with 3 dice (Experiment 117)

3 droplets at 10 and 12 % walls, routable-only tasks, 3 dice per task, against joint planning with a 5-node limit:
  | router | on time | vs joint planning (limit 5) |
  |---|---|---|
  | sequential reshaping (ours) | 33.7 % | -36.8 [-43.2, -30.5] |
  | joint planning, limit 5 | 70.5 % | +0.0 |
  | joint-on-time-fast | 74.7 % | +4.2 [+1.8, +6.8] |

What this says
- The one-die board of Exp 116 holds (34.5 / 70.0 / 73.5 %); with 3 dice the deadline-aware plan choice is clearly
  ahead (+4.2) on the dense-wall track too, as on M, M-k4, M-hard and five droplets.

Files: `experiments/exp117_m_hard_r2_dice.py`, `results/m_hard/m_hard_r2_dice.npy`,
`results/m_hard/SUMMARY_M-hard-r2_dice.md`.

## 2026-12-28 (81): the routable-only walled track with more walls (Experiment 116)

Track `M-hard-r2` (frozen): M-hard-r with walls at 10 and 12 % (at 15 % no task among 40 draws was routable for 2 or
3 droplets, so that level is left out; at 12 % about 1 in 20-40 draws is). v1.0 scoring: 2-droplet settings easy,
3-droplet settings medium, so the headline is the 3-droplet settings:
  | router | headline on time | vs joint planning |
  |---|---|---|
  | joint-on-time-fast | 73.5 % | +2.5 [-0.5, +5.5] |
  | joint planning (ours) | 71.0 % | +0.0 |
  | joint planning, limit 5 | 70.0 % | -1.0 [-3.0, +1.0] |
  | joint planning, fixed shape | 37.5 % | -33.5 [-40.5, -26.5] |
  | sequential reshaping (ours) | 34.5 % | -36.5 [-43.5, -29.5] |
  | Shiro 2022 (sequential) | 32.5 % | -38.5 [-45.5, -31.5] |
  | health-aware A* (sequential) | 10.5 % | -60.5 [-67.5, -53.5] |
Per setting (on time %): 2 droplets at 10 / 12 %: joint 90 / 86, sequential reshaping 68 / 63; 3 droplets: joint
75 / 67, sequential reshaping 39 / 30.

What this says
- With dense walls and only routable tasks the board has a headline and separates the routers the most of any
  multi-droplet track: joint planning doubles every sequential router (+36.5 over ours, +38.5 over Shiro 2022) and
  reshaping inside joint planning is worth +33.5. It is the walled multi-droplet track to propose for v1.1.

Files: `medabench/tracks.py` (M-hard-r2), `medabench/tasks/M-hard-r2.json`, `experiments/exp116_m_hard_r2.py`,
`results/m_hard/SUMMARY_M-hard-r2.md`, `results/benchmark/M-hard-r2/`.

## 2026-12-28 (80): a routable-only walled multi-droplet track (Experiment 115)

Track `M-hard-r` (`medabench/tracks.py`, frozen; v1.1 proposal 9): M-hard where a task with some droplet's goal out
of reach is redrawn (seed + 10,000,000 x attempt); routable M-hard tasks are kept unchanged. 7 routers scored, one
die, 2 x deadline. On time per setting:
  | setting | health A* (seq) | Shiro 2022 (seq) | ours, sequential | joint, fixed shape | joint, limit 5 | joint (ours) | joint-on-time-fast |
  |---|---|---|---|---|---|---|---|
  | 2 droplets, 2 % | 84 | 87 | 88 | 99 | 98 | 99 | 98 |
  | 2 droplets, 4 % | 59 | 79 | 82 | 95 | 99 | 97 | 99 |
  | 2 droplets, 6 % | 52 | 77 | 79 | 79 | 95 | 92 | 95 |
  | 2 droplets, 8 % | 36 | 72 | 75 | 79 | 93 | 92 | 94 |
  | 3 droplets, 2 % | 65 | 67 | 76 | 94 | 93 | 96 | 98 |
  | 3 droplets, 4 % | 48 | 60 | 65 | 87 | 97 | 99 | 97 |
  | 3 droplets, 6 % | 33 | 50 | 46 | 72 | 94 | 94 | 97 |
  | 3 droplets, 8 % | 14 | 41 | 38 | 49 | 81 | 81 | 88 |
Mean over the 8 settings against joint planning: health-aware A* -44.9 [-48.1, -41.6], Shiro 2022 -27.1, our
sequential router -25.1 [-28.0, -22.2], fixed-shape joint -12.0 [-14.3, -9.6], limit 5 +0.0 [-1.1, +1.2],
joint-on-time-fast +2.0 [+0.9, +3.2].

What this says
- With impossible tasks removed, joint planning is near the ceiling (94 % mean, 81 % at the hardest setting) and the
  v1.0 tier rule calls every setting easy, so the track has no headline. Sequential routers stay far behind
  (-25 to -45), and every ordering of Exps 81-98 holds.
- For v1.1 the routable-only walled track needs harder settings to be a useful board: more walls (10-15 %) or more
  droplets; proposal 9 is amended to say so.

Files: `medabench/tracks.py` (routable_only, `_hard_multi_task`, M-hard-r), `medabench/tasks/M-hard-r.json`,
`experiments/exp115_m_hard_r.py`, `results/m_hard/SUMMARY_M-hard-r.md`, `results/benchmark/M-hard-r/`.

## 2026-12-28 (79): Exp 113's 1-bit result with 3 dice (Experiment 114)

M-hard-elfar-b1 (walls, frontier moves, 1-bit sensor), routable headline tasks, 3 dice per task (the same dice as
Exp 108), against joint planning with a 5-node limit:
  | router | on time | vs joint planning (limit 5) |
  |---|---|---|
  | joint planning, limit 5 | 55.2 % | +0.0 |
  | joint planning, limit 5, midpoint reading | 60.8 % | +5.6 [+0.8, +10.6] |
  | joint-on-time-fast-mid | 65.5 % | +10.4 [+5.8, +15.2] |

What this says
- With 3 dice the one-die result holds (65.1 % on one die): the midpoint reading and the deadline-aware plan choice
  each add about 5 points, together 10.4 [+5.8, +15.2], and a 1-bit sensor then matches the 3-bit full search
  (65.3 %, Exp 88).

Files: `experiments/exp114_on_time_mid_dice.py`, `results/m_hard/elfar_b1_on_time_mid_dice.npy`,
`results/m_hard/SUMMARY_on_time_mid_dice.md`.

## 2026-12-28 (78): the deadline-aware plan choice on the midpoint reading (Experiment 113)

`joint-on-time-fast-mid` (`medabench/multi.py`): joint-on-time-fast that plans and computes its exact on-time values
on the bin-midpoint estimate of a b-bit sensor. Routable headline tasks, one die (the same dice as Exps 107, 112):
  | track | joint-on-time-fast-mid | vs joint planning (limit 5) | vs joint-on-time-fast |
  |---|---|---|---|
  | M-hard-elfar (3-bit) | 66.8 % | +4.6 [-2.1, +11.5] | +3.0 [-3.1, +9.3] |
  | M-hard-elfar-b1 (1-bit) | 65.1 % | +11.2 [+4.2, +18.4] | +10.1 [+3.4, +16.8] |
For reference on routable tasks: with a 1-bit sensor joint planning (limit 5) delivers 53.9 %, the midpoint alone
59.5 % (Exp 108, one die), joint-on-time-fast 55.0 %; with 3 bits joint planning delivers 62.2 % (Exp 112) and the
full search 65.3 % (Exp 88).

What this says
- Under the frontier model the plan choice was weak (Exps 107, 112) because it scored plans on the lower edge of
  each sensor bin. Scored on the midpoint, it and the midpoint together recover the whole 1-bit loss: 65.1 % with a
  1-bit sensor, level with the 3-bit full search. A 1-bit health sensor is enough for several droplets on walled
  chips if the planner reads it at the bin middle and picks its plan for the deadline.

Files: `medabench/multi.py` (JointOnTimeFastMidpoint), `experiments/exp113_on_time_midpoint.py`,
`results/m_hard/SUMMARY_on_time_mid.md`.

## 2026-12-28 (77): the fast multi-droplet routers under Elfar's move model (Experiment 112)

M-hard-elfar (walls, frontier moves, 3-bit sensor), headline settings, one die:
  | router | all tasks | routable tasks | vs joint planning (limit 5), routable |
  |---|---|---|---|
  | joint planning, limit 5 | 35.7 % | 62.2 % | +0.0 |
  | joint-on-time-fast | 36.7 % | 63.8 % | +1.6 [-2.4, +5.8] |
With the full search (limit 120, 3 dice, Exp 88) joint planning delivered 37.6 % of all tasks and 65.3 % of
routable ones.

What this says
- The 5-node limit stays within a few points of the full search under the second move model too, and
  joint-on-time-fast is level or ahead; with Exps 94-98 the fast setting is checked on every multi-droplet track.
  As at 1 bit (Exp 107), the plan choice gains little under the frontier model (+1.0 to +1.6, n.s.), less than with
  mean-health moves (+5.0 on M-hard), because its exact on-time values use the quantised sensed health.

Files: `experiments/exp112_m_hard_elfar_fast.py`, `results/m_hard/elfar_fast.npy`, `results/m_hard/SUMMARY.md`.

## 2026-12-28 (76): where the wear goes over a chip's life (Experiment 111)

Stored L-elfar and L-simple results (10 chips x 1,000 jobs): electrodes used, electrodes dead at the end (health
< 0.1), success; ours minus each router in dead electrodes (95 % CI over chips):
  | track | router | success | electrodes used | dead at the end | dead, ours minus router |
  |---|---|---|---|---|---|
  | L-elfar | ours | 27.1 % | 881 | 10.5 | |
  | L-elfar | health-aware A* | 23.4 % | 873 | 10.0 | +0.5 [-1.1, +1.9] |
  | L-elfar | Shiro 2022 | 21.7 % | 554 | 90.4 | -79.9 [-85.4, -74.7] |
  | L-elfar | A* | 10.8 % | 469 | 87.8 | -77.3 [-80.9, -73.4] |
  | L-elfar | Elfar 2023 | 9.0 % | 659 | 91.1 | -80.6 [-86.5, -74.0] |
  | L-simple | ours | 48.7 % | 738 | 188.6 | |
  | L-simple | health-aware A* | 38.9 % | 717 | 185.5 | +3.1 [+1.1, +5.1] |
  | L-simple | Shiro 2022 | 36.4 % | 554 | 194.0 | -5.4 [-9.8, -1.4] |

What this says
- Under Elfar's wear, routers that ignore health wear out the same ~500 electrodes along the shortest corridors
  (88-91 dead); the health-aware routers spread the same work over ~880 electrodes and leave about 10 dead, 8x fewer.
  Ours keeps that spreading (as health-aware A*) while finishing more jobs on time: health buys chip life, shape and
  speed buy on-time jobs.
- Under the simple wear model the dead counts are close for every router (183-194) because the model kills
  electrodes after a fixed number of uses wherever they are; there the gain is in on-time jobs only.

Files: `experiments/exp111_where_wear_goes.py`, `results/wear_rate/SUMMARY_where_wear_goes.md`.

## 2026-12-28 (75): the joint planner's fallback hung with 8 droplets; fixed (Experiment 110)

Why two Exp 109 tasks never finished: when CBS finds no joint plan, `medaroute.multi.cbs` falls back to prioritised
space-time planning and tried every droplet order, k! of them: 40,320 orders x 8 space-time searches for 8
droplets (a stack dump showed it in `low_level` under that loop). Fix (`medaroute/multi.py`): for k >= 6, try the
longest-first order, its k rotations and its reverse (as joint-on-time already does for k > 3). Nothing changes for
5 droplets or fewer, so every frozen track and every earlier result stands (test suite unchanged, 144 passed).

Exp 109's joint planning re-run with the fix (all 30 tasks):
  | router | on time | vs joint planning (limit 5) | s per task, median | max |
  |---|---|---|---|---|
  | sequential health-aware A* | 20.0 % | -46.7 [-63.3, -30.0] | 0.2 | 1 |
  | sequential reshaping (ours) | 33.3 % | -33.3 [-50.0, -16.7] | 1.7 | 5 |
  | joint planning, limit 5 | 66.7 % | +0.0 | 12.5 | 203 |
Every task now finishes (slowest 203 s, where CBS and the 9 fallback orders all fail and sequential routing takes
over; it delivered that task, late). Two tasks changed outcome against the first run (one gained, one lost), the
two stuck tasks are not on time; the rate is the same 66.7 %.

What this says
- The long tail of Exp 109 was a bug, not a property of joint planning; with the fix the 8-droplet large-chip result
  stands as stated there (+33 over sequential reshaping), with a worst case of about 3 minutes per task on one core.

Files: `medaroute/multi.py`, `experiments/exp109_large_chip.py` (ROUTERS and JOBS_FILE options),
`experiments/exp109_summary.py`, `results/large_chip/jobs_joint_fixed.jsonl`, `results/large_chip/SUMMARY.md`.

## 2026-12-28 (74): a 60 x 60 chip with 8 droplets (Experiment 109)

`make_multi` now takes the chip side from the track (`size`, 30 for every frozen multi-droplet track; their
fingerprints are unchanged). M-k4's construction on a 60 x 60 chip with 8 droplets, 30 and 50 % blocked, 15 tasks
each, one die, on time at 2 x the least time:
  | router | on time | vs joint planning (limit 5) | s per task, median | max |
  |---|---|---|---|---|
  | sequential health-aware A* | 20.0 % | -46.7 [-63.3, -30.0] | 0.2 | 1 |
  | sequential reshaping (ours) | 33.3 % | -33.3 [-50.0, -16.7] | 1.7 | 5 |
  | joint planning, limit 5 | 66.7 % | +0.0 | 11.8 | 866 |
[See (75): the stuck tasks were a fallback bug, fixed and re-run.] Two joint-planning tasks (50 % blocked, tasks 13 and 14) had not finished after 40 minutes each and were stopped;
they count as failures above. Without them: joint planning 69.2 %, sequential reshaping -35.4, health-aware A* -48.7.
A first run with 30 tasks per level was stopped after 2.5 hours for the same reason.

What this says
- On a chip four times larger with 8 droplets the joint planning lead is as large as with 4-5 droplets on the small
  chip (+33 over sequential reshaping), so the multi-droplet result is not an artefact of the 30 x 30 chip.
- The cost is planning time: the median joint task takes 12 s on one core, but the tail is long (one task 14 min,
  two over 40 min), from repeated joint re-plans. A real-time controller on large chips needs a planning time limit
  with a sequential fallback; that is the open engineering problem these runs show.
- joint-on-time-fast was left out: about 200 s per task on this chip.

Files: `medabench/tracks.py` (make_multi uses track.size), `experiments/exp109_large_chip.py`,
`experiments/exp109_summary.py`, `results/large_chip/`.

## 2026-12-28 (73): the midpoint reading of a 1-bit sensor with several droplets (Experiment 108)

`joint-hv-nodes-5-mid` (`medabench/multi.py`): joint planning with a 5-node CBS limit that plans on the bin-midpoint
estimate of a b-bit sensor (reading r < 1 taken as r + 1 / 2^(b+1), as hv-reshaping-mid, Exp 49). Track
M-hard-elfar-b1 (Exp 107), headline settings, 3 dice per task:
  | router | all tasks | routable tasks | vs joint planning (limit 5), routable |
  |---|---|---|---|
  | joint planning, limit 5 | 31.3 % | 55.2 % | +0.0 |
  | joint planning, limit 5, midpoint reading | 34.9 % | 60.8 % | +5.6 [+0.8, +10.6] |
(All tasks: +3.6 [+0.9, +6.6].) A first run with one die gave +5.6 [-1.5, +13.0] on routable tasks.

What this says
- As for one droplet (Exps 49, 80), reading a coarse sensor at the middle of its bin instead of its lower edge is a
  free gain: it recovers about half of the 11 points that the 1-bit sensor cost joint planning against 3 bits
  (Exp 107). Any router that plans on a quantised health map should use the midpoint.

Files: `medabench/multi.py` (`_midpoint_proxy`, JointNodes5Midpoint), `experiments/exp108_m_hard_b1_midpoint.py`,
`results/m_hard/elfar_b1_mid.npy`, `results/m_hard/SUMMARY.md`.

## 2026-12-28 (72): walled multi-droplet chips with a 1-bit sensor (Experiment 107)

Track `M-hard-elfar-b1`: M-hard-elfar (Exp 88) with a 1-bit health sensor; one die, fast routers, headline settings:
  | router | all tasks | routable tasks | vs joint planning (limit 5), routable |
  |---|---|---|---|
  | sequential health-aware A* | 7.0 % | 11.0 % | -42.9 [-51.1, -34.9] |
  | sequential reshaping (ours) | 19.7 % | 34.7 % | -19.2 [-27.0, -11.5] |
  | joint planning, limit 5 | 31.0 % | 53.9 % | +0.0 |
  | joint-on-time-fast | 32.0 % | 55.0 % | +1.1 [-2.0, +4.4] |
For comparison, with the 3-bit sensor (Exp 88, limit 120, 3 dice) joint planning delivered 65.3 % of routable tasks,
sequential reshaping 37.0 %, health-aware A* 12.7 %.

What this says
- With the coarsest sensor the ordering is unchanged and the joint planning lead stays large (+19 over sequential
  reshaping); the 1-bit sensor costs joint planning about 11 points of routable tasks against 3 bits (different
  dice and node limit, so read that as a rough figure), where a single droplet lost little (Exp 37) and the
  midpoint reading recovered most of it (Exp 80).
- The plan choice adds little at 1 bit (+1.1, n.s.): its on-time values come from the coarse sensed health.

Files: `medabench/tracks.py` (M-hard-elfar-b1), `experiments/exp107_m_hard_elfar_b1.py`, `results/m_hard/`.

## 2026-12-28 (71): the headline gains do not depend on how headline settings are chosen (Experiment 106)

v1.0 picks the medium and hard settings by the best router's on-time rate, and ours is often that router. The gains
of ours over every other router on the six boards of Exp 100 under three other choices (smallest gain with the lower
bound of its 95 % CI, then the largest):
  | board | v1.0 tiers | tiers by health-aware A* | settings with any on-time task | all settings |
  |---|---|---|---|---|
  | V-soft | +9.6 [+7.2] to +43.2 | +9.6 [+7.2] to +43.2 | +4.8 [+3.7] to +41.0 | +3.7 [+2.9] to +31.9 |
  | V-hard | +4.0 [+2.8] to +46.7 | +4.0 [+2.8] to +46.7 | +3.0 [+2.1] to +36.3 | +3.0 [+2.1] to +36.3 |
  | M | +11.4 [+9.3] to +44.8 | +14.8 [+12.8] to +64.9 | +9.9 [+8.7] to +52.8 | +8.7 [+7.6] to +46.2 |
  | V-soft-elfar | +9.2 [+6.8] to +41.8 | +9.2 [+6.8] to +41.8 | +6.2 [+4.7] to +41.9 | +3.4 [+2.6] to +23.3 |
  | V-hard-elfar | +8.9 [+7.1] to +27.4 | +9.2 [+7.1] to +30.3 | +6.2 [+5.0] to +18.7 | +6.2 [+5.0] to +18.7 |
  | M-2to1 | +10.5 [+8.3] to +48.4 | +13.5 [+11.4] to +65.7 | +9.2 [+8.0] to +53.4 | +8.1 [+7.0] to +46.7 |

What this says
- Choosing the headline by a router we did not write gives the same or larger gains; adding easy and near-impossible
  settings dilutes the points (every router scores near 100 % or 0 % there) but every gain stays clear of zero. The
  v1.0 tier rule does not favour ours.

Files: `experiments/exp106_tier_choice.py`, `results/holm/SUMMARY_tiers.md`.

## 2026-12-28 (70): how often the chip's health must be read (Experiment 105)

L-elfar (3-bit sensor), the router's health map refreshed only every N jobs (execution always uses the true current
health), mean per-job success over 10 chips x 1,000 jobs:
  | read every | ours | health-aware A* | ours vs health-aware A* |
  |---|---|---|---|
  | 1 job (benchmark) | 27.1 % | 23.4 % | +3.7 [+2.9, +4.5] |
  | 10 jobs | 27.1 % | 23.3 % | +3.8 [+2.8, +4.5] |
  | 100 jobs | 27.3 % | 21.9 % | +5.4 [+4.2, +6.6] |
  | 1000 jobs (once, when new) | 21.7 % | 10.8 % | +10.9 [+9.6, +12.2] |
The N = 1 row reproduces the stored benchmark results exactly. Read once on a fresh chip, health-aware A* is A*
(10.8 %, as A* on L-elfar) and ours is as good as Shiro 2022 (21.7 %, its L-elfar score): shape and speed alone.

What this says
- Ours needs a health read only every 100 jobs to keep its full chip-life performance (27.3 % vs 27.1 %), while
  health-aware A* already loses 1.5 points there; a controller can sense 100x less often than the benchmark assumes.
- Without any health reads, ours still doubles A* (shape and speed), and health adds the last 5.4 points; the two
  parts of the method fail gracefully and independently.

Files: `experiments/exp105_stale_health.py`, `results/stale_health/`.

## 2026-12-28 (69): the chip-life lead with deeper and shallower wear (Experiment 104)

Tracks `L-elfar-t35` and `L-elfar-t79` (frozen): L-elfar with Elfar et al.'s tau drawn from 0.3-0.5 (each electrode
degrades deeper) and 0.7-0.9 (shallower) instead of 0.5-0.7. Same scoring as Exp 103:
  | tau | ours | health-aware A* | Shiro 2022 | A* |
  |---|---|---|---|---|
  | 0.3-0.5 | 15.6 % | 13.4 % (+2.1 [+1.5, +2.8], 10/10) | 12.3 % (+3.3 [+2.8, +3.7], 10/10) | 6.4 % (+9.2, 10/10) |
  | 0.5-0.7 (Elfar) | 27.1 % | 23.4 % (+3.7 [+2.9, +4.5], 10/10) | 21.7 % (+5.5 [+4.7, +6.2], 10/10) | 10.8 % (+16.3, 10/10) |
  | 0.7-0.9 | 60.3 % | 53.7 % (+6.6 [+4.2, +8.4], 9/10) | 48.5 % (+11.8 [+9.9, +13.4], 10/10) | 24.0 % (+36.3, 10/10) |

What this says
- As for the wear rate (Exp 103), the relative gain over health-aware A* is the same across tau (+16 %, +16 %,
  +12 %); ours is ahead on 49 of the 50 chip comparisons with health-aware A* over the five wear settings, and on
  every chip against the others. The chip-life claim holds across both of Elfar's wear constants.

Files: `medabench/tracks.py` (tau, L-elfar-t35, L-elfar-t79), `medabench/tasks/L-elfar-t35.json`,
`medabench/tasks/L-elfar-t79.json`, `experiments/exp103_wear_rate.py` (now five rows), `results/wear_rate/`.

## 2026-12-28 (68): the chip-life lead under faster and slower wear (Experiment 103)

Tracks `L-elfar-w05` and `L-elfar-w2` (`medabench/tracks.py`, frozen): L-elfar with Elfar et al.'s per-electrode
c multiplied by 0.5 (wear twice as fast) and 2 (half as fast); same chips, sites and task orders. Mean per-job
success over 10 chips x 1,000 jobs, ours against each router (95 % CI over chips, chips on which ours is ahead):
  | wear | ours | health-aware A* | Shiro 2022 | A* |
  |---|---|---|---|---|
  | twice as fast | 13.8 % | 11.9 % (+1.9 [+1.4, +2.3], 10/10) | 11.1 % (+2.7 [+2.1, +3.3], 10/10) | 5.7 % (+8.1, 10/10) |
  | Elfar's rates | 27.1 % | 23.4 % (+3.7 [+2.9, +4.5], 10/10) | 21.7 % (+5.5 [+4.7, +6.2], 10/10) | 10.8 % (+16.3, 10/10) |
  | half as fast | 53.0 % | 46.4 % (+6.6 [+5.2, +7.9], 10/10) | 42.5 % (+10.5 [+9.2, +11.6], 10/10) | 21.5 % (+31.6, 10/10) |

What this says
- Ours is ahead on every chip at every wear rate. In relative terms the gain over health-aware A* is the same
  (+16 %, +16 %, +14 % more successful jobs), so the chip-life result does not depend on Elfar's measured wear
  constants; the point gain grows with the chip's life simply because there are more jobs left to win.

Files: `medabench/tracks.py` (wear_scale, L-elfar-w05, L-elfar-w2), `medabench/tasks/L-elfar-w05.json`,
`medabench/tasks/L-elfar-w2.json`, `experiments/exp103_wear_rate.py`, `results/wear_rate/`,
`results/benchmark/L-elfar-w05/`, `results/benchmark/L-elfar-w2/`.

## 2026-12-28 (67): the chip-life tracks, chip by chip (Experiment 102)

L-simple and L-elfar (10 chips each, a sequence of jobs per chip), ours against every other router: mean on-time
gain over chips (95 % CI, chips resampled), one-sided bootstrap p (20,000 resamples), Holm over the 10 comparisons:
  | track | other router | gain | Holm p | chips ours ahead |
  |---|---|---|---|---|
  | L-simple | health-aware A* | +9.8 [+8.8, +10.8] | 0.0005 | 10 of 10 |
  | L-simple | Shiro 2022 | +12.3 [+11.0, +13.5] | 0.0005 | 10 of 10 |
  | L-simple | A*, Keszocze 2017 | +28.2 [+25.6, +30.6] | 0.0005 | 10 of 10 |
  | L-simple | Elfar 2023 | +40.5 [+37.1, +43.8] | 0.0005 | 10 of 10 |
  | L-elfar | health-aware A* | +3.7 [+2.9, +4.5] | 0.0005 | 10 of 10 |
  | L-elfar | Shiro 2022 | +5.5 [+4.7, +6.2] | 0.0005 | 10 of 10 |
  | L-elfar | A*, Keszocze 2017 | +16.3 [+14.9, +17.8] | 0.0005 | 10 of 10 |
  | L-elfar | Elfar 2023 | +18.1 [+16.7, +19.4] | 0.0005 | 10 of 10 |

What this says
- Over a chip's whole life ours is ahead of every router on every one of the 10 chips of both chip-life tracks,
  and all 10 comparisons survive Holm; with Exps 100-101 that covers the single-droplet, multi-droplet and
  chip-life boards.

Files: `experiments/exp102_sequence_tests.py`, `results/holm/SUMMARY_sequence.md`.

## 2026-12-28 (66): ours wins setting by setting, not only on average (Experiment 101)

On the six boards of Exp 100, ours against every other router in each headline setting separately (95 % paired
bootstrap CI per setting, one die): 162 setting comparisons, ours clearly ahead in 156, level in 6, behind in none.
The 6 level settings: V-soft 50 % against health-aware A* (worst +2.0), V-hard 2-6 % against Shiro 2022 (three
settings; worst +0.3 at 10 %), and the lowest-blockage 2-droplet setting of M and M-2to1 against our sequential
reshaping (+1.0, +0.0). No published router is ahead of ours in any headline setting of any board.

What this says
- The leaderboard gains are not an average over wins and losses: ours is never behind in any setting, and the only
  ties are where a strong baseline nearly matches it (Shiro 2022 on lightly walled chips, health-aware A* on the
  most blocked soft chips, sequential routing where droplets rarely meet).

Files: `experiments/exp101_per_setting.py`, `results/holm/SUMMARY_per_setting.md`.

## 2026-12-28 (65): family-wise error control for the leaderboard claims (Experiment 100)

One-sided paired stratified bootstrap tests (20,000 resamples, tasks resampled within each headline setting, settings
weighted equally) of "ours beats router X" on the frozen v1.0 boards, one die: V-soft and V-hard (ours =
health- and velocity-aware reshaping, slack 1.5) against all 6 other routers each, and M (ours = joint planning,
slack 2) against all 5 others; 17 comparisons, Holm-corrected together.
- Every one of the 17 comparisons has p at the resampling bound (1 / 20,001); Holm-adjusted p = 0.00085 for all.
  The smallest gains, V-hard over Shiro 2022 (+4.0) and V-soft over health-aware A* (+9.6), survive as well.
- Extended to the Elfar-model boards V-soft-elfar and V-hard-elfar and the 2:1 board M-2to1 (34 comparisons
  together): all 34 at the bound, Holm-adjusted p = 0.0017; the smallest gain there is V-hard-elfar over
  health-aware A* (+8.9).

What this says
- Each "ours beats X" claim on the three main boards holds at a family-wise 5 % level (and at 0.1 %), so the paper
  can state every leaderboard comparison without a multiple-testing caveat.

Files: `experiments/exp100_holm.py`, `results/holm/SUMMARY.md`.

## 2026-12-28 (64): five droplets with 3 dice per task (Experiment 99)

Exp 97's tasks, 3 dice per task, fast routers, paired task bootstrap against joint planning with a 5-node limit:
  | router | on time | vs joint planning (limit 5) |
  |---|---|---|
  | sequential health-aware A* | 13.8 % | -40.2 [-44.4, -36.0] |
  | sequential reshaping (ours) | 16.4 % | -37.6 [-41.6, -33.4] |
  | joint planning, limit 5 | 54.0 % | +0.0 |
  | joint-on-time-fast | 59.6 % | +5.6 [+3.2, +8.1] |

What this says
- The one-die results of Exp 97 hold (54.3 / 17.0 / 60.7 there); with five droplets the deadline-aware plan choice
  is worth +5.6 with an interval well clear of zero.

Files: `experiments/exp99_five_droplets_dice.py`, `results/five_droplets/dice.npy`, `results/five_droplets/SUMMARY.md`.

## 2026-12-28 (63): the fast deadline-aware joint planner (Experiment 98)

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

## 2026-12-28 (62): five droplets (Experiment 97)

M-k4's tasks with k = 5 (the most the 30 x 30 chip places), 30-50 % blocked, 100 tasks per level, one die, on time
at 2 x the least time; planning time of the joint plan (ms, four workers on four cores):
  | router | on time | vs joint planning | planning ms, median | 90th pct |
  |---|---|---|---|---|
  | sequential health-aware A* | 13.0 % | -41.3 [-46.7, -36.0] | - | - |
  | sequential reshaping (ours) | 17.0 % | -37.3 [-43.0, -31.7] | - | - |
  | joint planning, CBS limit 5 | 54.7 % | +0.3 [-1.3, +2.0] | 1061 | 4174 |
  | joint planning (ours) | 54.3 % | +0.0 | 3511 | 11264 |
  | joint-on-time | 60.7 % | +6.3 [+3.0, +9.7] | 8445 | 25615 |

What this says
- The joint planning lead over sequential routing grows with the number of droplets: +11.4 with 2-3 droplets (M),
  +32.7 with 4 (M-k4), +37.3 with 5; sequential routing with reshaping falls to 17 %.
- The deadline-aware plan choice gains more as droplets are added: +1.6 (M), +2.7 (M-k4), +6.3 here, the first
  interval clearly above zero on one die.
- The 5-node limit still loses nothing (+0.3) at a third of the planning time.

Files: `experiments/exp97_five_droplets.py`, `results/five_droplets/`.

## 2026-12-28 (61): the small search limit with four droplets (Experiment 96)

`joint-hv-nodes-5` on M-k4 (4 droplets, 30-50 % blocked, one die), all three settings:
  | router | on time | vs joint planning |
  |---|---|---|
  | joint planning, CBS limit 5 | 65.7 % | -1.0 [-3.0, +1.0] |
  | joint planning (ours, limit 120) | 66.7 % | +0.0 |
  | joint-on-time | 69.3 % | +2.7 [-0.3, +5.7] |
  | sequential reshaping (ours) | 34.0 % | -32.7 [-38.7, -26.7] |
Scoring took 84 s on four cores.

What this says
- Even with four droplets, where the joint search has the most conflicts to resolve, a 5-node limit is within
  noise of 120 (-1.0). Across M, M-hard and M-k4 the search depth is not what makes joint planning win.

Files: `results/benchmark/M-k4/joint-hv-nodes-5.*`, `results/m_hard/Mk4_nodes5_long.csv`.

## 2026-12-28 (60): the small search limit on the main multi-droplet track (Experiment 95)

`joint-hv-nodes-5` scored on track M (multi-droplet, no walls, v1.0 headline settings, one die):
  | router | on time | vs joint planning |
  |---|---|---|
  | joint planning, CBS limit 5 | 45.3 % | +0.2 [-0.9, +1.4] |
  | joint planning (ours, limit 120) | 45.1 % | +0.0 |
  | sequential reshaping (ours) | 33.7 % | -11.4 [-13.6, -9.3] |
Scoring took 356 s on four cores, against about 2,400 s for the limit-120 ablations of Exp 84.

What this says
- With or without walls, a CBS limit of 5 nodes loses nothing (+0.2 here, +1.6 n.s. on M-hard) and is about 7x
  faster to score. The joint planning gain over sequential routing does not come from a deep search: a few
  conflict resolutions plus the prioritised space-time fallback are enough.

Files: `results/benchmark/multi-droplet/joint-hv-nodes-5.*` (`python -m medabench.score --router joint-hv-nodes-5
--track multi-droplet`), `results/m_hard/M_nodes5_long.csv`.

## 2026-12-28 (59): joint planning with a much smaller search limit (Experiment 94)

CBS node limit of joint planning (120 in joint-hv-reshaping) set to 5 and 20 (`joint-hv-nodes-5`, `-20`); routable
headline tasks of M-hard, 2 x deadline, one die; planning time of the plan itself (ms, four workers on four cores):
  | node limit | on time | vs 120 | planning ms, median | 90th percentile |
  |---|---|---|---|---|
  | 5 | 88.5 % | +1.6 [-1.4, +4.8] | 135 | 2015 |
  | 20 | 88.5 % | +1.6 [+0.0, +3.9] | 269 | 4959 |
  | 120 | 87.0 % | +0.0 | 421 | 26315 |

What this says
- A small search limit costs nothing on walled chips (if anything it is slightly better: when CBS runs out of nodes
  it falls back to prioritised space-time planning, which is good here) and cuts the 90th-percentile planning time
  13x. Joint planning does not need a long search to win; for a real-time controller, a limit of 5 to 20 nodes is
  the practical setting.
- The difference between limits is within one die's noise; the reference router keeps 120.

Files: `medabench/multi.py` (`max_nodes`, joint-hv-nodes-5/20), `experiments/exp94_cbs_budget.py`,
`results/m_hard/SUMMARY_cbs_budget.md`.

## 2026-12-28 (58): joint planning delivers all but one of the M-hard tasks known to be solvable (Experiment 93)

A task is serially routable when some order of moving the droplets one at a time, the others parked at their starts
or goals with one free electrode between droplets, reaches every goal: then it is certainly solvable. Headline
settings of M-hard (one die):
  | setting | routable (each droplet alone) | serially routable | joint planning delivers, of those |
  |---|---|---|---|
  | 2 droplets, 8 % walls | 49 | 48 | 48 |
  | 3 droplets, 6 % walls | 79 | 76 | 75 |
  | 3 droplets, 8 % walls | 43 | 33 | 33 |
Joint planning (joint-hv-reshaping) delivers 156 of the 157 serially routable tasks, and 10 of the 14 routable tasks
that have no serial order (it passes droplets where parking would block). The one miss is a task where CBS returns
no plan; `joint-on-time-serial` (`medabench/multi.py`), which falls back to the serial plan, delivers it (late).
The other 4 residual failures have no serial order and CBS finds no plan with a 16x larger node limit on the first
of them (Exp 92 note); they may be unsolvable.

What this says
- On walled multi-droplet chips joint planning delivers 99.4 % of the tasks known to be solvable; the remaining
  failures of Exp 91 are, with one exception, tasks where the droplets' own starts and goals block each other.
- For v1.1, "every droplet's goal reachable" (proposal 9) is the right cheap filter; "serially routable" is a
  stricter one that drops 8 % more tasks and leaves joint planning almost nothing to fail on.
- A check written earlier in this experiment wrongly treated high-cost paths as blocked; the numbers above use
  parked droplets as walls (`_parked`).

Files: `medabench/multi.py` (`_parked`, `_serial_plan`, JointOnTimeSerial), `experiments/exp93_serial_routable.py`,
`results/m_hard/SUMMARY_serial.md`.

## 2026-12-28 (57): re-planning after waits does not remove the last deadlocks (Experiment 92)

`joint-on-time-replan` (Exp 76) scored on M-hard (one die), routable headline tasks, against joint-on-time:
  | deadline | joint planning | joint-on-time | joint-on-time-replan |
  |---|---|---|---|
  | 1.5 x | 44.2 % (-2.0 [-4.9, +0.4]) | 46.2 % | 46.5 % (+0.3 [-3.7, +4.3]) |
  | 2 x | 87.0 % (-5.0 [-8.8, -1.9]) | 92.0 % | 90.8 % (-1.2 [-3.2, +0.0]) |
  | 3 x | 95.8 % (-0.8 [-2.3, +0.0]) | 96.6 % | 95.8 % (-0.8 [-2.3, +0.0]) |
All three leave the same 5 of 171 routable tasks undelivered.

What this says
- As on M without walls (Exp 76), re-planning after waits buys nothing, and here it does not unlock the 5 residual
  deadlocks either: they come from the plan itself, not from execution drifting off it. joint-on-time stays the
  strongest multi-droplet router; the 3 % residue needs a planner that can search past CBS's node limit.

Files: `results/benchmark/M-hard/joint-on-time-replan.*` (`python -m medabench.score --router joint-on-time-replan
--track M-hard`), analysis inline in this entry (same masks as Exp 87, times as Exp 90).

## 2026-12-28 (56): why routers fail on routable M-hard tasks (Experiment 91)

Every routable headline task a router did not deliver (one die, stored seeds; every re-run reproduced the stored
result), classified at its end:
  | router | undelivered routable tasks | deadlock, waiting en route | still moving | stuck retrying a worn step |
  |---|---|---|---|---|
  | sequential reshaping (ours) | 37 of 171 | 35 | 2 | 0 |
  | joint planning, fixed shape | 23 of 171 | 22 | 1 | 0 |
  | joint planning (ours) | 5 of 171 | 5 | 0 | 0 |

What this says
- Failures on walled multi-droplet chips are deadlocks, not wear: droplets wait for each other in a corridor and
  re-planning with the others as obstacles finds no way round. No undelivered task ends with a droplet retrying a
  worn electrode, and none ends in a merge.
- It is the same failure as in Liang et al.'s simulator (Exp 73), where all planner failures with more droplets were
  deadlocks; the windowed space-time planner (Exp 74) and joint planning here are the two fixes, and joint planning
  leaves 3 % of routable tasks deadlocked.

Files: `experiments/exp91_seq_failures.py`, `results/m_hard/SUMMARY_failures.md`.

## 2026-12-28 (55): M-hard at other deadlines (Experiment 90)

Routable headline tasks of M-hard, one die (stored delivery times), on time at s x the least time:
  | router | 1.5 x | 2 x | 3 x | 4 x |
  |---|---|---|---|---|
  | sequential health-aware A* | 11.0 % | 23.6 % | 32.8 % | 36.2 % |
  | sequential Shiro 2022 | 25.6 % | 51.4 % | 66.9 % | 71.8 % |
  | sequential reshaping (ours) | 30.7 % | 49.3 % | 69.2 % | 74.4 % |
  | joint, fixed shape | 28.9 % | 62.7 % | 80.4 % | 84.9 % |
  | joint, health ignored | 39.3 % | 84.8 % | 94.2 % | 95.8 % |
  | joint, speed ignored | 37.7 % | 86.6 % | 95.8 % | 96.6 % |
  | joint planning (ours) | 44.2 % | 87.0 % | 95.8 % | 96.6 % |
  | joint-on-time | 46.2 % | 92.0 % | 96.6 % | 96.6 % |
Differences against joint planning with 95 % CIs are in `results/m_hard/SUMMARY_deadline.md`.

What this says
- The ranking of the main routers is the same at every deadline; sequential routing never catches up (it still
  misses a quarter of routable tasks at 4 x, where joint planning delivers 97 %), so the gap is coordination, not
  speed.
- On walled chips health and speed matter only at the tightest deadline (1.5 x: -4.8 and -6.5, borderline); at
  2 x and above they are within noise, as Exp 84 found at 2 x. Reshaping matters at every deadline.
- The deadline-aware plan choice gains most at 2 x (+5.0 [+1.9, +8.8] on routable tasks), matching Exp 85.

Files: `experiments/exp90_m_hard_deadline.py`, `results/m_hard/SUMMARY_deadline.md`.

## 2026-12-28 (54): the single-droplet walled board on routable tasks only (Experiment 89)

V-hard, stored per-task results (one die), tasks whose goal is reachable with reshaping (Exp 44); headline levels
2-15 % walls (the same set either way; tiers by this script's rule, best router on time):
  | router | all tasks | routable | vs health-aware A*, all | vs health-aware A*, routable |
  |---|---|---|---|---|
  | deadline-dp | 46.6 % | 76.0 % | +13.1 [+11.5, +14.7] | +25.6 [+22.1, +29.1] |
  | hv-reshaping (ours) | 46.0 % | 74.8 % | +12.5 [+11.0, +14.1] | +24.4 [+21.0, +27.7] |
  | shiro2022 | 42.6 % | 70.6 % | +9.1 [+7.5, +10.8] | +20.1 [+16.5, +23.8] |
  | keszocze2017 | 33.4 % | 55.9 % | -0.0 [-1.6, +1.5] | +5.4 [+2.2, +8.7] |
  | health-astar | 33.5 % | 50.5 % | +0.0 | +0.0 |
  | astar | 27.3 % | 42.9 % | -6.1 [-7.3, -5.0] | -7.6 [-9.5, -5.8] |
  | elfar2023 | 6.9 % | 12.1 % | -26.6 [-28.3, -24.9] | -38.4 [-41.7, -35.2] |
  | elfar2023-time | 4.5 % | 8.0 % | -29.0 [-30.7, -27.2] | -42.5 [-45.9, -39.0] |

What this says
- As for several droplets (Exp 87), about a third of V-hard's headline tasks cannot be routed by anyone; on the
  rest ours delivers 75 % on time and its lead over health-aware A* doubles (+24.4). The ranking is unchanged.
- Routability is defined with reshaping, so routers that never reshape (health-aware A*, A*) lose tasks a reshaping
  router could do; that is the comparison the paper makes, but the routable numbers should be labelled that way.

Files: `experiments/exp89_v_hard_routable.py`, `results/reachable/SUMMARY_v_hard_routable.md`.

## 2026-12-28 (53): several droplets with walls under Elfar's move model and a 3-bit sensor (Experiment 88)

Track `M-hard-elfar` (`medabench/tracks.py`): the M-hard tasks with Elfar et al.'s frontier move model, routers
planning from a 3-bit health sensor (execution uses the true health). Headline settings, 3 dice per task, paired
task bootstrap against joint planning:
  | router | all tasks | routable tasks | vs joint planning, routable |
  |---|---|---|---|
  | sequential health-aware A* | 7.7 % | 12.7 % | -52.6 [-58.9, -46.2] |
  | sequential reshaping (ours) | 20.7 % | 37.0 % | -28.3 [-34.3, -22.1] |
  | joint planning, fixed shape | 24.2 % | 41.9 % | -23.4 [-29.8, -17.1] |
  | joint planning (ours) | 37.6 % | 65.3 % | +0.0 |

What this says
- The multi-droplet ordering of Exp 86 holds unchanged under the second move model and a coarse sensor: joint
  planning with reshaping first, every gap clear of zero. Frontier moves are harder (65 % vs 87 % on routable tasks).
- With the single-droplet frontier results (Exps 37, 55, 57), every claim now holds on both move models, with and
  without walls, one droplet or several.

Files: `medabench/tracks.py` (M-hard-elfar), `experiments/exp88_m_hard_elfar.py`, `results/m_hard/`.

## 2026-12-28 (52): many M-hard tasks cannot be routed at all (Experiment 87)

Share of M-hard tasks in which every droplet's goal is reachable from its start with reshaping (walls only):
  | walls | 2 % | 4 % | 6 % | 8 % |
  |---|---|---|---|---|
  | 2 droplets | 100 % | 99 % | 92 % | 49 % |
  | 3 droplets | 100 % | 93 % | 79 % | 43 % |
The headline settings (2 droplets at 8 %, 3 at 6 and 8 %) are 57 % routable, so 43 % of their tasks are failures for
every router. Exp 86's 5-dice results on the routable tasks only:
  | router | all tasks | routable tasks | vs joint planning, routable |
  |---|---|---|---|
  | sequential health-aware A* | 13.9 % | 23.0 % | -64.4 [-70.7, -57.9] |
  | sequential reshaping (ours) | 29.5 % | 52.0 % | -35.4 [-41.5, -29.3] |
  | joint planning, fixed shape | 37.1 % | 63.4 % | -24.0 [-30.1, -17.9] |
  | joint planning (ours) | 50.5 % | 87.4 % | +0.0 |
  | joint-on-time | 52.2 % | 90.5 % | +3.1 [+1.2, +5.3] |

What this says
- Paired differences on all tasks were not wrong (impossible tasks add 0 to both sides) but understated: on the
  tasks a router can do anything about, joint planning delivers 87 % on time and every gap is about 1.7x larger.
- Fixed-shape planners are penalised by design here (routable is defined with reshaping), which is the point of the
  comparison; reading their deficit as "tasks that need reshaping" is fair.
- The v1.1 proposal for M-hard now asks for routable tasks only (proposal 9), as Exp 44 found for V-hard.

Files: `experiments/exp87_m_hard_routable.py`, `results/m_hard/SUMMARY_routable.md`.

## 2026-12-28 (51): M-hard with 5 dice per task (Experiment 86)

Headline settings of M-hard (2 droplets at 8 %, 3 droplets at 6 and 8 % walls), 100 tasks each, 5 dice per task,
paired task bootstrap against joint planning:
  | router | on time | vs joint planning |
  |---|---|---|
  | sequential health-aware A* | 13.9 % | -36.5 [-41.5, -31.7] |
  | sequential reshaping (ours) | 29.5 % | -20.9 [-25.0, -17.1] |
  | joint planning, fixed shape | 37.1 % | -13.4 [-17.1, -9.9] |
  | joint planning (ours) | 50.5 % | +0.0 |
  | joint-on-time | 52.2 % | +1.7 [+0.7, +2.9] |

What this says
- The one-die numbers of Exp 81 hold (50.3, 28.0, 37.0 there). The plan choice gain on walled chips is +1.7 with
  5 dice (one die gave +2.7 [+1.0, +4.7]); same size as on M (+1.6) and M-k4.
- On walled multi-droplet chips, joint planning with reshaping is 3.6x the strongest published-style sequential
  router (health-aware A*).

Files: `experiments/exp86_m_hard_dice.py`, `results/m_hard/dice.npy`, `results/m_hard/SUMMARY.md`.

## 2026-12-28 (50): the plan choice at other deadlines (Experiment 85)

Exact on-time values (no dice) of joint planning's CBS plan and of the best candidate plan (joint-on-time's choice
for that deadline), M headline settings:
  | deadline | CBS plan | best candidate | gain |
  |---|---|---|---|
  | 1.5 x | 10.6 % | 11.4 % | +0.8 |
  | 2 x (v1.0) | 48.3 % | 50.2 % | +1.9 |
  | 3 x | 91.6 % | 92.4 % | +0.8 |

What this says
- The choice helps at every deadline, most where on-time chances are in the middle (2 x), where a different droplet
  order shifts the most probability across the deadline; at 1.5 x almost no plan is on time, at 3 x almost every
  plan is. It also supports v1.0's 2 x deadline for M: that is where coordination choices are visible.
- The 2 x exact gain (+1.9) matches the measured +1.6 (Exps 61, 70).

Files: `experiments/exp85_plan_choice_slack.py`, `results/plan_choice_slack/`.

## 2026-12-28 (49): speed inside joint planning, and the full ablation with several droplets (Experiment 84)

Ablation `joint-health-only` (`medabench/multi.py`): joint planning with reshaping and the health-only step cost 1 / p
(shape-dependent speed ignored when planning; the chip still moves at shape-dependent speed).
  | joint planning ... | M (no walls, 1 die) | M-hard (walls) |
  |---|---|---|
  | with health, speed and reshaping (ours) | 45.1 % | 50.3 % |
  | without speed | 30.8 % (-14.3 [-17.0, -11.7]) | 50.0 % (-0.3 [-2.7, +2.0]) |
  | without health | 27.5 % (-17.6 [-20.2, -15.0]) | 49.3 % (-1.0 [-3.0, +1.0]) |
  | without reshaping | 37.7 % (-7.4 [-9.8, -5.2]) | 37.0 % (-13.3 [-17.7, -9.3]) |

What this says
- The single-droplet ablation (Exp 35) holds with several droplets. Without walls, health (-17.6) and speed
  (-14.3) carry the gain and reshaping adds -7.4; with walls, reshaping is the whole story (-13.3) and health and
  speed are within noise.
- One method, three ingredients, each needed in its own regime; joint planning then adds coordination on top.

Files: `medabench/multi.py` (JointHealthOnly), `experiments/exp81_m_hard.py`, `results/m_hard/`.

## 2026-12-28 (48): health inside joint planning (Experiment 83)

Ablation `joint-time-only` (`medabench/multi.py`): joint planning with reshaping and the time-only step cost (health
ignored when planning).
  | track | joint planning | health ignored | fixed shape (Exp 82) |
  |---|---|---|---|
  | M (frozen, no walls, 1 die) | 45.1 % | 27.5 % (-17.6 [-20.2, -15.0]) | 37.7 % (-7.4) |
  | M-hard (walls) | 50.3 % | 49.3 % (-1.0 [-3.0, +1.0]) | 37.0 % (-13.3) |
(sequential Shiro 2022, also health-blind: 23.3 % on M, 29.3 % on M-hard)

What this says
- The single-droplet ablation (Exp 35) carries over to several droplets: without walls health is the largest
  ingredient (-17.6 without it, -7.4 without reshaping); with walls shape is (-13.3) and health adds nothing
  measurable (-1.0, interval includes 0), because walls, not dead electrodes, decide where droplets can go.

Files: `medabench/multi.py` (JointTimeOnly), `experiments/exp81_m_hard.py`, `results/m_hard/`.

## 2026-12-28 (47): reshaping inside joint planning on walled chips (Experiment 82)

Ablation `joint-fixed-shape` (`medabench/multi.py`): joint planning (CBS + ADG, our step cost) with the droplets' shape
fixed. M-hard, same tiers as Exp 81: 37.0 % against 50.3 % for joint planning with reshaping, -13.3 [-17.7, -9.3].
Fixed-shape joint planning is still ahead of sequential fixed-shape planning (14.3 %), so with walls both ingredients
add roughly equally: coordination +22.7 points (14.3 -> 37.0) and reshaping +13.3 (37.0 -> 50.3), then the
deadline-aware plan choice +2.7.
- On the frozen M track (no walls, 3:1 shapes, 1 die): fixed-shape joint planning 37.7 % against 45.1 %
  (-7.4 [-9.8, -5.2]); sequential health-aware A* 27.9 %, sequential reshaping 33.7 %. Without walls coordination
  adds +9.8 (27.9 -> 37.7) and reshaping +7.4 (37.7 -> 45.1); with walls both are larger (+22.7 and +13.3).

Files: `medabench/multi.py` (JointFixedShape), `experiments/exp81_m_hard.py`, `results/m_hard/`.

## 2026-12-28 (46): several droplets on chips with walls (Experiment 81)

New track variant M-hard: 2 or 3 droplets on chips with walls (2-8 %) and graded health as on V-hard, 2:1 shapes,
100 tasks per setting, deadline 2 x, frozen. Tiers from this set's own results (headline settings: 2 droplets at
8 %, 3 droplets at 6 and 8 %); paired bootstrap against joint planning:
  | router | headline on time | vs joint planning |
  |---|---|---|
  | joint, plan chosen for the deadline | 53.0 % | +2.7 [+1.0, +4.7] |
  | joint planning (ours) | 50.3 % | 0 |
  | sequential Shiro 2022 | 29.3 % | -21.0 [-25.7, -16.7] |
  | sequential reshaping (ours) | 28.0 % | -22.3 [-27.3, -17.7] |
  | sequential health-aware A* | 14.3 % | -36.0 [-41.3, -30.7] |

What this says
- With walls, coordinating the droplets matters even more than on soft chips: joint planning is 22 points ahead of
  sequential reshaping (10.4 on M, Exp 70), because droplets meet in the few gaps between walls.
- Reshaping keeps its walled-chip role with several droplets: every reshaping router is far ahead of sequential
  health-aware A* (fixed shape), by 13.7 points and more.
- The deadline-aware plan choice gains here too (+2.7), the fourth multi-droplet setting where it helps.

Files: `medabench/tracks.py` (make_multi hard mode, M-hard), `medabench/tasks/M-hard.json`,
`experiments/exp81_m_hard.py`, `results/m_hard/`, `results/benchmark/M-hard/`.

## 2026-12-28 (45): the deadline-aware DP with a 1-bit sensor (Experiment 80)

New `deadline-dp-mid`: the DP planning on the bin-midpoint health estimate (Exp 49).
  | router | V-hard-elfar-b1 on time | vs health-aware A* | L-elfar-b1 on time | vs health-aware A* |
  |---|---|---|---|---|
  | health-aware A* | 20.7 % | 0 | 19.6 % | 0 |
  | ours | 28.0 % | +7.3 [+5.5, +8.9] | 17.8 % | -1.8 [-3.0, -0.8] |
  | ours + midpoint | 31.1 % | +10.4 [+8.6, +12.3] | 25.3 % | +5.7 [+4.7, +6.5] |
  | deadline-aware DP | 31.3 % | +10.6 [+8.8, +12.5] | 24.2 % | +4.7 [+3.4, +5.5] |
  | deadline-aware DP + midpoint | 33.3 % | +12.5 [+10.5, +14.6] | 24.8 % | +5.2 [+4.3, +5.9] |

What this says
- On single tasks the two fixes add up: with a 1-bit sensor the DP with the midpoint estimate is best (+12.5), 2 points
  over either fix alone.
- On a wearing chip with a 1-bit sensor the DP alone already removes our router's reversal (-1.8 -> +4.7): its
  deadline-awareness offsets the coarse readings. Over a sequence, ours + midpoint stays best (25.3 %, first late
  job at 98), as in Exp 58: per-job optimality is not sequence optimality.

Files: `medabench/routers.py` (DeadlineDPMidpoint), `experiments/exp80_dp_midpoint.py`, `results/dp_midpoint/`,
`results/benchmark/*-b1/deadline-dp*`.

## 2026-12-28 (44): a cheap catch-up rule instead of the deadline-aware DP (Experiment 79, negative)

`hv-catchup` (`medabench/routers.py`): follow our route; once the expected time of the rest exceeds the time left to
the deadline, re-plan the rest with the time-only cost (the fastest route, ignoring retries). 5 dice per task,
headline settings: V-hard-elfar ours 30.1 %, catch-up 20.6 %, DP 32.2 %; V-soft 47.8 %, 38.7 %, 49.1 %; catch-up
minus ours -9.5 [-10.5, -8.5] and -9.1 [-10.2, -8.0]. A strong negative result: gambling on the fastest route when
behind loses badly, because on hard tasks the expected time already exceeds the deadline at the start and the
health-blind route fails more. The DP's small gain comes from weighing each step's risk against the time left,
which a switch rule cannot imitate; the DP itself (tens of ms) is the practical deadline-aware router.

Files: `medabench/routers.py` (HVCatchUp), `experiments/exp79_catchup.py`, `results/catchup/`.

## 2026-12-28 (43): planning window of the windowed planner (Experiment 78)

4 droplets, degrade 0.5, chips 0-4, first 500 games each:
  | window (steps) | all arrived | clean | seconds per game |
  |---|---|---|---|
  | 4 | 76.4 % | 53.3 % | 0.07 |
  | 8 (Exp 74) | 81.7 % | 56.5 % | 0.20 |
  | 16 | 83.3 % | 58.4 % | 0.66 |
(Exp 21 planner on the same games: about 71-72 %.) Every window beats the Exp 21 planner; the gain saturates past 8
steps (+1.6 points for 3.3 x the time), so 8 is a reasonable default and 16 is the choice where time allows.

Files: `experiments/exp78_window_size.py`, `results/liang_windowed/SUMMARY_window.md`.

## 2026-12-28 (42): health against coordination in Liang et al.'s simulator (Experiment 77)

The windowed space-time planner with health ignored when planning (`WindowedPlanner(health_aware=False)`), against
the health-aware windowed planner and the Exp 21 health-aware planner; all droplets arrived, 5 chips x 2,000 games:
  | degrade | droplets | Exp 21 planner (health-aware) | windowed, health-blind | windowed, health-aware |
  |---|---|---|---|---|
  | 0.5 | 2 | 95.9 % | 99.1 % | 98.5 % |
  | 0.5 | 4 | 71.9 % | 81.4 % | 81.2 % |
  | 1.0 | 2 | 43.6 % | 35.5 % | 46.3 % |
  | 1.0 | 4 | 9.2 % | 8.3 % | 11.2 % |

What this says
- With half the electrodes degradable, the windowed planner's whole gain is coordination: ignoring health costs
  nothing (it is even 0.2-0.6 points ahead, within noise).
- With every electrode degradable, health is indispensable: the health-blind windowed planner falls below the plain
  health-aware planner (35.5 % against 43.6 % with 2 droplets), and only both together give the best result.
- So each ingredient matters in the regime it is built for, the same pattern as on our tracks (health and speed on
  soft chips, shape on walls, coordination with several droplets).

Files: `medaroute/liang_env.py` (health_aware option), `experiments/exp77_windowed_blind.py`,
`results/liang_windowed/SUMMARY_blind.md`.

## 2026-12-28 (41): pilot, re-planning after waits (Experiment 76, negative)

`joint-on-time-replan` (`medabench/multi.py`): joint-on-time that, once a droplet has waited 3 time steps for the
planned order while no droplet is moving, re-plans from where the droplets are with the same deadline-aware choice
for the time left. Pilot, 40 tasks x 5 dice: 3 droplets at 40 %: 77.5 % against 80.5 %; 2 droplets at 50 %: 48.0 %
against 47.0 %. No gain. As Exp 60's probe found, droplets rarely wait on each other, so the execution loss is not
idle waiting that a re-plan could recover; it is the planned order itself delaying the droplets after a failed move.

## 2026-12-28 (40): the windowed space-time planner on the frozen LG board (Experiment 75)

LG v1.0 (Liang et al.'s simulator, degrade 0.5, n = 2 / 3 / 4, 5 chips x 2,000 frozen games), v1.0 sequence scoring
against the health-aware planner (per-chip bootstrap). The three Exp 29 routers were re-run and reproduce the
leaderboard exactly (67.9 / 66.8 / 32.0 %). Pooled over the three settings:
  | router | on time (clean success) | vs health-aware planner | usable life (games) | vs ref | dead at end |
  |---|---|---|---|---|---|
  | windowed space-time planner | 74.8 % | +7.0 [+6.5, +7.4] | 1,409 | +223 [+89, +362] | 613 |
  | health-aware planner (Exp 21) | 67.9 % | 0 | 1,186 | 0 | 571 |
  | health-blind planner | 66.8 % | -1.1 [-1.6, -0.6] | 1,085 | -100 | 555 |
  | static router (Liang baseline) | 32.0 % | -35.8 | 326 | -859 | 557 |

What this says
- The windowed planner is the new best router on LG: +7.0 points of clean games and 223 more games of usable chip
  life. The extra dead electrodes at the end (613 against 571) come from the extra games it completes.
- The other two frozen LG wear settings (`DEGRADE=0.0` / `1.0`), pooled over 2-4 droplets:
  degrade 0.0 (no wear): 79.9 % against 69.3 %, +10.7 [+10.2, +11.1] clean games, +477 games of life;
  degrade 1.0 (every electrode wears): 22.9 % against 20.1 %, +2.9 [+2.6, +3.2], +62 games of life.
  The less the wear, the more coordination decides, and the larger the gain. With every electrode wearing,
  health-blind planning falls 4.2 points behind; health and coordination both matter there.
- Per setting (`results/lg_board/SUMMARY.md` and `LG_n*_pooled.csv`): the gain grows with the number of droplets, as in Exp 74.

Files: `medaroute/runner.py` (LG_EXTRA), `experiments/exp75_lg_board.py`, `results/lg_board/`.

## 2026-12-28 (39): windowed space-time planning in Liang et al.'s simulator (Experiment 74)

New `liang_env.WindowedPlanner`: every step, unfinished droplets plan in a fixed priority order (longest expected
route first) with a space-time A* over the next 8 steps (their 8 moves, cost 1 / p; no state within their
contamination distance of a higher-priority droplet's planned position, of a droplet resting at its goal, or, at the
next step, of where any other droplet is now, since a failed move leaves it there); beyond the window the cost-to-go,
recomputed with resting droplets as obstacles when one arrives. Their rules unchanged: no wait action (a droplet
that must give way steps aside and back). Degrade 0.5, chips 0-4, 2,000 games in a row each:
  | droplets | arrived: planner / windowed | gain | clean (no too-close step): planner / windowed | gain |
  |---|---|---|---|---|
  | 2 | 95.9 / 98.5 % | +2.6 +- 0.6 | 89.4 / 93.0 % | +3.6 +- 0.6 |
  | 3 | 85.9 / 92.8 % | +6.9 +- 1.5 | 68.6 / 76.4 % | +7.9 +- 1.5 |
  | 4 | 71.9 / 81.2 % | +9.3 +- 1.3 | 45.6 / 55.1 % | +9.4 +- 1.7 |
(+- is a 95 % t interval over the 5 chips; steps per game also fall, 42.2 -> 37.2 with 4 droplets)

What this says
- Coordinating in space and time removes much of the "4-droplet collapse" of Exp 73: +9.3 points of games where
  every droplet arrives and +9.4 of clean games with 4 droplets, with gains growing with the number of droplets.
- Degrade 1.0 (every electrode degradable; `DEGRADE=1.0`): arrived 43.6 / 46.3 % (+2.7 +- 1.2), 19.1 / 21.3 % (+2.1 +- 0.6),
  9.2 / 11.2 % (+2.1 +- 0.4) with 2 / 3 / 4 droplets; clean +3.3, +3.0, +2.3. Smaller but significant gains: here the
  chips wear out within a few hundred games and wear, not coordination, limits every planner.
- It confirms on a second, independent simulator what M showed (Exps 60, 61): with several droplets the headroom
  is coordination. It also gives the LG compatibility track (backlog Q4) a stronger reference router than Exp 21's.

Files: `medaroute/liang_env.py` (WindowedPlanner), `tests/test_liang_reshape.py` (1 test),
`experiments/exp74_liang_windowed.py`, `results/liang_windowed/`.

## 2026-12-28 (38): why the Exp 21 planner fails with more droplets in Liang et al.'s simulator (Experiment 73, backlog S4)

Liang et al.'s 30 x 60 chip, degrade 0.5, chips 0-4, first 400 games each, the health-aware PlannerAgent. Each
droplet that did not arrive is classed by its last 30 steps and its surroundings at the step limit:
  | droplets | games failed | unfinished droplets | facing another moving droplet | behind a droplet resting at its goal | on worn electrodes | other |
  |---|---|---|---|---|---|---|
  | 2 | 74 of 2,000 (3.7 %) | 110 | 65 % | 35 % | 0 % | 0 % |
  | 3 | 282 (14.1 %) | 435 | 66 % | 34 % | 0 % | 0 % |
  | 4 | 545 (27.2 %) | 881 | 67 % | 33 % | 0 % | 0 % |

What this says
- The "4-droplet collapse" is a coordination failure, not wear: every unfinished droplet is stuck (at most 3
  distinct centres in its last 30 steps), two thirds head-on with another moving droplet, one third behind a
  droplet that has arrived and rests on its way. None is stuck on worn electrodes.
- The per-step greedy planner with a spacing penalty has no way to resolve a head-on meeting or route around a
  resting droplet in time. The fix is the one that worked on our M track: joint planning in space and time
  (CBS, Exp 13), not better health handling. It agrees with Exp 60 (M headroom is coordination).

Files: `experiments/exp73_liang_four_droplet_failures.py`, `results/liang_four_droplets/`.

## 2026-12-27 (37): exact on-time plan choice against the learned plan critic on track ML (Experiment 72)

Exp 20's 600 ML test tasks (4 droplets on 30 x 30, 3 on 40 x 40, 20-40 % blocked) rebuilt with Exp 20's own code
(same seeds and candidate plans; the rebuilt joint-plan result equals Exp 42's stored one on 600 of 600 tasks),
every candidate run on the same 8 dice, Exp 20 executor, deadline 1.5 T. The new column picks the candidate with the
highest exact on-time probability (`medabench.multi._plan_on_time`), with no learning and no simulation:
  | method | on time | vs joint plan |
  |---|---|---|
  | joint plan (Exp 13) | 53.1 % | 0 |
  | learned plan critic, seeds 0 / 1 / 2 | 56.9 / 56.6 / 56.9 % | +3.8 / +3.5 / +3.8 |
  | simulation pick, 40 runs per plan | 57.4 % | +4.2 [+3.0, +5.5] |
  | exact on-time choice | 57.2 % | +4.1 [+2.8, +5.4] |
  | best plan for these dice (bound) | 60.2 % | +7.1 [+5.8, +8.3] |

What this says
- The exact on-time value matches the learned critic (+4.1 against +3.5 to +3.8) and 40 simulations per plan
  (+4.2), with no training data, no network and a few ms per task.
- This revises Exp 42's reading ("learning pays for choosing among joint plans"): what pays is choosing by on-time
  chance instead of expected time; a closed-form value does it as well as the critic. For the paper, the critic is a
  learned approximation of `_plan_on_time`, and the simpler method should be the reference.

Files: `experiments/exp72_exact_choice_ml.py`, `results/exact_choice_ml/` (SUMMARY.md, rows.jsonl).

## 2026-12-27 (36): pilot, a wider candidate set for the deadline-aware plan choice (Experiment 71, negative)

`joint-on-time-wide` (`medabench/multi.py`): candidates built under three step costs (expected time, time only,
health only), each with CBS and every droplet order, then the same exact on-time choice. Pilot, 40 tasks x 5 dice:
2 droplets at 40 %: 85.5 % against joint-on-time 86.0 %; 3 droplets at 40 %: 81.5 % against 80.5 %. No gain, 3 x the
planning time; plans built with the expected-time cost already contain the best choices. Refactor check:
joint-on-time with the new `_candidates` method reproduces the stored Exp 61 per-task results exactly.

## 2026-12-27 (35): the multi-droplet board with 5 dice per task (Experiment 70)

Headline settings of M, 5 dice per task (joint planning and joint-on-time reused from Exps 60 and 61, same seeds),
paired against joint planning over tasks:
  | router | on time | vs joint planning |
  |---|---|---|
  | joint, plan chosen for the deadline | 47.3 % | +1.6 [+1.0, +2.2] |
  | joint planning (ours) | 45.7 % | 0 |
  | sequential reshaping (ours) | 35.3 % | -10.4 [-11.8, -9.0] |
  | sequential health-aware A* | 28.5 % | -17.2 [-18.7, -15.6] |
  | sequential Shiro 2022 | 24.0 % | -21.7 [-23.2, -20.1] |
  | Liang 2021 (multi-agent RL, rebuilt) | 3.7 % | -42.0 [-43.5, -40.6] |
  | Liang 2021 + health map (Exp 39) | 0.4 % | -45.3 [-46.7, -43.9] |

What this says
- The one-die board's order on M holds with 5 dice; every pair is separated. These are the M numbers to quote.
- Reshaping helps within each planning scheme (sequential reshaping +6.8 over sequential health-aware A*), and
  planning the droplets together adds another 10.4; choosing the plan for the deadline adds 1.6 more.

Files: `experiments/exp70_m_five_dice.py`, `results/m_five_dice/`.

## 2026-12-27 (34): planning time of the new routers (Experiment 69)

Median and 90th percentile per task, one core in Python (other jobs not running):
  | router | track | median | 90th percentile |
  |---|---|---|---|
  | ours (hv-reshaping) | V-soft 30-50 % | 5.7 ms | 13.8 ms |
  | deadline-dp | V-soft 30-50 % | 42 ms | 51 ms |
  | joint planning | M (2-3 droplets, 40-50 %) | 0.18 s | 3.6 s |
  | joint, plan chosen for the deadline | M | 0.42 s | 5.7 s |
  | joint planning | M-k4 (30-40 %) | 1.5 s | 7.7 s |
  | joint, plan chosen for the deadline | M-k4 | 3.1 s | 12.1 s |

What this says
- The optimal on-time router costs about 7 x our router (42 against 6 ms), still far below one actuation cycle of a
  MEDA chip at the time scales Elfar et al. report, so it is usable online, not only as a bound.
- The deadline-aware plan choice costs about 2 x joint planning. Both are pre-planning costs paid once per task (and
  at a re-plan); the long tail (seconds) comes from CBS on crowded chips, the same for both. A C++ CBS would cut it,
  which is engineering, not part of the comparison.

Files: `experiments/exp69_planning_time_new.py`, `results/planning_time_new/`.

## 2026-12-27 (33): spreading actuations on wearing chips (Experiment 67, negative)

`hv-wear-<lambda>` and `hv-wear-rel-<lambda>` (`medabench/routers.py`): our router with step cost
x (1 + lambda x the router's own mean actuation time under the footprint / scale); scale = 50 steps, or the most-used
electrode's usage (relative, penalty at most lambda). The router counts its own actuations per chip.
  | track | router | on time | jobs before the first late job | lead over health-aware A* |
  |---|---|---|---|---|
  | L-simple | ours | 48.7 % | 105 | +9.8 [+8.9, +10.8] |
  | L-simple | spreading, lambda 0.25 / 1 / 4 | 40.0 / 38.4 / 37.7 % | 87 / 60 / 34 | +1.1 / -0.4 / -1.2 |
  | L-simple | relative spreading, lambda 0.25 / 1 | 48.5 / 47.0 % | 92 / 95 | +9.6 / +8.1 |
  | L-elfar | ours | 27.1 % | 100 | +3.7 [+2.8, +4.5] |
  | L-elfar | spreading, lambda 0.25 / 1 / 4 | 26.0 / 25.8 / 25.6 % | 82 / 52 / 20 | +2.5 / +2.3 / +2.1 |
  | L-elfar | relative spreading, lambda 0.25 / 1 | 27.1 / 27.2 % | 104 / 108 | +3.6 / +3.7 |

What this says
- Spreading wear does not help on either wear model. The unbounded penalty grows with the chip's age and sends
  droplets on long detours (up to -11 points on simple wear); bounded, it changes nothing measurable (within
  0.2 points on L-elfar, -0.2 to -1.7 on L-simple).
- Together with Exp 11's wear anticipation (also negative) and Exp 8 (life is lost at the fixed sites, which every
  job must use), the evidence is that on these tracks routing cannot shift wear away from where it matters; the
  health-aware route already avoids the worn electrodes. A lifetime gain would have to come from the sites (where
  droplets wait and which shape they arrive in), not the routes between them.

Files: `medabench/routers.py` (_HVWear), `experiments/exp67_usage_spreading.py`, `results/usage_spreading/`,
`results/benchmark/L-*/hv-wear-*`.

## 2026-12-27 (32): a fair reading of the rebuilt Elfar 2023 policy (eventual delivery and time)

Headline settings, 10 x budget run of the board: share delivered eventually and median time / least time of the
delivered tasks.
  | track | Elfar 2023 (rebuilt) | health-aware A* | Shiro 2022 | ours |
  |---|---|---|---|---|
  | V-soft | 99.7 %, 2.39 | 100.0 %, 1.62 | 99.9 %, 1.69 | 100.0 %, 1.54 |
  | V-hard | 42.3 %, 1.89 | 58.6 %, 1.42 | 69.2 %, 1.40 | 69.2 %, 1.35 |
  | V-soft-elfar | 89.6 %, 2.27 | 100.0 %, 1.65 | 73.0 %, 1.71 | 100.0 %, 1.56 |
  | V-hard-elfar | 49.2 %, 2.20 | 67.5 %, 1.67 | 77.7 %, 1.81 | 78.1 %, 1.59 |

What this says
- On soft chips the DRL policy does what it was trained for: it delivers almost every droplet (99.7 %). It is last
  on time because its median time is 2.4 x the least time against a 1.5 x deadline: it optimises the number of
  moves and success, not time under shape-dependent speed (Exp 38 found that a time-aware reward does not fix it).
- With walls it delivers far fewer (42-49 %): its fixed observation and moves do not plan around walls that a
  search finds. The paper should report both numbers so the DRL result is not read as a broken rebuild.
- Ours is first on delivery and on time on all four tracks (tied with Shiro on V-hard delivery).

## 2026-12-27 (31): the bioassay track as chip life with 20 chips (Experiment 66)

New variants A-pcr-c20 (30 runs), A-invitro-c20 and A-protein-c20 (10 runs): v1.0 assays and deadline on chips 0-19
(chips 0-4 reproduce the v1.0 board exactly). Runs before the first late run, mean over 20 chips:
  | track | ours | health-aware A* | Shiro 2022 | A* | ours minus health-aware A* (95 % CI over chips) | ratio |
  |---|---|---|---|---|---|---|
  | A-pcr | 13.2 | 11.5 | 9.8 | 7.7 | +1.70 [+1.10, +2.30] runs | 1.15 |
  | A-invitro | 3.0 | 3.0 | 2.5 | 1.9 | +0.05 [+0.00, +0.15] | 1.02 |
  | A-protein | 2.0 | 2.0 | 1.0 | 1.0 | +0.00 | 1.00 |
  | A-invitro-3x | 8.0 | 7.0 | 3.8 | 3.0 | +0.95 [+0.85, +1.00] runs | 1.13 |
  | A-protein-3x | 4.0 | 3.7 | 1.9 | 1.7 | +0.25 [+0.05, +0.45] runs | 1.07 |

What this says
- Scored as chip life with 20 chips, PCR separates the routers clearly: ours keeps the chip in service 15 % longer
  than health-aware A* (+1.7 runs), 35 % longer than Shiro 2022 and 71 % longer than A*.
- In-vitro and protein assays at the 1.5 x deadline wear the chip out after 2-3 runs for every health-aware router,
  so they cannot separate them; at 3 x (Exp 47) ours lasts 8.0 against 7.2 runs (in vitro) and 4.0 against 3.4
  (protein). With 20 chips at 3 x (A-*-3x-c20, 20 runs) both separate significantly: in vitro +0.95 runs (13 %),
  protein +0.25 runs (7 %). Proposal for v1.1: score track A as chip life over 20 chips, PCR at 1.5 x, the other
  two at 3 x.

Files: `medabench/tracks.py` (A-*-c20), `medabench/tasks/A-*-c20.json`, `experiments/exp66_assay_life.py`,
`results/assay_life/`, `results/benchmark/A-*-c20/`.

## 2026-12-27 (30): what the bioassay track measures (from the stored A-* runs)

Per chip, every router completes its runs on time until the chip is worn out, then none (the success sequence is
monotone on 8 of the 9 track variants; one late success on A-pcr-3x). So track A measures chip life in runs:
  | track | ours | health-aware A* | Shiro 2022 | ours / health-aware A* |
  |---|---|---|---|---|
  | A-pcr (1.5 x) | 13.8 | 12.2 | 9.2 | 1.13 |
  | A-invitro | 3.0 | 2.8 | 2.6 | 1.07 |
  | A-protein | 2.0 | 2.0 | 1.0 | 1.00 |
  | A-pcr-2x | 20.8 | 18.8 | 13.8 | 1.11 |
  | A-pcr-3x | 27.6 | 25.4 | 15.6 | 1.09 |
  | A-invitro-3x | 8.0 | 7.2 | 3.6 | 1.11 |
  | A-protein-3x | 4.0 | 3.4 | 1.8 | 1.18 |
  (runs completed per chip, mean of 5 chips; ours >= health-aware A* on every chip of every variant)

What this says
- The 60 or 150 scheduled runs are mostly runs on a dead chip, which is why the on-time share is small (2-18 %) and
  the leads look small (+1.5 points at most, Exp 47). In chip life the same results read as 7-18 % more runs for
  our router than for health-aware A*, and 50-120 % more than Shiro 2022, which ignores health.
- For v1.1: report track A as runs completed before the first late run (seq_scoring's life metric), use more
  chips than 5 (every variant here has at most 2-3 distinct values across chips), and cap the schedule near the
  longest life seen (about 30 runs for PCR at 3 x).

Files: `results/assay_deadline/runs_per_chip.md`.

## 2026-12-27 (29): how the gap to the optimum is spread over tasks (Exp 56 values)

Per task of the headline settings, optimum minus our router's exact on-time probability:
- V-soft (900 tasks): mean 1.09 points; over 1 point on 36.1 % of tasks, over 5 on 2.2 %, over 10 on 0.2 %
  (largest 12.5). Health-aware A* is more than 5 points below the optimum on 54.4 % of tasks, more than 10 on 34.4 %.
- V-hard (1,800 tasks): mean 0.49; over 1 point on 17.3 %, over 5 on 0.4 %, over 10 on 0.1 % (largest 10.4).
  Health-aware A*: over 5 points on 47.3 %, over 10 on 36.8 %.
- So the near-optimality of our router is task by task, not an average of wins and losses: on 98-99.6 % of tasks
  it is within 5 points of the best possible. Minimising expected time is a close stand-in for maximising the
  on-time chance here, because retry delays are geometric and the deadline is 1.5 x the least time.

Files: `results/deadline_optimum/gap_distribution.md`.

## 2026-12-27 (28): pilot, choosing the joint plan by simulated execution (Experiment 65, negative)

`joint-on-time-rollout` (`medabench/multi.py`): of the three candidate joint plans with the highest exact on-time
value (Exp 61), keep the one that does best in 8 simulated executions on the sensed model (the router's own random
numbers, the benchmark's executor and dependency rules), to also see delays from the planned order between droplets.
Pilot: 40 tasks of M with 3 droplets at 40 % blocked (the setting with the largest execution gap in Exp 60), 5 dice:
joint-on-time 80.5 %, rollout choice 80.0 %; planning time about 10 x. Not pursued: the exact value already picks
plans whose execution loss is similar, and 8 rollouts are too noisy to separate them. The router stays registered
for reproducibility, not as a reference router.

## 2026-12-27 (27): the single-droplet board with 5 dice per task (Experiment 64)

Every router on the headline settings of V-soft and V-hard (frozen Exp 34 tiers) with 5 dice per task; paired
95 % CI against health-aware A* over tasks (per-task mean of the 5 dice); "board" is die 0, the frozen v1.0 run.
  | router | V-soft, 5 dice | vs health-aware A* | board | V-hard, 5 dice | vs health-aware A* | board |
  |---|---|---|---|---|---|---|
  | optimum (deadline-aware DP) | 49.1 % | +9.6 [+8.4, +10.9] | 48.7 % | 52.5 % | +15.1 [+13.8, +16.4] | 52.7 % |
  | ours | 47.8 % | +8.4 [+7.1, +9.6] | 47.1 % | 51.9 % | +14.5 [+13.2, +15.7] | 52.1 % |
  | health-aware A* | 39.4 % | 0 | 37.6 % | 37.4 % | 0 | 38.2 % |
  | Shiro 2022 | 33.8 % | -5.6 [-7.1, -4.2] | 32.9 % | 47.0 % | +9.6 [+8.3, +10.9] | 48.1 % |
  | Keszocze 2017 | 21.4 % | -18.0 | 21.2 % | 36.7 % | -0.6 [-1.9, +0.7] | 37.9 % |
  | A* | 21.4 % | -18.0 | 21.2 % | 29.7 % | -7.7 | 31.1 % |
  | Elfar 2023 (rebuilt) | 5.3 % | -34.2 | 5.6 % | 7.1 % | -30.3 | 7.6 % |

What this says
- The ranking of the frozen one-die board is unchanged with 5 dice; every board value is within 1.8 points of its
  5-dice value. The leads tighten: ours over health-aware A* +8.4 [+7.1, +9.6] (soft) and +14.5 [+13.2, +15.7]
  (walls). These are the numbers to quote in the paper, with the one-die board as the reproducible protocol.
- Only one pair is not separated: Keszocze 2017 against health-aware A* on walls (-0.6 [-1.9, +0.7]).
- Ours is within 1.3 (soft) and 0.6 (walls) points of the optimum with 5 dice, matching the exact values of Exp 56.

Files: `experiments/exp64_five_dice_board.py`, `results/five_dice_board/`.

## 2026-12-27 (26): four droplets at once (Experiment 63)

New track variant M-k4 (4 droplets, 30 / 40 / 50 % blocked, 100 tasks each, deadline 2 x, frozen). For 4 droplets
`joint-on-time` tries 5 droplet orders (longest first, its rotations, shortest first) instead of all 24.
  | setting | sequential health-aware A* | sequential reshaping | joint planning | joint, plan chosen for the deadline |
  |---|---|---|---|---|
  | 30 % | 44.0 % | 49.0 % | 91.0 % | 94.0 % |
  | 40 % | 23.0 % | 36.0 % | 74.0 % | 79.0 % |
  | 50 % | 14.0 % | 17.0 % | 35.0 % | 35.0 % |
  | mean | 27.0 % | 34.0 % | 66.7 % | 69.3 % |
Against joint planning: sequential reshaping -32.7 [-38.7, -26.7], sequential health-aware A* -39.7, deadline-aware
plan choice +2.7 [-0.3, +5.7] (100 tasks per setting, one die, so the interval is wide).

What this says
- With 4 droplets, planning them jointly is worth twice the on-time rate of planning them one after another (66.7 %
  against 34.0 %); the gap grows with the number of droplets (Exp 34 at 2-3 droplets: 11.4 points).
- No collapse at 4 droplets for joint planning (the collapse in the backlog, S4, was in Liang et al.'s simulator
  with a greedy planner).
- The deadline-aware plan choice keeps its sign (+2.7) but is not significant on 300 tasks with one die.
- With 5 dice per task (Experiment 68, `experiments/exp68_four_droplets_dice.py`): joint planning 65.3 %, plan chosen
  for the deadline 67.7 %, +2.4 [+0.6, +4.1] points: significant, and the same size as on M (Exp 61).

Files: `medabench/tracks.py` (M-k4), `medabench/tasks/M-k4.json`, `medabench/multi.py` (order list for k > 3),
`experiments/exp63_four_droplets.py`, `results/four_droplets/`, `results/benchmark/M-k4/`.

## 2026-12-27 (25): what a wrong speed model costs (Experiment 62)

New (not a reference router): `hv-reshaping-shiro-model`, our router always planning with Shiro et al.'s
shape-dependent speed. Headline on time against health-aware A* (paired, 95 % CI):
  | track | true speed | router | on time | vs health-aware A* |
  |---|---|---|---|---|
  | V-soft-unit | unit | ours (knows the speed) | 58.3 % | +0.4 [-0.1, +1.1] |
  | V-soft-unit | unit | ours, assuming shape-dependent speed | 49.7 % | -8.2 [-10.4, -6.1] |
  | V-hard-unit | unit | ours (knows the speed) | 44.6 % | +9.7 [+8.4, +11.1] |
  | V-hard-unit | unit | ours, assuming shape-dependent speed | 41.0 % | +6.1 [+4.6, +7.7] |
  | V-soft | shape-dependent | ours (knows the speed) | 47.1 % | +9.6 [+7.2, +11.9] |
  | V-soft | shape-dependent | ours, assuming unit speed | 37.6 % | -0.0 [-0.6, +0.6] |
  | V-hard | shape-dependent | ours (knows the speed) | 52.1 % | +13.9 [+12.2, +15.7] |
  | V-hard | shape-dependent | ours, assuming unit speed | 46.2 % | +8.1 [+6.7, +9.4] |

What this says
- The speed model has to match the chip. Assuming shape-dependent speed on a unit-speed chip without walls puts our
  router 8.2 points BELOW health-aware A*: it takes reshapes and orientations that only pay under that model.
  Assuming unit speed on a shape-dependent chip throws away the whole soft-chip gain (+9.6 -> 0.0).
- With walls, reshaping helps under either model (+6.1 to +13.9), because it opens routes; the speed model then
  decides how much of the gain is kept.
- For the paper: state this as a limitation and a requirement. A real MEDA controller should measure how long a
  move takes for each droplet shape (a few timed moves at start-up) and plan with those durations; the
  benchmark's ChipView already exposes the speed model, so a router can read it rather than assume it.

Files: `medabench/routers.py` (HVReshapingShiroModel), `experiments/exp62_speed_model_mismatch.py`,
`results/speed_model_mismatch/`, `results/benchmark/V-*-unit/hv-reshaping-shiro-model.*`.

## 2026-12-27 (24): choosing the joint plan for the deadline (Experiment 61)

New router `joint-on-time` (`medabench/multi.py`): candidate joint plans are the CBS plan and prioritised
space-time plans in every droplet order (all with our step cost); it keeps the one with the highest exact
probability that every droplet arrives by the deadline (computed by `_plan_on_time` from the public v1.0 rule,
2 x the least time of the slowest droplet). Execution and re-planning unchanged. Same tasks and dice seeds as the
5-dice joint planning numbers of Exp 60:
  | setting | joint planning | joint-on-time | gain | chosen plan's exact value | CBS plan kept |
  |---|---|---|---|---|---|
  | 2 droplets, 40 % | 84.7 % | 85.9 % | +1.2 | 86.7 % | 82 % |
  | 2 droplets, 50 % | 47.8 % | 48.9 % | +1.1 | 53.3 % | 82 % |
  | 2 droplets, 60 % | 16.2 % | 16.9 % | +0.7 | 17.3 % | 90 % |
  | 3 droplets, 40 % | 77.8 % | 81.7 % | +3.9 | 87.0 % | 62 % |
  | 3 droplets, 50 % | 38.0 % | 41.3 % | +3.3 | 46.0 % | 67 % |
  | 3 droplets, 60 % | 9.6 % | 9.2 % | -0.4 | 10.9 % | 78 % |
  | headline | 45.7 % | 47.3 % | +1.6 [+1.0, +2.2] | | |

What this says
- Picking the plan by its on-time probability rather than its expected time gains +1.6 points on M (significant),
  up to +3.9 with 3 droplets, where the order between droplets matters most. It needs no learning and a few
  extra space-time searches per task.
- It recovers about a third of the detour gap of Exp 60 (5.4 points). The chosen plans' exact values sit 1-5 points
  above what is measured, which is the execution loss (failed moves delaying the droplets planned after them).
- Frozen board (1 die, Exp 34 tiers): 46.7 % against 45.1 % for joint planning, +1.6 [+0.4, +2.7] points, the same
  gain as with 5 dice. It is the new best router on M. Cost: about 4x the scoring time of joint planning (one
  space-time search per droplet order).
- M-2to1 (Elfar's 2:1 shapes, frozen board, 1 die): 50.9 % against 48.9 %, +2.0 [+0.7, +3.3] points. The gain holds
  with either shape library.

Files: `medabench/multi.py` (JointOnTime, _plan_on_time), `experiments/exp61_joint_on_time.py`,
`results/joint_on_time/`, test in `tests/test_benchmark.py`.

## 2026-12-27 (23): where the headroom is on the multi-droplet track (Experiment 60)

Exact bounds per task of the headline settings of M (deadline 2 x, `experiments/exp60_multi_headroom.py`): the
independence bound is the product over droplets of each droplet's deadline-aware optimum alone on the chip (other
droplets only remove options and each droplet has its own dice, so no router can expect more); "ours alone" is
the product of each droplet's own expected-time route as if the others were absent; "joint plan's routes" is the
product of the exact on-time probabilities of the move sequences joint planning (CBS) gives each droplet,
ignoring waiting at run time; joint planning is also measured with 5 dice per task (the frozen board uses one).
  | setting | bound | ours alone | joint plan's routes | joint, 5 dice | joint, board (1 die) | routing | detours | execution |
  |---|---|---|---|---|---|---|---|---|
  | 2 droplets, 40 % | 89.6 % | 88.7 % | 85.9 % | 84.7 % | 81.0 % | 0.8 | 2.9 | 1.2 |
  | 2 droplets, 50 % | 58.2 % | 57.1 % | 51.0 % | 47.8 % | 42.5 % | 1.1 | 6.0 | 3.2 |
  | 2 droplets, 60 % | 20.2 % | 19.3 % | 16.7 % | 16.2 % | 18.5 % | 0.9 | 2.6 | 0.5 |
  | 3 droplets, 40 % | 91.3 % | 90.4 % | 83.9 % | 77.8 % | 75.5 % | 0.9 | 6.5 | 6.1 |
  | 3 droplets, 50 % | 54.9 % | 53.6 % | 42.6 % | 38.0 % | 39.5 % | 1.3 | 11.0 | 4.6 |
  | 3 droplets, 60 % | 14.9 % | 14.1 % | 10.7 % | 9.6 % | 13.5 % | 0.8 | 3.4 | 1.1 |
  | headline | 54.9 % | 53.9 % | 48.5 % | 45.7 % | 45.1 % | 1.0 | 5.4 | 2.8 |

What this says
- Of the 9.2 points between the bound and joint planning (5 dice), 1.0 is each droplet's own route, 5.4 is the
  detours the joint plan takes to keep droplets apart, and 2.8 is lost while running the plan (waiting on the
  planned order after failed moves). Coordination, not routing, is where M has headroom.
- A probe on 2 droplets at 50 % found droplets wait on each other for only about 1 time step per task, so the
  execution loss is mostly the planned order itself (a droplet that fails early delays those planned after it),
  not idle waiting.
- First pass of this entry used the board's single die and put the interaction gap at 8.8 points; with 5 dice
  it is 8.2 (5.4 + 2.8). Single-die noise on M is as large as on V-soft (Exp 50).
- The bound is not reachable in general (droplets that must cross pay something). Exp 42's plan critic recovered
  3.5-3.8 points; the next step is to pick among joint plans by their exact on-time probability (the product of
  the per-droplet values used here, cheap to compute) instead of by expected time.

Files: `experiments/exp60_multi_headroom.py`, `results/multi_headroom/`.

## 2026-12-27 (22): the gap to the optimum at other deadlines (Experiment 59)

Exact values as in Exp 56 at deadlines 1.25, 1.5 and 2 x the least time; headline levels = those whose optimum
lies between 10 % and 85 % at that deadline.
  | track | deadline | optimum | ours | gap | next best (its gap) |
  |---|---|---|---|---|---|
  | V-soft | 1.25 x | 41.2 % | 39.7 % | 1.5 | Shiro 2022 (12.0) |
  | V-soft | 1.5 x | 47.8 % | 46.7 % | 1.1 | health-aware A* (9.4) |
  | V-soft | 2 x | 47.6 % | 46.7 % | 0.9 | health-aware A* (7.1) |
  | V-hard | 1.25 x | 25.4 % | 24.6 % | 0.8 | Shiro 2022 (5.5) |
  | V-hard | 1.5 x | 52.4 % | 51.9 % | 0.5 | Shiro 2022 (5.6) |
  | V-hard | 2 x | 34.6 % | 34.6 % | 0.0 | Shiro 2022 (0.3) |

What this says
- Our router stays within 1.5 points of the optimum at every deadline; a tighter deadline does not open headroom on
  V. The other routers' gaps change a lot with the deadline (Shiro: 12.0 at 1.25 x on soft chips, 0.3 at 2 x on
  walled chips), so 1.5 x remains a good choice: it separates the published routers on both tracks.
- With a generous deadline on walled chips (2 x, 8-15 % walls) health hardly matters: Shiro's time-only router is
  0.3 points from the optimum. The 1.5 x deadline is what makes health count there.

Files: `experiments/exp59_optimum_by_deadline.py`, `experiments/exp56_deadline_optimum.py` (slack argument),
`results/optimum_by_deadline/`.

## 2026-12-27 (21): the deadline-aware optimum on the dice-based board, lifetime included (Experiment 58)

  | track | deadline-aware DP | ours | ours + midpoint | health-aware A* | DP minus ours |
  |---|---|---|---|---|---|
  | V-soft | 48.7 % | 47.1 % | (same as ours) | 37.6 % | +1.6 [+0.2, +2.9] |
  | V-hard | 52.7 % | 52.1 % | (same as ours) | 38.2 % | +0.6 [-0.0, +1.3] |
  | V-soft-elfar | 47.6 % | 46.4 % | 47.1 % | 37.2 % | +1.1 [-0.4, +2.8] |
  | V-hard-elfar | 33.3 % | 30.9 % | 31.2 % | 21.9 % | +2.4 [+1.1, +3.7] |

  | lifetime track | router | on time | jobs before the first late job | lead over health-aware A* |
  |---|---|---|---|---|
  | L-simple | deadline-aware DP | 49.3 % | 81 | +10.4 [+9.6, +11.2] |
  | L-simple | ours | 48.7 % | 105 | +9.8 [+8.9, +10.8] |
  | L-elfar | ours + midpoint | 27.8 % | 103 | +4.3 [+3.4, +5.2] |
  | L-elfar | deadline-aware DP | 27.5 % | 110 | +4.1 [+3.4, +4.6] |
  | L-elfar | ours | 27.1 % | 100 | +3.7 [+2.8, +4.5] |

What this says
- The dice confirm Exp 56 and 57: on single tasks the deadline-aware policy is ahead of ours by 0.6-2.4 points,
  most on the walled Elfar-model chips.
- On a sequence of jobs on a wearing chip, the per-job optimum is no longer optimal: it gains only 0.4-0.6 points
  over ours, our router with the midpoint estimate beats it on L-elfar, and on L-simple it has its first late job
  earlier (job 81 against 105). Each job's best on-time policy ignores what it does to later jobs.
- So the lifetime track has real headroom beyond per-task optimality: a router that plans for the sequence
  (wear-aware, or the RL setting of Elfar 2023 done well) is what it rewards. Worth one sentence in the paper's
  track rationale.

Files: `experiments/exp58_deadline_dp_board.py`, `results/deadline_dp_board/`, `results/benchmark/*/deadline-dp.*`,
`results/benchmark/V-soft-elfar/hv-reshaping-mid.*`.

## 2026-12-27 (20): what the 3-bit sensor costs (Experiment 57)

On Elfar et al.'s frontier-set tracks the router sees health through the 3-bit sensor. Exact values under the
true move probabilities, headline settings of Exp 34 (`experiments/exp57_sensing_gap.py`):
  | router | V-hard-elfar | share of oracle | V-soft-elfar | share of oracle |
  |---|---|---|---|---|
  | oracle optimum (true health + deadline-aware DP) | 32.6 % | 100 % | 48.2 % | 100 % |
  | deadline-aware DP on sensed health | 32.5 % | 100 % | 48.2 % | 100 % |
  | ours + bin-midpoint estimate | 30.9 % | 95 % | 46.2 % | 96 % |
  | ours, planned on true health | 30.9 % | 95 % | 46.0 % | 95 % |
  | ours (v1.0, sensed) | 30.4 % | 93 % | 46.0 % | 95 % |
  | health-aware A* | 21.1 % | 65 % | 37.4 % | 77 % |
  | Shiro 2022 | 19.1 % | 59 % | 25.3 % | 52 % |

What this says
- The 3-bit sensor costs almost nothing once the policy is deadline-aware (32.5 against 32.6 %), and costs our
  expected-time router 0.5 points (walls), which the bin-midpoint estimate recovers.
- The remaining gap to the optimum on these tracks (about 2 points) is deadline-awareness, not sensing: larger
  than on the mean-health tracks (0.5-1.1, Exp 56), because the frontier model gives more varied step
  probabilities, so the time distribution has a longer tail that a deadline-aware policy can trade against.
- The DP policy is cheap (tens of ms per task), so `deadline-dp` is a usable router, not only a bound. Next:
  score it with dice on V-*-elfar and on the lifetime tracks, where maximising each job's on-time chance may
  wear the chip faster.

## 2026-12-27 (19): a noisy health sensor (Experiment 55)

New: `FrontierChip(noise=sigma, noise_seed)`: the sensor reads health plus N(0, sigma) per electrode, fresh at
every reading (each refresh on the lifetime track), clipped to [0, 1], then rounded down to the 3 bits of v1.0.
`Track.noise`; frozen variants V-hard-elfar-n05 / n10 / n20 and L-elfar-n05 / n10 / n20 (sigma 0.05, 0.1, 0.2).
Default noise 0 leaves every existing track and fingerprint unchanged.

  | router | V-hard-elfar: none / 0.05 / 0.1 / 0.2 | L-elfar on time: none / 0.05 / 0.1 / 0.2 |
  |---|---|---|
  | ours + bin-midpoint estimate | 31.2 / 30.9 / 30.7 / 29.2 % | 27.8 / 27.8 / 27.5 / 26.3 % |
  | ours | 30.9 / 30.4 / 30.2 / 27.9 % | 27.1 / 27.1 / 26.6 / 26.0 % |
  | health-aware A* | 21.9 / 22.1 / 21.5 / 20.3 % | 23.4 / 23.8 / 23.4 / 22.4 % |
  | Shiro 2022 (ignores health) | 19.5 % at every sigma | 21.7 % at every sigma |
  | Elfar 2023 (rebuilt) | 4.2 / 3.6 / 3.8 / 4.4 % | 9.0 / 8.9 / 9.1 / 8.8 % |
  | lead of ours over health-aware A* | +8.9 / +8.3 / +8.7 / +7.6 pts | +3.7 / +3.3 / +3.2 / +3.6 pts |
All leads significant (95 % CIs in `results/sensor_noise/SUMMARY.md`).

What this says
- The ranking and the lead survive sensor noise up to sigma 0.2 (a fifth of the health range): ours loses
  3 points on walled chips at sigma 0.2 and 1 point on wearing chips; health-aware A* loses about as much, so
  the lead stays at 7.6-8.9 (walls) and 3.2-3.7 (wear).
- The bin-midpoint estimate (Exp 49) keeps helping under noise (+1.3 pts at sigma 0.2 on walled chips).
- Routers that ignore health (A*, Shiro) are unaffected by construction, and still trail.

Files: `medaroute/shapes.py` (FrontierChip noise), `medabench/tracks.py`, `medabench/tasks/*-n*.json`,
`experiments/exp55_sensor_noise.py`, `results/sensor_noise/`, `results/benchmark/*-n*/`.

## 2026-12-27 (18): how far from the best possible on-time rate? (Experiment 56)

New router `deadline-dp` (`medabench/routers.py`): it computes the v1.0 deadline itself (ceil(1.5 x least time,
health ignored), a public rule) and follows the policy that maximises the probability of arriving by it, by
dynamic programming over (state, time left) on the sensed move model; after the deadline, or once no on-time
route is left, it follows our expected-time route to deliver eventually. On the mean-health tracks the sensor is
exact, so its value at the start is the highest on-time probability any router can reach on that task.

Exact values, no dice (for each task: the DP value, and each planner's fixed route evaluated by convolving
duration x geometric tries per step up to the deadline); expected headline = mean over the Exp 34 headline settings:
  | router | V-soft | share of the optimum | V-hard | share of the optimum |
  |---|---|---|---|---|
  | optimum (deadline-aware DP) | 47.8 % | 100 % | 52.4 % | 100 % |
  | ours (hv-reshaping) | 46.7 % | 98 % | 51.9 % | 99 % |
  | health-aware A* | 38.4 % | 80 % | 37.1 % | 71 % |
  | Shiro 2022 | 33.9 % | 71 % | 46.7 % | 89 % |
  | Keszocze 2017 | 21.0 % | 44 % | 36.7 % | 70 % |
  | A* | 21.0 % | 44 % | 29.7 % | 57 % |
- With the benchmark's dice (v1.0 scoring, frozen tiers): optimum 48.7 % against ours 47.1 % on V-soft
  (+1.6 [+0.2, +2.9]), 52.7 % against 52.1 % on V-hard (+0.6 [-0.0, +1.3]).
- Check: on every task tested no planner's exact value exceeds the DP value (new test).

What this says
- Our router, which minimises expected time and ignores the deadline, is within 1.1 points (soft) and 0.5 points
  (walls) of the best any router can do on time. Knowing the deadline adds almost nothing on these tracks.
- For the paper: the strongest single statement about the method ("98-99 % of the provable optimum"), and an
  upper bound row for the leaderboard on every track with an exact sensor.
- For the benchmark: V-soft and V-hard are close to saturated by a planner; the open headroom is where the
  optimum is not computable or not reached: several droplets (M), wear over a sequence (L), imperfect sensing
  (Elfar model, Exps 37, 49, 55) and learned policies. The paper should say this plainly.

Files: `medabench/routers.py` (DeadlineDP), `experiments/exp56_deadline_optimum.py` (exact; `--dice` for the
board), `results/deadline_optimum/`, `results/benchmark/V-soft|V-hard/deadline-dp.*`, test in `tests/test_benchmark.py`.

## 2026-12-27 (17): droplet volume (Experiment 54)

New: `Track.volume` and `shapes_and_base(aspect, volume)` (start shape = the squarest h <= w shape, 3x4 for 12, so
every existing track is unchanged); frozen variants V-soft/V-hard-v6, -v20, -v24 with Elfar's 2:1 limit as in v1.0:
6 electrodes = 2x3 / 3x2, 20 = 4x5 / 5x4, 24 = 4x6 / 6x4. The four planners (the learned routers take only the
12-electrode droplet). Headline on time (medium + hard settings), tiers from each set's own results:

  | track | volume | ours | health-aware A* | Shiro 2022 | A* | lead over next best |
  |---|---|---|---|---|---|---|
  | V-soft | 6 | 50.7 % | 36.6 % | 28.6 % | 15.1 % | +14.1 [+11.4, +17.0] |
  | V-soft | 12 (frozen) | 47.1 % | 37.6 % | 32.9 % | 21.2 % | +9.6 [+7.2, +11.9] |
  | V-soft | 20 | 44.4 % | 39.7 % | 35.8 % | 24.0 % | +4.8 [+3.0, +6.7] |
  | V-soft | 24 | 43.0 % | 32.3 % | 34.6 % | 21.6 % | +8.4 [+6.4, +10.6] (vs Shiro) |
  | V-hard | 6 | 61.0 % | 40.9 % | 50.2 % | 27.1 % | +10.8 [+9.3, +12.2] (vs Shiro) |
  | V-hard | 12 (frozen) | 52.1 % | 38.2 % | 48.1 % | 31.1 % | +4.0 [+2.8, +5.2] (vs Shiro) |
  | V-hard | 20 | 43.3 % | 33.8 % | 40.3 % | 29.5 % | +3.0 [+2.1, +4.0] (vs Shiro) |
  | V-hard | 24 | 41.8 % | 28.2 % | 39.1 % | 24.3 % | +2.7 [+1.9, +3.7] (vs Shiro) |

What this says
- Our router is first at every volume, and the lead is significant everywhere. The ranking is unchanged
  (Kendall tau 1.00) except V-soft-v24, where Shiro passes health-aware A* (tau 0.67).
- On soft chips the lead follows how much the two shapes differ in speed: the long side over the short side is
  1.5 for 2x3 and 4x6 (leads +14.1 and +8.4), 1.33 for 3x4 (+9.6) and 1.25 for 4x5 (+4.8). Another sign that the
  gain comes from shape-dependent speed (Exp 35 and 46).
- On walled chips the lead shrinks as the droplet grows (+10.8, +4.0, +3.0, +2.7): a large droplet fits through
  fewer gaps in either orientation, so reshaping opens fewer routes that Shiro's reshaping router misses.

Files: `medabench/tracks.py` (volume), `medabench/tasks/V-*-v*.json`, `experiments/exp54_droplet_volume.py`,
`results/droplet_volume/`, `results/benchmark/V-*-v*/`.

## 2026-12-27 (16): a reshaping planner in Liang et al.'s simulator (Experiments 52 and 53, backlog S2)

What was built
- `liang_env.ShapedCostToGo`: expected steps to the goal over (shape, centre) for the five equal-area shapes
  (7x7, 6x8, 8x6, 5x10, 10x5); a move keeps the shape and succeeds with the mean health of the current
  footprint (their rule), a reshape succeeds with the mean health of the new one. With the 7x7 shape alone it
  equals the Experiment 21 cost-to-go exactly (new test).
- `liang_env.ShapedPlannerAgent`: the Experiment 21 planner (urgency order, spacing penalty) with the reshapes as
  extra actions. Pilot bug found and fixed: two droplets meeting head-on used reshapes (which keep the centre) as a
  cheap way to wait and swapped shapes until the step limit; a reshape is now taken only when it lies on a best
  path from the current state (new test).

Experiment 52 (Liang's own wear model, 2 droplets, 5 chips x 2,000 games in a row, each method wears its own chip)
  | degrade | games | planner | reshaping planner | gain (95 % CI over chips) |
  |---|---|---|---|---|
  | 0.5 | 1-500 | 96.5 % | 96.1 % | -0.4 +- 0.5 |
  | 0.5 | 1501-2000 | 95.7 % | 96.3 % | +0.6 +- 0.6 |
  | 1.0 | 501-1000 | 57.5 % | 60.1 % | +2.6 +- 2.5 |
  | 1.0 | 1501-2000 | 5.8 % | 6.4 % | +0.5 +- 1.3 |
- The planner reshapes on about 0.2 % of droplet steps (first 600 games, degrade 0.5).

Experiment 53 (no wear; patches of nearly dead electrodes, health 0.05, covering a fraction b; 5 chips x 500 tasks)
  | blocked | planner | reshaping planner | gain |
  |---|---|---|---|
  | 0.05 | 95.5 % | 95.4 % | -0.1 +- 0.3 |
  | 0.10 | 95.2 % | 95.0 % | -0.2 +- 0.4 |
  | 0.20 | 90.8 % | 91.2 % | +0.4 +- 1.4 |
  | 0.30 | 87.1 % | 88.2 % | +1.1 +- 2.2 |

What this says
- A negative result, as the backlog predicted for gains under about 1 point: in Liang et al.'s simulator
  reshaping alone gains at most about 1 point, none significant.
- It agrees with the ablation on our benchmark (Exp 35): under the mean-health move model, shape without
  shape-dependent speed adds nothing; our router's gain there comes from health and speed, and from shape only
  with walls (V-hard). Liang's simulator has neither speed that depends on the shape nor walls a 7x7 droplet
  must squeeze past (its move probability averages 49 electrodes, so a patch only slows the droplet).
- For the paper: a sentence in the discussion, "the shape gain needs either hard obstacles or shape-dependent
  speed; on a mean-health chip without them (Liang 2021) it is within 1 point".

Files: `medaroute/liang_env.py` (ShapedCostToGo, ShapedPlannerAgent), `tests/test_liang_reshape.py` (2 tests),
`experiments/exp52_liang_reshape_planner.py`, `experiments/exp53_liang_blocked_reshape.py`,
`results/liang_reshape_planner/`.

## 2026-12-27 (15): portable chip fingerprints (Experiment 51), fixing the six failing task-set tests

Cause found
- 28 of the 90 frozen task sets fail their exact chip-fingerprint check on this machine (Linux, numpy 2.5.3,
  AVX-512): every B hard_worn and soft_worn level, every R hard level, S pcb and S sim. All of them, and only they,
  have health computed as a float power (decay ** k, tau ** (n / c)); every start, goal and least time matches.
- numpy's vectorised float power (SIMD code chosen at run time by CPU features) differs from the C library's pow in
  the last bit on 4,714 of 100,000 test values here (largest difference 1.1e-16); rounded to 9 decimals, none
  differ. The fingerprint hashes raw float bytes, so it depends on the CPU and numpy build.

Fix
- `tasksets._sha_rounded` (floats rounded to 9 decimals) and a second fingerprint `chip_sha256_r9` for every task
  set in the manifest, written by `experiments/exp51_portable_fingerprints.py --write`; `tasksets.load` accepts a
  set when either fingerprint matches. The task files and the exact fingerprints are unchanged.
- The whole test suite now passes here: 139 passed, 4 skipped (before: 6 failed).
- To confirm on the laptop: `python -m pytest tests/test_tasksets.py` should still pass there (the exact
  fingerprints match on the machine that froze them; the rounded ones should match everywhere).

Files: `medaroute/tasksets.py` (regenerate_chips, _sha_rounded), `benchmark/tasks/v1.0/manifest.json`,
`experiments/exp51_portable_fingerprints.py`, `results/portable_fingerprints/SUMMARY.md`.

## 2026-12-27 (14): dice against tasks (Experiment 50); the bin-midpoint router on the bioassays

Experiment 50 (our router and health-aware A*, 5 dice seeds per task, medium + hard settings of V-soft and V-hard)
  | track | lead, 1 die | lead, mean of 5 dice | CI width 1 / 5 dice | per-task variance from dice |
  |---|---|---|---|---|
  | V-soft | +9.6 [+7.2, +11.9] | +8.4 [+7.1, +9.6] | 4.7 / 2.5 pts | 90 % |
  | V-hard | +13.9 [+12.2, +15.7] | +14.5 [+13.2, +15.7] | 3.5 / 2.5 pts | 58 % |
- On soft chips almost all of the per-task variance of the lead comes from the move-outcome dice, not from the
  chips: 5 dice per task halve the CI width, which 300 more tasks would not do as cheaply (Exp 40). The lead with 5
  dice (+8.4) lies inside the 1-die interval.
- Benchmark recommendation for v1.1: score each task with several dice seeds (frozen per task, as now), at least on
  the soft tracks; the scorer already pairs per task, so this only changes the runner.

Bioassays with the bin-midpoint router (3-bit sensor, Elfar model): within 0.4 pts of the plain router at every
deadline (PCR 8.8 / 13.7 / 18.7 % against 9.2 / 13.9 / 18.4 %), as expected at 3 bits (Exp 49).

Files: `experiments/exp50_dice.py`, `results/dice/`, `results/assay_deadline/` (updated), `results/benchmark/A-*/hv-reshaping-mid.*`.

## 2026-12-27 (13): a health map for the Liang 2021 policy (Experiment 39), a negative result

What was done
- `LiangHealthEnv` / `liang2021-health`: Liang's shared policy with a fourth input channel holding the electrode
  health, trained on Liang's chips where half the chips also have 10-50 % blocked electrodes (health 0), so that the
  map is worth reading. Two stages of 3 million steps each (the second continues from the first); held-out success on
  its own chip distribution 0.465 after stage 1 and 0.830 after stage 2 (logs `results/benchmark/training/
  liang2021-health*.csv`; model `medabench/models/liang2021-health.pt`).
- Scored on track M (3:1) and M-2to1 with the medabench executor.

Results (headline at 2 T, difference to joint planning; eventual success in the stress tier; time relative to joint)
  | router | M | M-2to1 | stress eventual (M) | time / joint (M) |
  |---|---|---|---|---|
  | Liang 2021 (rebuilt) | 4.0 % | 4.9 % | 31.1 % | 1.77 |
  | Liang 2021 + health map | 0.2 % | 0.5 % | 2.8 % | 2.57 |
- Delivered at 2 droplets, 40 % blocked: 151 of 200 with the health map against 195 without; no merges in either.

Reading
- Giving the multi-agent policy the health map does not close the gap; it does worse. On its own chips it succeeds in
  83 % of episodes within Liang's step limit (2 (W + H) moves per droplet), but it takes about 140 moves per episode,
  so with shape-dependent move durations it runs out of the benchmark's 10 T budget. This is the same pattern as
  the DRL router of Exp 38: the learned policies reach the goal under a generous step limit and are slow in time.
- Together with Exps 38 and 42: learned step-level control loses to planning on every track we tried, with or
  without health input and with or without a time reward, while learned plan selection (the critic) wins.

Files: `medabench/learned.py` (LiangHealthEnv, liang2021-health), `results/benchmark/{multi-droplet,M-2to1}/liang2021-health.*`.

## 2026-12-27 (12): the bin-midpoint estimate for health-aware A* too (Experiment 49, part 2)

`health-astar-mid`: health-aware A* (fixed shape, cost 1 / p) planning on the bin midpoint.
- L-elfar: +1.8 [+1.4, +2.3] pts over plain health-aware A* with 1 bit (74 jobs before the first late one, against
  14), +0.7 with 2 bits, +0.3 with 3 bits. V-hard-elfar: +0.9 [-0.2, +2.1] with 1 bit, not significant.
- Ours gains far more from the same estimate (+7.5 pts of on-time jobs at 1 bit on L), so the estimate matters most
  for a cost that multiplies durations by 1 / p and for a router that can steer the droplet's footprint.
- Compared fairly, both with the midpoint estimate, ours still leads with every sensor: L-elfar 25.3 % against
  21.4 % (1 bit), 27.4 % against 23.4 % (2 bits), 27.8 % against 23.8 % (3 bits); V-hard-elfar 31.1 against 21.7,
  30.8 against 21.8, 31.2 against 22.3.
- Benchmark consequence: every health-aware router submitted to a sensed-health track should state how it reads
  the sensor (lower edge or bin estimate), since that alone moves results by up to 7 points on coarse sensors.

## 2026-12-27 (11): planning on the middle of the sensor bin (Experiment 49), a fix for coarse sensors

New router `hv-reshaping-mid` (medabench/routers.py): our router, but it plans on reading + 1 / 2^(b+1) for every
b-bit reading below 1 (the mean of the bin under a uniform prior) instead of the reading itself, which a sensor
rounds down. `ChipView.sensor_bits` tells a router the sensor's bits. Not a published router.

  | track, sensor | ours | ours + bin midpoint | lead of the midpoint version over health-aware A* |
  |---|---|---|---|
  | V-hard-elfar, 1 bit | 28.0 % | 31.1 % | +10.4 [+8.6, +12.3] (ours +7.3) |
  | V-hard-elfar, 2 bits | 29.6 % | 30.8 % | +9.5 (ours +8.3) |
  | V-hard-elfar, 3 bits | 30.9 % | 31.2 % | +9.3 (ours +8.9) |
  | L-elfar, 1 bit | 17.8 %, 20 jobs | 25.3 %, 98 jobs | +5.7 [+4.7, +6.5] (ours -1.8) |
  | L-elfar, 2 bits | 26.4 %, 103 | 27.4 %, 97 | +4.8 (ours +3.8) |
  | L-elfar, 3 bits | 27.1 %, 100 | 27.8 %, 103 | +4.3 (ours +3.7) |

  (on-time share; for L, jobs before the first late job; lead in pts with 95 % paired bootstrap CIs)

- The 1-bit reversal of Exp 37 came from planning on the lower edge of each reading: with one bit, every worn but
  usable electrode reads 0.5 and the expected-time cost doubles its price, so the router avoids most of the chip.
  Planning on the bin's middle removes the reversal (-1.8 -> +5.7 points; 20 -> 98 jobs before the first late one)
  and makes a 1-bit sensor almost as good as a 3-bit one (25.3 % against 27.1 % on-time jobs).
- The gain shrinks as the sensor gets finer (+0.7 pts at 3 bits on L, +0.3 on V), as it should.
- For hardware this matters: a 1-bit (good / worn) sensor is cheaper and faster to read than a 3-bit one.

Files: `medabench/api.py` (sensor_bits), `medabench/routers.py` (hv-reshaping-mid), `experiments/exp49_sensor_aware.py`,
`results/sensor_aware/`, `results/benchmark/{V-hard-elfar*,L-elfar*}/hv-reshaping-mid.*`.

## 2026-12-27 (10): where the lead comes from, level by level (Experiment 48)

Per blockage level, on-time difference with 95 % paired bootstrap over 300 tasks (stored Exp 34 results).
- V-soft: the on-time lead over health-aware A* is largest at 20-40 % blocked (+12 to +14 pts) and not significant
  from 50 % on, where no router meets the deadline; there the lead moves to delivery (eventual +4.0 at 80 %, +17.0
  at 90 %).
- V-hard (walls): over health-aware A* the lead peaks at 4-8 % walls (+17.7 to +19.7), matching the reachability
  gap of Exp 44; over Shiro 2022 it is significant only at 2-6 % walls (+3.7 to +9.0) and vanishes from 8 % on.
  Where walls are dense, reachability decides and both shape-changing routers reach the same goals; health matters
  where most of the chip is usable but worn.
- V-soft-elfar and V-hard-elfar show the same pattern under Elfar's move model.

Files: `experiments/exp48_gain_by_level.py`, `results/gain_by_level/SUMMARY.md`.

## 2026-12-27 (9): bioassay run deadline (Experiment 47)

The three assays again with 2x and 3x run deadlines (tracks A-*-2x, A-*-3x; `Track.slack`), 5 routers, 5 chips.
- PCR: on-time runs rise with the deadline for every router (ours 9.2 / 13.9 / 18.4 %; health-aware A* 8.1 / 12.5 /
  16.9 %), and our lead stays small but significant at every deadline (+1.1, +1.3, +1.5 pts; runs before the first
  late run 13.8 / 20.8 / 27.2 against 11.8 / 18.6 / 25.2).
- In-vitro and protein: few runs succeed even at 3x (ours 13.3 % and 6.7 %); our lead is significant only at 3x
  (+1.3, +1.0). Shiro 2022 and A* fall further behind as the deadline grows (-6.0 to -7.3 at 3x), since a longer
  deadline lets health-aware routers save worn chips that shape-only routing cannot.
- Reading: track A is limited by chip wear, not by the deadline. With Elfar et al.'s degradation parameters
  (tau 0.5-0.7, c 500-800) a 24 x 24 chip carries only about 3 to 27 runs before the first late one for any router.
  For the benchmark, track A should be scored on runs before the first failure (a lifetime measure), with the 1.5x
  on-time share reported alongside; the deadline itself barely changes the order.

Files: `medabench/tracks.py` (Track.slack), `experiments/exp47_assay_deadline.py`, `results/assay_deadline/`.

## 2026-12-27 (8): unit speed (Experiment 46): how much of the gain rests on the speed model

Same tasks with every move and reshape taking one time step (tracks V-soft-unit, V-hard-unit, V-hard-elfar-unit;
`ShapeChip.unit_speed`, the A* heuristic uses a step of 1 then). Lead over health-aware A*, headline pts:

  | track | shape-dependent speed | unit speed |
  |---|---|---|
  | V-soft | +9.6 [+7.2, +11.9] | +0.4 [-0.1, +1.1] |
  | V-hard (walls) | +13.9 [+12.2, +15.7] | +9.7 [+8.4, +11.1] |
  | V-hard-elfar | +8.9 [+7.1, +10.7] | +7.4 [+6.0, +8.9] |

- On soft chips (blocked electrodes can be crossed) the whole reshaping gain comes from the speed model: with unit
  speed, health + reshaping is level with health-aware A*. This matches Exp 35 (no gain from health + shape without
  the speed term).
- Where blocked electrodes are walls the gain stays (+9.7, +7.4) with unit speed: there it is reachability
  (Exp 44), which does not depend on how fast a shape moves.
- What a paper can claim: reshaping helps through two separate mechanisms, passing walls (robust to the speed model)
  and choosing a faster orientation (only if speed depends on shape, as Shiro et al. model it). Measuring droplet
  speed per shape on a real chip would settle the second.

Files: `medaroute/shapes.py`, `medabench/api.py`, `medabench/multi.py`, `medabench/tracks.py` (unit_speed),
`experiments/exp46_unit_speed.py`, `results/unit_speed/`.

## 2026-12-27 (7): chip size (Experiment 45)

The V generator on 20 x 20 and 45 x 45 chips (new tracks V-soft-s20/-s45, V-hard-s20/-s45, not scored tracks),
the five planners, v1.0 protocol with each set's own tiers.
- Our router is first at every size. Its lead over the next router grows with the chip: V-soft +4.5 [+2.9, +6.1]
  (20 x 20), +9.6 (30 x 30), +10.7 [+8.3, +13.1] (45 x 45) over health-aware A*; V-hard +3.0, +4.0, +8.7 over
  Shiro 2022. Longer routes leave more moves where shape and timing can be chosen well.
- Rank order: Kendall tau 1.00 against 30 x 30 in three of four cases; on 20 x 20 walls Keszocze 2017 and
  health-aware A* swap (39.3 % against 38.0 %).
- The rebuilt Elfar 2023 policy takes chips up to 30 x 30 only (its fixed 30 x 30 observation), so it is left out;
  a benchmark track on larger chips would exclude fixed-canvas learned routers, which is worth stating in the rules.

Files: `medabench/tracks.py` (Track.size), `experiments/exp45_chip_size.py`, `results/chip_size/`.

## 2026-12-27 (6): decision time (Experiment 43); how many wall tasks can be routed at all (Experiment 44)

Experiment 43 (median ms per task over 50 tasks of V-soft at 20 / 50 / 80 % blocked, one core, other jobs running)
- A* 0.5 / 0.6 / 0.8; health-aware A* 0.6 / 1.6 / 2.8; Keszocze 2017 1.1 / 1.2 / 1.4; Shiro 2022 1.7 / 2.0 / 2.6;
  ours 2.6 / 5.4 / 8.9; Elfar 2023 (rebuilt, inference at every step) 12.6 / 25.5 / 86.9.
- Our router costs about 3-5x health-aware A* and stays under 10 ms per task; the planners are not slower than the
  learned router, so speed is no argument for DRL here.

Experiment 44 (chips with walls, 300 tasks per level; a path exists with A* over position and shape, health ignored)

  | blocked | fixed 3x4 | 2:1 shapes | 3:1 shapes |
  |---|---|---|---|
  | 6 % | 74.3 % | 89.3 % | 99.7 % |
  | 8 % | 44.0 % | 63.7 % | 90.7 % |
  | 10 % | 26.3 % | 39.7 % | 78.0 % |
  | 12 % | 14.3 % | 25.0 % | 50.7 % |
  | 15 % | 8.7 % | 13.0 % | 28.7 % |

- At 10 % walls the long 2x6 / 6x2 shapes make twice as many tasks routable as the 2:1 library (78.0 % against
  39.7 %). Most of the legacy reshaping gain on wall chips (+26.2 pts) was this reachability, which Elfar's limit
  against splitting removes; under 2:1 the gain (+13.9) is still real and comes from reachability (39.7 % against
  26.3 % for a fixed shape) plus better timing.
- Benchmark consequence: on wall tracks the eventual-success ceiling is set by reachability, not by the router;
  the per-level reachable share should be reported next to the scores (the excluded tier does this only roughly).

Files: `experiments/exp43_decision_time.py`, `experiments/exp44_reachable.py`, `results/decision_time/`,
`results/reachable/`.

## 2026-12-27 (5): the learned plan critic on track ML with paired CIs (Experiment 42); what the published claims look like on the benchmark

Experiment 42 (stored Exp 20 test results, 600 ML tasks x 8 dice, 1.5 T, Exp 20 executor; paired bootstrap over
tasks, stratified by setting)
- Learned plan critic vs the joint plan of Exp 13: +3.8 [+2.5, +5.1] (seed 0), +3.5 [+2.2, +4.9] (seed 1),
  +3.8 [+2.4, +5.2] (seed 2) points of tasks with every droplet on time; simulation pick with 40 runs per plan +4.2
  [+3.1, +5.6]; best plan for the dice (an upper bound) +7.1. Decision time 0.1 ms for the critic against 1.4 s for
  40 simulations per plan.
- With Exp 38 this gives a consistent picture: learning does not pay for step-level control of one droplet (the
  rebuilt DRL policy, with or without a time reward, and the PPO agents of Exp 7 stay below the planners), and it
  does pay for choosing among joint plans of several droplets, where it matches 40 simulations per plan at a
  10,000th of the cost.

Published claims on the benchmark (from Exps 34 and 38, no new runs)
- Elfar et al. report that their DRL router delivers more droplets than a shortest-path baseline: reproduced on their
  own chips (96.7 % against 85.7 % for A*), but at the 1.5 T deadline it meets 13.3 % against 18.0 % for A* and
  37.0 % for health-aware A*.
- Shiro et al. report faster routes than shape-agnostic routing: reproduced (time relative to health-aware A* 1.11
  against 1.22 for A* = Keszocze on V-soft), and Shiro 2022 is second on chips with walls.
- Each paper's claim holds on its own metric; the benchmark's fixed deadline, health model and 2:1 shapes change the
  ranking. This is the case for a shared benchmark in one paragraph.

Files: `experiments/exp42_critic_ml.py`, `results/critic_ml/SUMMARY.md`.

## 2026-12-27 (4): time-aware reward for the Elfar 2023 policy (Experiment 38), a negative result

What was done
- `ElfarTimeEnv`: Elfar's training environment with one change, a reward of -0.01 per time step of electrode moves
  (shape-dependent durations, failed attempts included). Same chips, observation, actions, network and PPO settings;
  2 million steps; model selection on held-out chips by success, then mean routing time (held-out success 0.975,
  about 30 actions per episode). Model `medabench/models/elfar2023-time.pt`, log `results/benchmark/training/`.
- Part 1, benchmark (V tracks, 2:1): the time-aware policy is not better. Headline 3.9 % (V-soft), 5.3 % (V-hard),
  4.7 % (V-soft-elfar), 3.5 % (V-hard-elfar) against 5.8, 6.7, 6.7, 4.2 % for the original rebuild; its routes are
  slower relative to health-aware A* (1.66 against 1.50 on V-soft).
- Part 2, on Elfar et al.'s own chip distribution (300 held-out chips never used in training or selection), same
  executor and dice:

  | router | on time (1.5 T) | delivered (10 T) | median time / T |
  |---|---|---|---|
  | elfar2023 (rebuilt) | 13.3 % | 96.7 % | 2.14 |
  | elfar2023-time | 12.3 % | 96.0 % | 2.33 |
  | health-aware A* | 37.0 % | 100.0 % | 1.72 |
  | health + time, fixed shape | 36.0 % | 100.0 % | 1.73 |
  | ours (health- and velocity-aware reshaping) | 42.0 % | 100.0 % | 1.63 |
  | A* | 18.0 % | 85.7 % | 2.27 |

Reading
- The gap is not a distribution shift: on its own training chips the rebuilt policy delivers 96.7 % of droplets,
  in line with the success the paper reports, but meets the 1.5 T deadline on only 13.3 %, a third of health-aware
  A*. A success-only metric (delivered within the step limit) hides this; the benchmark's deadline shows it.
- Rewarding time does not help with this action design (multi-step moves along one direction, the action ends at
  the first failed electrode move). A stronger policy would need another action space or planning inside the
  policy; we report the time-aware variant as a negative result and keep the paper-faithful rebuild on the board.

Files: `medabench/learned.py` (ElfarTimeEnv, elfar2023-time), `experiments/exp38_time_reward.py`,
`results/time_reward/SUMMARY.md`, `results/benchmark/V-*/elfar2023-time.*`.

## 2026-12-27 (3): multi-droplet under 2:1 (Exp 34 M-2to1), sensor precision (Exp 37), tasks per setting (Exp 40), fresh task sets (Exp 41)

Track M with the 2:1 library (M-2to1, same tasks, deadline recomputed with 2:1; 2x slack)
- Joint planning 48.9 % headline; sequential reshaping -10.5 [-12.6, -8.4]; sequential health-aware A* -16.1;
  sequential Shiro 2022 -24.4; Liang 2021 (rebuilt) -44.0. The joint-planning lead is the same as with 3:1
  (-11.4 for sequential reshaping), so the multi-droplet result does not depend on the long shapes.

Experiment 37: health-sensor bits (frontier model; b = 1, 2, 3, exact)
- V-hard-elfar: our lead over health-aware A* +7.3 [+5.5, +8.9] (1 bit), +8.3 (2), +8.9 (3), +8.7 (exact).
- L-elfar (1,000 jobs per chip): +3.8 [+2.8, +4.6] with 2 bits, +3.7 with 3, +3.9 exact, but -1.8 [-3.0, -0.8]
  with a 1-bit sensor. The expected-time cost with a fixed shape collapses more (10.3 % on-time jobs at 1 bit against
  22.0 % at 2 bits). Health-aware routing that weighs move durations needs at least a 2-bit sensor on a wearing chip.
- The rebuilt Elfar 2023 policy does not change with the sensor (4.1-4.4 %, 8.0-9.0 %).

Experiment 40: tasks per setting
- With 100 tasks per setting the 95 % CI of the headline difference between the two best routers is 4.0-8.3 pts
  wide and excludes zero in every one of 200 subsamples on all four tracks tested; with 25 tasks it does so in 54-96 %.
  A quick check with 100 tasks per setting is enough to see a gap of 4 points or more.

Experiment 41: fresh task sets (seed offsets of 1 and 2 million, V-soft and V-hard)
- Kendall tau between the frozen and each fresh ranking: 1.00 on both tracks.
- Our router's lead over the next best: V-soft +9.6, +7.8, +7.4 (all CIs above +5); V-hard +4.0, +4.9, +5.4.
  The leaderboard order is a property of the routers, not of the frozen tasks.

Files: `experiments/exp37_sensor_bits.py`, `exp40_task_budget.py`, `exp41_fresh_task_sets.py`; `results/sensor_bits/`,
`results/task_budget/`, `results/fresh_task_sets/`, `results/published_v1/M-2to1_long.csv`.

Next step: time-aware reward for the Elfar 2023 policy (Exp 38), health-map input for the Liang 2021 policy (Exp 39).

## 2026-12-27 (2): ablation health x speed x shape (Experiment 35); deadline sensitivity (Experiment 36)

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

## 2026-12-27: R1 / R2 (part), the published routers on the v1.0 rules (Experiment 34); benchmark paper draft (T4)

Backlog items: R1 (Keszocze 2017, Shiro 2022 on single-droplet tracks, Elfar 2023 DRL and Liang 2021 MARL wrapped),
R2 (part), Q1c (track A frozen), S1b (rescored on the realistic droplet), T4 (first draft).

What was done
- Merged the `benchmark-suite` branch (the `medabench` package: Experiment 10-14 tracks, the published routers, the
  rebuilt Elfar 2023 and Liang 2021 policies with their training logs and weights). It only imports
  `medaroute.shapes` and `medaroute.multi`, which are the same on both branches.
- New tracks with Elfar's 2:1 shape limit (3x4, 4x3), same chips and tasks as the legacy 3:1 ones, deadline recomputed
  with the 2:1 library: V-soft, V-hard, V-soft-elfar, V-hard-elfar (Exp 10 tasks), A-pcr, A-invitro, A-protein
  (Exp 14 assays; the UCR graphs are downloaded on first use, not shipped) and L-simple, L-elfar (Exp 11 chips).
  `Track.aspect` holds the ratio; fingerprints frozen in `medabench/tasks/`. The learned routers now read droplet
  shapes from the chip, so they run with either library.
- Ran all six single-droplet routers on the nine 2:1 tracks; `experiments/exp34_published_routers.py` converts the
  per-task files to the long format and scores them with `medaroute.scoring` (tiers, paired bootstrap) and
  `medaroute.seq_scoring` (chips). Summary: `results/published_v1/SUMMARY.md`.

Numbers (headline = medium + hard on-time, difference to health-aware A*, 95 % CI)
- V-soft: HV reshaping +9.6 [+7.2, +12.0]; Shiro 2022 -4.7; A* = Keszocze 2017 -16.3; Elfar 2023 (rebuilt) -31.8.
- V-hard: HV reshaping +13.9; Shiro 2022 +9.9 (walls: thin shapes are the only way through); Keszocze -0.3; A* -7.1.
- 2:1 against 3:1 on the same tasks: the reshaping lead falls from +13.6 to +9.6 (soft) and +26.2 to +13.9 (walls),
  in line with Exp 26.
- Track M through the medabench executor: joint planning 45.1 % headline at 2x, the same as the runner's Exp 24
  number; Liang 2021 (rebuilt) 4.0 % headline, 31.1 % eventual in the stress tier, never merges.
- L-simple: HV reshaping +9.8 pts of on-time jobs, +31.9 jobs before the first late job; L-elfar +3.7, +17.9.
- A: the single-droplet ranking holds (PCR +1.1 pts, +2.0 runs before the first failure for HV reshaping).
- Tier rule: ranking unchanged with tiers from the median router on all four V tracks.

What did not work / open
- Six tests of the frozen task sets fail on this machine and also on the unchanged research-daily branch
  (B hard_worn chips, R hard_b0.15, S pcb/sim): regenerated chips differ from the stored fingerprints, while starts
  and goals match. Most likely last-bit float differences between numpy builds; a fingerprint of rounded values would
  make the check portable.
- The Kundu et al. 2025 paper (S0) could not be fetched (the repository host turned the request away), so the
  paper cites it as related work without a claim about its use of morphing.
- M stays on the 3:1 library in v1.0; aligning it with 2:1 needs a decision.

Files: `medabench/` (tracks, learned routers), `experiments/exp34_published_routers.py`, `results/published_v1/`,
`results/benchmark/{V-*,A-*,L-*}/`, `paper/benchmark/` (main.tex, make_tables.py, tables, figure), tests in
`tests/test_benchmark.py`.

Next step: R2 for the remaining routers (plan critic on ML, learned routers on the sequence tracks S and D), then
T2 (Zenodo) and the paper's statistics pass (T3).

## 2026-12-23 (15): R1 (part), Exp 7's PPO agents on the benchmark (Experiment 33); T1 submission guide

Backlog item: R1 (PPO agents done; Liang MARL and the Exp 20 plan critic still to wrap) and T1 (draft).

What was done
- Track B sub-track `soft12`: Exp 6's 12x12 soft-blockage tasks (b = 0.1-0.9, 300 each), the chip
  size Exp 7's PPO agents were trained on. Its 9 task-set files were built alone and added to the
  manifest (81 -> 90 files); the other 81 files and their checksums are unchanged.
- `runner.run_B_agents`: Stable-Baselines3 PPO agents on frozen B tasks (the chip is rebuilt as a
  HealthPPOEnv with the same seed). **Fixed during the work:** the warm-started "ego" agent sees the
  steps left before the deadline, so one run with the 10 T budget changed its behaviour (on-time 110
  instead of Exp 7's 117 on one setting). Agents with such observations are now also run with the
  real deadline; on time = that run succeeded.
- `experiments/exp33_ppo_board.py`: A*, health-aware A* and the 9 final Exp 7 agents (3 kinds x 3
  seeds) on all 9 soft12 settings (475 s, 9 processes, visible window). Models read in place from
  the main checkout's `results/health_ppo/models/` (not changed).
- `benchmark/SUBMITTING.md`: how an outside group runs, scores and reports a result (draft).

Numbers (`results/runner_ppo/SUMMARY.md`)
- **99 of 99** setting x router rows equal Exp 7's stored on-time and eventual counts.
- v1.0 score (1.5x, medium + hard tiers, vs health-aware A* 42.7 %): health-aware PPO with warm
  start 40.2-40.6 % (-2.1 to -2.5 pts, CIs exclude 0), PPO with the health map 29.9-34.2 %
  (-8.5 to -12.8), PPO without health 32.3-33.1 % (-9.6 to -10.3), A* 34.0 % (-8.7 [-10.1, -7.3]).
  Seed spread of the warm-started agent is small (b = 0.5: 36.3-39.0 % on time).

What this means
- The best learned router still loses to the planner it imitates (by about 2 pts), and plain PPO with
  the health map is no better than PPO without it. That matches Exp 7, now on the frozen benchmark.

Not done (stopped for the day on Gokul's instruction)
- The updated tests (`tests/test_cli.py` for 90 task sets, the soft12 reachability case,
  `test_ppo_agents_reproduce_exp7_on_soft12`) are committed but were not run today. Run
  `python -m pytest -q` first next time.
- `benchmark/LEADERBOARD.md` does not yet include soft12 / the PPO agents.

Files: `medaroute/tasksets.py`, `medaroute/runner.py`, `experiments/exp33_ppo_board.py`,
`benchmark/tasks/v1.0/B/soft12_*.npz` and `manifest.json`, `benchmark/SUBMITTING.md`,
`tests/test_cli.py`, `tests/test_tasksets.py`, `tests/test_runner.py`; `results/runner_ppo/`.

Next step: run the test suite; add soft12 and the PPO agents to the leaderboard; then the rest of R1
(Liang MARL on LG, the plan critic on ML under one executor) and the tier-rule decision (Q2c).

## 2026-12-23 (14): Q2c, tier rule: best router vs median router (Experiment 32)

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

## 2026-12-23 (13): Q3, pip package `medabench` and command line

Backlog item: Q3 (done for the per-task tracks; sequence tracks run from Python).

What was done
- `pyproject.toml`: package `medabench` (1.0.0.dev0), modules `medaroute` and `medabench_tasks` (the
  81 frozen task sets, mapped from `benchmark/tasks/`), dependencies numpy, gymnasium, scipy
  (torch and stable-baselines3 optional, for the learning code only). `medaroute.tasksets.ROOT`
  uses `$MEDABENCH_TASKS`, else the repository copy, else the installed copy.
- `medaroute/cli.py` (console script `medabench`): `list`, `verify [--chips]`, `run --track B|R|M|ML
  --router module:function`, `score`. `tests/test_cli.py` (2 tests). `benchmark/README.md`: install
  section.
- Checked outside the repository: built the wheel (111 files, 81 task sets inside), installed it into
  a scratch folder, and from another folder ran a user router module (the example greedy router) on
  hard_worn 30 % with the references, scored it (Greedy 18.0 %, -48.0 [-53.7, -42.0] pts against
  health-aware A* 66.0 %), and verified all 81 task sets from the installed data. Full suite: 105
  passed.

What is not done
- Not published to PyPI (needs an account and Gokul's decision; also the licence of bundling task
  sets derived from Liang et al.'s simulator: our files hold only our seeds and droplet positions,
  not their code).
- Sequence tracks have no command-line entry yet; user routers for them follow
  `medaroute.sensing.Router` (S), `DefectRouter` (D), `lifetime_wear.route` (L).

Files: `pyproject.toml`, `medaroute/cli.py`, `medaroute/tasksets.py`, `benchmark/tasks/__init__.py`,
`tests/test_cli.py`, `benchmark/README.md`, `.gitignore`.

Next step: R1 (learned routers on the board, with the critic re-scored under one executor), Q2c (tier
rule), T1 (submission guide).

## 2026-12-23 (12): Experiment 31, track ML through the runner (reproduces Exp 20's joint-plan baseline)

Backlog item: Q2b (done: every frozen per-task and sequence track except A now runs through the
runner) and R2 / R3 for ML.

What was done
- `runner.run_ML` (the four Exp 24 reference routers on the large multi-droplet tasks) and
  `runner.exp20_joint_baseline` (Exp 20's "Joint plan (Exp 13)" test value: 8 test dice,
  `rl_multi` executor, 1.5x budget). `experiments/exp31_ml_runner.py`, 702 s on 14 processes.
  The leaderboard now has track ML. Test added.

Numbers (`results/runner_ml/SUMMARY.md`)
- **600 of 600** frozen ML tasks give Exp 20's stored joint-plan test value exactly.
- v1.0 (2x, `t <= D`) on-time per setting (4 droplets on 30x30 / 3 droplets on 40x40):

| Router | k4 b0.2 | k4 b0.3 | k4 b0.4 | k3/40 b0.2 | k3/40 b0.3 | k3/40 b0.4 |
|---|---|---|---|---|---|---|
| Joint planning + joint re-planning | 98 % | 91 % | 74 % | 100 % | 98 % | 86 % |
| Sequential reshaping (Exp 12) | 61 % | 49 % | 36 % | 91 % | 85 % | 59 % |
| Health-aware A* (fixed shape), sequential | 61 % | 40 % | 27 % | 89 % | 71 % | 47 % |
| Shiro 2022, sequential | 67 % | 48 % | 25 % | 88 % | 75 % | 49 % |

  Headline (the only medium setting, k4 b0.4): joint planning 74.0 %, sequential reshaping 36.0 %
  (-38.0 [-49.0, -27.0] pts), health-aware A* 27.0 %, Shiro 2022 25.0 % (-49.0 [-59.0, -38.0]).
  Every router delivers every droplet eventually on >= 98 % of tasks.

What this means / caveats
- With 4 droplets, joint planning's lead over the sequential routers grows to 25-38 pts (30x30),
  against 10.9 pts on track M (2-3 droplets): coordination matters more as the chip gets crowded.
- **Tier rule weakness:** the tier is set by the BEST router, so 5 of the 6 ML settings are "easy"
  (joint planning >= 85 %) although the sequential routers are at 25-67 % there. The headline then
  rests on one setting of 100 tasks (wide CIs). For v1.1: add denser ML levels (0.5-0.7), or tier
  by the median reference router. Not changed for v1.0 here.

Files: `medaroute/runner.py`, `tests/test_runner.py`, `experiments/exp31_ml_runner.py`,
`experiments/build_leaderboard_v1.py`, `benchmark/LEADERBOARD.md`; `results/runner_ml/`.

Next step: R1 (wrap the learned routers: PPO agents, Liang MARL, the Exp 20 plan critic) or Q3 (pip
package and command-line runner `medabench run`), and the tier-rule question above.

## 2026-12-23 (11): v1.0 leaderboard page (draft)

Backlog item: R2 (first leaderboard; ML, A and the learned routers are still missing).

What was done
- `experiments/build_leaderboard_v1.py` writes `benchmark/LEADERBOARD.md` from the stored scored
  files of Exps 27-30. Nothing is re-run or estimated. Seven tracks: B, R, M (per task) and D, S,
  L, LG (sequence). Each has a reference router, paired 95 % CIs, usable life, reads per job and
  dead electrodes.

What the board shows (headline numbers, v1.0 rules)
- Health awareness pays everywhere it is tested: B +31.6 pts (health-aware A* over A*), LG +1.1 pts.
- Shape change pays: R +29.1 pts (health-aware reshaping over health-aware A*), L +6.7 pts pooled
  over both wear models (+10.1 simple, +3.2 Elfar), M: joint planning +10.9 over sequential reshaping.
- Health sensing does not pay (S): `ours` is level with `none` and `counts`; wasteful sensing and
  blind routing lose 2-14 pts.
- Defect localisation pays a little (D): +2.3 [+1.2, +3.4] pts over counts, pooled.
- Wear anticipation loses on L (-4.9 [-5.7, -4.1] pooled) and is dropped.

Files: `experiments/build_leaderboard_v1.py`, `benchmark/LEADERBOARD.md`.

Next step: ML runner (Exp 20 joint plan with 8 dice), then R1 (wrap the learned routers: PPO,
Liang MARL, plan critic), then Q3 (pip package and command line).

## 2026-12-23 (10): Experiment 30, track R through the runner (reproduces Exp 9)

Backlog item: Q2b (R done; only ML remains) and R2 / R3 for track R.

What was done
- `medaroute/reshape9.py`: Exp 9's chip, planner and executor as package code; `runner.run_R`.
- `experiments/exp30_r_runner.py`: all 17 frozen R settings x 300 tasks x 4 routers (15 s on 14
  processes), compared with Exp 9's stored counts and scored with the v1.0 rule. Test added.

Numbers (`results/runner_r/SUMMARY.md`)
- **68 of 68** setting x router rows equal Exp 9 (on-time with `<=`, eventual). Exp 9's executor,
  like Exp 6's env, counts arrival on the last allowed step, so `<=` was its rule too.
- v1.0 score (1.5x; tiers easy 8, medium 4, hard 2, stress 3; medium + hard on-time, vs health-aware
  A*): health-aware reshaping A* 49.5 % (+29.1 [+27.1, +31.1]), reshaping A* 27.6 % (+7.2
  [+5.2, +9.1]), health-aware A* 20.4 %, A* 11.2 % (-9.2 [-10.5, -7.9]). Paired time of health-aware
  reshaping: 0.863 [0.852, 0.873] of the reference's.

Caveat (realism): Exp 9's shapes are 3x3, 2x4 and 4x2. They respect Elfar's 2:1 rule but do not keep
the droplet's volume (9 against 8 electrodes). Tracks L, S, D use the volume-keeping library. The
paper should present R as a "shape flexibility" stress test, not as a physical droplet model, or a
v1.1 R track should use 3x4 / 4x3.

Files: `medaroute/reshape9.py`, `medaroute/runner.py`, `tests/test_runner.py`,
`experiments/exp30_r_runner.py`; `results/runner_r/`.

Next step: a v1.0 leaderboard page that collects every track's scored table (B, R, M, D, S, L, LG),
then the ML runner (Exp 20) and R1.

## 2026-12-23 (9): Experiment 29, tracks LG and L through the runner (reproduction and v1.0)

Backlog item: Q2b (LG and L done in the runner; R and ML remain) and R2 / R3 for these tracks.

What was done
- `medaroute/lifetime_wear.py`: Exp 11's wearing chip and four routers as package code (the runner
  must not import experiment scripts). `runner.run_LG`: Liang et al.'s meda-env, unchanged, over a
  chip's 2,000 frozen games. Both plug into `runner.run_sequence`.
- Exp 29 part 1: every Exp 21 planner game re-run through the runner, compared game by game (clean
  success and steps) with Exp 21's `games.csv` (read from the meda-liang worktree).
- Exp 29 part 2 (v1.0): LG degrade 0.5 (new setting; Exp 21 ran only 0.0 and 1.0), n = 2, 3, 4,
  5 chips x 3 routers x 2,000 games; L simple and elfar, chips 2-11, 4 routers, first 1,000 jobs,
  2:1 shapes, deadline T_r2, eventual budget 10 T. Tests: L against Exp 11 per job (both wear
  models), LG against Exp 21 per game.
- Fixed: router names with `*` cannot be Windows file names; the first part-2 run crashed when
  caching "Health-aware A* (fixed shape)". Cache names are now sanitised (135 cached files renamed);
  no finished run was lost.

Numbers
- **Part 1: 90 of 90 chip runs (180,000 games) identical game by game** to Exp 21 (n = 2, 3, 4 x
  degrade 0.0, 1.0 x 5 chips x 3 routers). Time 31-271 s per setting on 14 processes.
- L v1.0 (`results/runner_lg_l/L_v1_*_table.txt`; vs health- and velocity-aware reshaping):

| Router | simple: on-time | vs ref, pts | life | Elfar: on-time | vs ref, pts | life |
|---|---|---|---|---|---|---|
| Health- and velocity-aware reshaping | 48.3 % | - | 356 | 25.7 % | - | 270 |
| + wear anticipation | 47.3 % | -1.0 [-1.9, -0.2] | 327 | 16.8 % | -8.9 [-10.2, -7.5] | 170 |
| Health-aware A* (fixed shape) | 38.2 % | -10.1 [-10.9, -9.3] | 261 | 22.4 % | -3.2 [-3.9, -2.5] | 236 |
| Shiro 2022 | 35.6 % | -12.7 [-14.1, -11.3] | 250 | 19.5 % | -6.2 [-6.7, -5.6] | 210 |

- LG v1.0, degrade 0.5 (clean success; vs health-aware planner): pooled over n = 2, 3, 4 (15 chips):
  health-aware planner 67.9 %, health-blind planner 66.8 % (-1.1 [-1.6, -0.6]), Liang static router
  32.0 % (-35.8 [-36.4, -35.2]). n = 2: 89.4 / 88.7 / 64.7 %; n = 4: 45.6 / 44.4 / 6.2 %.

What this means
- **Our reshaping router keeps a clear lead on track L under the realistic 2:1 rule:** +10.1 pts
  (simple wear) and +3.2 pts (Elfar wear) over fixed-shape health-aware A*. That is close to Exp 26's
  ratio-2 numbers (+8.3 and +2.9 with the old deadline and budget), now with the v1.0 deadline and
  eventual budget.
- **Wear anticipation is dropped as a contribution:** worse than plain reshaping in all four
  measurements (P2b, Exp 26, here), and under Elfar wear even worse than fixed-shape A*.
- On LG, health awareness adds a small but significant 1.1 pts at degrade 0.5.

Files: `medaroute/lifetime_wear.py`, `medaroute/runner.py`, `tests/test_runner.py`,
`experiments/exp29_lg_l_runner.py`; `results/runner_lg_l/` (job and chip-end files, scored
tables, summaries, logs). Cache (laptop only): `C:\Users\Gokul\meda-research\results\runner_seq\cache\`.

Next step: runner for R (Exp 9) and ML (Exp 20 joint plans); then R1 (all routers behind one
interface) and a leaderboard page that collects every track's v1.0 table.

## 2026-12-23 (8): Experiment 28 part 2, tracks D and S scored under the v1.0 rules

Backlog item: Q2b / R2 (tracks D and S run and scored with the v1.0 settings).

What was done
- Exp 28 part 2 through the runner: routers on Elfar's 2:1 shape library (3x4, 4x3), deadline
  ceil(1.5 T_r2), eventual budget 10 T, `t <= D`. D: 2 settings x 10 chips x 5 controllers x 400
  jobs (142 s). S: pcb and sim x 10 chips (0-9) x 8 policies x 600 jobs (884 s). Scored with
  `seq_scoring` (bootstrap over chips).
- **v1.0 sequence lengths decided:** a first try with D's full 1,000-job lists was stopped. In the
  18 chip runs it finished, jobs 401-1,000 were on time 0.1 % of the time (jobs 1-400: 43.1 %)
  but took 86 % of all routing time: past its usable life (~200 jobs) the chip is worn out and
  every job runs to its 10 T budget. v1.0 scores the first 400 (D), 600 (S) and 1,000 (L) jobs,
  the lengths of Exps 18, 17 and 11 (`benchmark_spec.md` section 6). The frozen lists stay longer.

Numbers (`results/runner_seq/*_v1_*_table.txt`; router - reference, pts, 95 % CI over chips)

Track D (reference `counts`):

| Router | h0.05_c1 on-time | vs counts | h0.05_c2 on-time | vs counts | life, pooled (jobs) |
|---|---|---|---|---|---|
| oracle | 49.2 % | +5.0 [+3.7, +6.2] | 48.4 % | +5.9 [+3.7, +8.3] | 214 |
| ours (defect belief) | 45.9 % | **+1.6 [+0.6, +2.6]** | 45.5 % | +3.0 [+1.0, +5.0] | 200 |
| counts | 44.3 % | - | 42.5 % | - | 191 |
| blacklist | 43.2 % | -1.1 [-2.4, +0.0] | 43.1 % | +0.6 [-1.1, +2.7] | 193 |
| elfar (full read per job) | 26.9 % | -17.3 [-19.3, -15.4] | 26.5 % | -16.1 [-17.0, -15.1] | 131 |

Track S (reference `ours`; pooled over pcb and sim, 20 chips): oracle 35.9 % (+0.8 [+0.4, +1.3]),
ours 35.0 % (32 reads/job), none 34.9 % (-0.1 [-0.6, +0.3]), counts 34.9 % (-0.1 [-0.8, +0.4]),
periodic 34.6 % (-0.5 [-1.0, +0.1]), route_all 32.8 % (-2.3 [-2.8, -1.7]), full_job 21.3 %
(-13.8 [-14.4, -13.2]), blind 20.6 % (-14.4 [-15.6, -13.1]). Per setting: pcb ours 40.0 %, sim 30.0 %.

What this means
- **Track D:** under the v1.0 rules our defect-localising controller beats plain counting by +1.6 pts
  with single-electrode defects, where the legacy settings gave a non-significant +0.3
  [-0.6, +1.2] (P2c). The chips differ (v1.0 chips 0-9 against Exp 18's 0-15) as well as the shape
  library, so this is not a clean before/after; both numbers should be reported. Blacklisting gains
  nothing.
- **Track S (negative for our method, as in P2b):** reading health costs charge and does not pay:
  `ours` is level with `none` and `counts`, and only the oracle is (slightly) better. Wasteful
  sensing (route_all, full_job) and blind routing lose clearly. On the benchmark, sensing policies
  are separated mainly by what they lose, not by what they win.

Files: `experiments/exp28_seq_runner.py`; `results/runner_seq/` (D_v1_* and S_v1_* job, chip-end and
scored files, run_log_part2.txt). Chip-run cache (laptop only): `C:\Users\Gokul\meda-research\results\runner_seq\cache\`.

Next step: Exp 29 (running): LG reproduction of all Exp 21 planner games, then v1.0 LG (degrade 0.5)
and L (1,000 jobs).

## 2026-12-23 (7): Q2b (part), sequence-track runner; Experiment 28 part 1 reproduces Exps 17 and 25

Backlog item: Q2b (in progress: D and S done in the runner; R, L, ML, LG still to add).

What was done
- `medaroute/runner.py`: `run_seq` / `run_sequence` run a sequence-track policy over a chip's
  whole frozen job list (tracks D and S) and write the job and chip-end files of `seq_scoring`.
  `max_aspect=2.0` (v1.0: routers use the 2:1 library, deadline T_r2) or `3.0` (legacy: Exp 17/18
  library, T_r3). Every chip run can be cached (`cache=`), so long runs survive a restart.
  Also `runner.b_env(setting, k)`: a frozen track-B task as a Gymnasium environment.
- `benchmark/examples/greedy_router.py` (20-line example router; hard_worn 30 %: on-time 18.0 %
  against 66.0 % for health-aware A* and 8.7 % for A*) and `benchmark/README.md`.
- `experiments/exp28_seq_runner.py` part 1: every stored D and S chip run (first 400 / 600 jobs)
  re-run through the runner with the legacy settings and compared job by job (ok, got, t,
  cumulative reads).
- Tests: `tests/test_runner.py` (6), D and S against stored jobs, v1.0 deadline check, b_env.

Numbers (`results/runner_seq/part1_log.txt`)
- **283 of 283 chip runs identical job by job**: D h0.05_c1 50/50 and h0.05_c2 50/50 (vs Exp 25),
  S pcb 113/113 (vs Exp 17 base, 11 policies on 10 chips + full_step on 3), S sim 70/70 (vs Exp 17
  sim_params). Run time 178 + 189 + 1,080 + 1,223 s on 14 processes.

What did not work
- The first launch of Exp 28 put everything in one pool with no saving in between; part 2 would
  have needed about 4 hours with nothing on disk until the end. It was stopped after 17 min (track D
  already 100/100) and restarted with the per-run cache, with full_step only on its 3 stored chips,
  and with v1.0 track S on 10 chips (0-9) instead of the spec's 20.
- S0 (Kundu et al. TIST 2025): the open-access host still answers HTTP 429.

Files: `medaroute/runner.py`, `experiments/exp28_seq_runner.py`, `tests/test_runner.py`,
`benchmark/README.md`, `benchmark/examples/greedy_router.py`, `results/runner_seq/part1_log.txt`.
Chip-run cache (laptop only): `C:\Users\Gokul\meda-research\results\runner_seq\cache\`.

Next step: Exp 28 part 2 (v1.0 D and S, running now), then the runner for R, L, ML and LG.

## 2026-12-23 (6): Q2, benchmark runner for tracks B and M; reproduces Exp 6 and Exp 24 exactly (Experiment 27)

Backlog item: Q2 (first part done: runner for B and M; the rest split off as Q2b). Also the first
part of R3.

What was done
- `medaroute/runner.py`: runs routers on the frozen task sets and writes the long results format
  of `medaroute/scoring.py` (track, setting, task, router, ok, t, T). Each task is run once with
  the eventual budget (10 T); the scorer computes on-time for any rule. Router interfaces v0:
  track B `planner(env, start, goal) -> actions` (the `routers.ROUTERS` style); track M
  `route(chip, S, G, budget, rng) -> (ok, t)` with the four Exp 24 reference routers. The runner
  loads each task set with its checksum and chip-fingerprint checks. Track M is split into chunks of
  10 tasks for the worker pool (the first run split per setting, and one setting, 3 droplets at
  80 %, kept the run going for most of its 47 min).
- `medaroute/scoring.py`: `on_time(..., rule="<=")` is now the v1.0 default; `rule="<"` reproduces
  the multi-droplet harness of Exps 12-24 (`--rule` on the command line). Tests updated.
- `experiments/exp27_runner_check.py`: all 27 B settings (2 routers) and all 16 M settings
  (4 routers) through the runner, compared with what Exp 6 and Exp 24 stored, then scored with
  the v1.0 rule. B 9 s, M 2,822 s on 14 processes (visible window).
- `tests/test_runner.py`: B reproduces Exp 6 on one setting; M reproduces Exp 24 per task (6 tasks
  x 4 routers). Full suite: 94 passed.

Numbers (`results/runner_check/SUMMARY.md`)
- **Track B: 54 of 54** setting x router rows equal Exp 6's stored on-time and eventual success,
  exactly, with the `<=` rule. With `<` they do not match (for example hard_worn 30 %, health-aware
  A*: 61.7 % instead of the stored 66.0 %).
- **Track M: 12,800 of 12,800** task x router results (ok, t and T) equal Exp 24's per-task file.
- Scored with the v1.0 rule. Track B (1.5x, medium + hard tiers): health-aware A* 45.4 %, A* 13.7 %
  (-31.6 [-33.0, -30.3] pts). Track M (2x): joint planning 45.1 %, sequential reshaping 34.2 %
  (-10.9 [-13.3, -8.5]), health-aware A* 25.9 % (-19.2 [-21.8, -16.5]), Shiro 2022 22.4 %
  (-22.7 [-25.3, -20.0]). The tier counts are the same as under the old rules (B: easy 3, medium 7,
  hard 5, stress 6, excluded 6; M at 2x: 6 / 3 / 3 / 4).

What did not work / corrections
- **Correction to P2 / P2c:** Exp 6 did not use `t < D`. Its env counts a droplet that arrives on the
  last allowed step, so Exp 6's rule was already `t <= D`. Only the multi-droplet harness (Exps
  12-24) used `<`. `benchmark_metrics.md` is corrected.
- S0 (read Kundu et al. TIST 2025) was tried while M ran: the open-access host answered HTTP 429
  (rate limit), nothing downloaded. Still open.

Where today's experiments are saved on the laptop (all under `C:\Users\Gokul\meda-research\`):
- Exp 25: `results\hidden_defects_jobs\` (396 per-job `.npz` in 10 setting folders, rerun.jsonl,
  run_log.txt; the `.npz` are laptop-only) and `results\benchmark_scoring\seq_D_*`
  (`seq_D_jobs.csv` laptop-only).
- Exp 26: `results\aspect_ratio\` (runs.jsonl, SUMMARY.md, summary.csv, run_log.txt,
  240 per-job curves in `curves\`).
- Task sets: `benchmark\tasks\v1.0\` (81 files + manifest.json), build log `results\tasksets_v1\`.
- Exp 27: `results\runner_check\` (B_results.csv, M_results.csv, scored tables, SUMMARY.md,
  run_log.txt).
Everything except the two laptop-only items is also in git.

Files: `medaroute/runner.py`, `tests/test_runner.py`, `experiments/exp27_runner_check.py` (new);
`medaroute/scoring.py`, `tests/test_scoring.py`, `docs/research/benchmark_metrics.md`;
`results/runner_check/`.

Next step: Q2b (runner for R, D, S, L, ML and LG; a Gymnasium environment over the frozen tasks;
a 20-line example router), then R1 (wrap every existing router behind the runner).

## 2026-12-23 (5): Q1b, task sets for tracks S, L, ML, LG; least times for R; two deadline libraries

Backlog item: Q1b (done except track A and the train / validation seeds, split off as Q1c).

What was done
- `medaroute/tasksets.py` extended: **S** (Exp 17: `pcb` and `sim` wear parameters, 20 chips x 1,500
  jobs; same sites and job lists as D), **L** (Exp 11: its own site generator, chips 2-11 x 1,500
  jobs, `simple` and `elfar` wear), **ML** (Exp 20 test tasks: 4 droplets on 30x30 and 3 on 40x40,
  b = 0.2-0.4, 100 each), **LG** (Exp 21: Liang meda-env 30x60, n = 2, 3, 4 x per_degrade 0, 0.5, 1.0,
  5 chips x 2,000 games), and **R least steps** (Exp 9's planner, copied).
- **Sequence tracks (D, S, L) now store the least time of every job twice**: `T_r3` (volume-12
  library up to aspect ratio 3, the deadline of Exps 11, 17, 18) and `T_r2` (3x4 and 4x3 only,
  Elfar's 2:1 rule), the proposed v1.0 deadline. With `T_r2` the least time is 4.3-4.9 % longer on
  average (43-47 % of jobs longer, at most 1.30x).
- **Fixed on the way:** Exp 9's stored hard-mode results use blockage 0.02-0.20 (worn chips with
  hard walls), not 0.1-0.9, and the seed depends on the level index. The first R-hard build used the
  wrong levels; the Exp 9 reachability test caught it. R-hard now uses Exp 9's 8 levels.
- 81 task sets, 1.81 MB, built in 22 s (visible window). Tests (`tests/test_tasksets.py`, 26):
  every stored Exp 17 base job flag (113 chip x policy files) equals `got and t <= ceil(1.5 T_r3)`; L
  sites, job order and chip parameters equal Exp 11's own code (imported unchanged); ML task lists
  equal the 300 + 300 Exp 20 test tasks that were run; R reachable counts equal Exp 9's stored
  `reachable` on all 17 levels; chips regenerate to their fingerprints for every track, LG
  included. Full suite: 92 passed.

Numbers: tasks B 8,100, R 5,100, M 3,200, ML 600 (single tasks); D 2 x 10 x 1,000, S 2 x 20 x 1,500,
L 2 x 10 x 1,500 jobs; LG 9 x 5 x 2,000 games.

What is not done
- **Track A (bioassays)** is not frozen: its assay graphs are UCR MFSimStatic files (academic
  licence, not redistributed) that `exp14_bioassays.py` downloads; they are not on the laptop, and
  the daily run does not download files on its own. Q1c: Gokul fetches them once (or approves the
  download), then A is frozen as assay name + file SHA-256 + chip seeds.
- Train / validation seed ranges (spec section 6) are not written yet (Q1c).
- The choice between `T_r3` and `T_r2` for v1.0 is proposed (`T_r2`), not final: it changes every
  stored sequence-track number by a few points. To decide with the runner (Q2 / R3).

Files: `medaroute/tasksets.py`, `tests/test_tasksets.py`, `experiments/build_tasksets_v1.py`,
`benchmark/tasks/README.md`, `benchmark/tasks/v1.0/` (81 files + manifest),
`results/tasksets_v1/build_log.txt`.

Next step: Q2 (router API `plan(chip, droplets, goals, budget) -> actions` and a runner that scores a
router on any frozen task set with `scoring.py` / `seq_scoring.py`; first check: reproduce the
stored Exp 6 and Exp 13 numbers through the runner).

## 2026-12-23 (4): Q1, frozen task sets v1.0 (tracks B, R, M, D)

Backlog item: Q1 (done for B, R, M 2-3 droplets, D; the rest split off as Q1b).

What was done
- `medaroute/tasksets.py`: generators (the Exp 6, 9, 12/13 and 18 code paths and seeds), `save`,
  `load(track, setting, chips=False)`. A task-set file stores the seeds, starts, goals and least
  time per task, plus a SHA-256 fingerprint of the full chip arrays. The chips themselves are not
  stored (worn chips are float maps, ~60 MB for track B alone): `load(..., chips=True)` regenerates
  them and **refuses** them if the fingerprint differs, so a change in generator code fails loudly.
  Every file's own SHA-256 is in `benchmark/tasks/v1.0/manifest.json` and checked on every load.
- `experiments/build_tasksets_v1.py`: builds all 63 task sets (B 27, R 18, M 16, D 2) in 16 s;
  0.25 MB in total. `benchmark/tasks/README.md` explains the format and the deadline rule.
- `tests/test_tasksets.py` (14 tests): every setting is in the manifest and its checksum matches; a
  changed byte is refused; regenerated chips match the fingerprint (7 settings from all four
  tracks); track D's 1,000-job lists start with the 400 Exp 18 / Exp 25 jobs; **track B reproduces
  Exp 6**: the share of reachable goals equals Exp 6's stored `reachable_tasks` on all 27 settings;
  **track M reproduces Exp 24**: the least time T of all 3,200 tasks equals the stored per-task T.
  Full suite: 80 passed.

Numbers
- Task sets: B 3 x 9 x 300 = 8,100 tasks; R 2 x 9 x 300 = 5,400; M 2 x 8 x 200 = 3,200 tasks
  (8,000 droplets); D 2 settings x 10 chips x 1,000 jobs.

What is not done / caveats
- Track R stores no least time yet: Exp 9's planner lives inside its script (which runs its sweep on
  import); the runner (Q2/R1) will add it.
- Tracks L, S, A, LG and the 4-droplet / 40x40 M sets are not frozen yet (Q1b). Exp 26 showed that
  the deadline of a reshaping track depends on the shape library used to compute the least time; Q1b
  must fix one deadline library per track (proposal: the 2:1 library, Elfar TCAD 2022).
- No train / validation split files yet (spec section 6); the test seeds are the frozen ones.

Files: `medaroute/tasksets.py`, `experiments/build_tasksets_v1.py`, `tests/test_tasksets.py`,
`benchmark/tasks/README.md`, `benchmark/tasks/v1.0/` (63 files + manifest),
`results/tasksets_v1/build_log.txt`.

Next step: Q1b (freeze L, S, A, LG and large M; one deadline library per track), then Q2 (router
API and runner over these task sets).

## 2026-12-23 (3): S1b, reshaping under Elfar's 2:1 aspect-ratio limit (Experiment 26)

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

## 2026-12-23 (2): P3, simulator realism table

Backlog item: P3 (done; two papers still to read, in `papers_needed.md`). New item S1b.

What was done
- `docs/research/realism.md`: one row per simulator parameter (wear, hidden defects, move model,
  shape and speed, chip and deadlines): value, code location, source, and how it was checked
  (verified in the paper's text with section number / verified in Liang's released `meda.py` /
  cited, not re-read / ours).
- Read in full text today: Elfar TCAD 2023 and DATE 2022 (DRL routing), Elfar DATE 2021 and its
  TCAD 2022 journal version (formal synthesis), all open author copies (NSF PAR, Duke CPSL); Shiro
  Biosensors 2025 (MDPI); Liang `meda.py` (our pinned commit).

Findings (all with section numbers in `realism.md`)
- **Confirmed:** tau ~ U(0.5, 0.7), c ~ U(500, 800) (TCAD 2023 Sec. V.A); the three fitted
  (tau, c) of real electrodes, (0.556, 822.7), (0.543, 805.5), (0.530, 788.4), lie inside that box
  (TCAD 2022 Sec. IV.A); "around 5%" hidden inherent defects, not sensed, not given to the router
  (TCAD 2023 Sec. VI.C); 2-bit health sensor (TCAD 2022 Sec. IV.B), as in our tracks S and D; move
  success = mean frontier-set health, diagonal = product of the two sets (TCAD 2022 Sec. V.B worked
  example, 0.532); uniform and 2x2-clustered faults (TCAD 2022 Sec. VII); Liang's decay U(0.6, 1.0),
  mean-health move model and rewards (code).
- **Realism gap 1, aspect ratio:** Elfar TCAD 2022 Sec. V.B limits a droplet's aspect ratio to 2:1
  "to avoid unintentional splitting". Our volume-12 library allows 3:1 (2x6, 6x2), which Elfar's
  limit forbids. Under 2:1 only 3x4 and 4x3 remain. Whether the reshaping gain survives is unknown:
  new backlog item S1b.
- **Realism gap 2, the wear data are from mm-scale PCB DMFB electrodes**, not MEDA microelectrodes
  (TCAD 2023 Sec. V.A says the DMFBs use "the same EWOD principle"). To state in the paper.
- **The published parameter ranges are not one set:** TCAD 2022 Sec. VII.B simulates c ~ U(200, 500),
  tau ~ U(0.5, 0.9). We use the TCAD 2023 (measured) box.
- **Shiro's speed model is not calibrated on a chip** and its own text is inconsistent (diagonal:
  A+B in Sec. 3.1, max(w, h) in formula (10); morph: one unit, A or B steps, or abs(w - h + 1)). Our
  move durations follow formula (10); our reshape cost max(w', h') is ours.
- **Small code difference to Liang:** our `env.py` wears an electrode at `usage >= 50`, Liang's
  `meda.py` at `> 50`. Old results stay as they are; v1.0 decides.
- **Ours (to be named as such):** the sudden-fault hazard 5e-5 on every electrode (Elfar: a faulty
  subset fails suddenly), the read cost omega = 1, hidden defects = dead when actuated, 3-bit sensing
  in some Exp 10-16 settings, the reshape duration, the deadlines.

What did not work
- Liang et al. TCAD 2020 (selective sensing; the 94 % sensing-charge figure behind omega) and
  Keszocze et al. ASP-DAC 2017 (aspect ratio) have no open copy found; added to `papers_needed.md`.

Files: `docs/research/realism.md` (new), `docs/research/papers_needed.md`, backlog (P3 ticked, S1b).
PDF texts were read from temporary downloads, not committed.

Next step: S1b (reshaping gain under max aspect ratio 2, from the Exp 9 / Exp 11 set-ups; small
laptop run), then Q1 (frozen task sets; `medaroute/tasksets.py` drafted, not committed yet).

## 2026-12-23: P2c, track D scoring (Experiment 25) and the v1.0 deadline rule

Backlog item: P2c (done).

What was done
- `experiments/exp25_hidden_defects_jobs.py`: re-runs **all 396 stored Exp 18 chip runs** (10 settings,
  8-16 chips, 5 controllers, 400 jobs each) with the same code path and seeds, now saving per job
  on-time, delivered, time and cumulative reads, plus the final health map (Exp 17 `.npz` format).
  `exp18_hidden_defects.py` is not edited (its `run_one` is copied, because the script parses argv
  at import). 14 worker processes on the laptop, visible window, 1,536 s.
- Each re-run is checked against the stored Exp 18 aggregates. **389 of 396 match exactly; 7 differ**
  (listed in `tests/test_seq_scoring.py`, `EXP18_DIFF`): 4 only in mean time (by at most 0.015 time steps
  per job), 3 also in on-time: h0.05_c2_f5e-5 chip 0 counts (last quarter 5.0 -> 3.0 %, mean time 73.02 -> 73.33),
  h0.10_c2 chip 6 counts (34.00 -> 33.75 %), h0.10_c2 chip 7 blacklist (33.25 -> 31.00 %, 96 -> 102
  flagged). Same seeds and code, so the cause is a late divergence somewhere in a 400-job sequence
  (probably a tie in the planner broken differently); not found today. The effect on the Exp 18
  summaries is within their CIs.
- `experiments/score_track_d.py`: scores track D with `seq_scoring` (bootstrap over chips), with
  `counts` and with `ours` as reference, and measures the deadline rule (recomputes every job's
  deadline from the seeds; asserts the stored flags equal `got and t <= D` for all 158,400 jobs).
- Test `test_track_d_long_format_matches_runs`: long format gives back every Exp 25 aggregate, and the
  set of runs that differ from Exp 18 is exactly the 7 above. Full suite: 66 passed.
- **Deadline rule for v1.0 decided: `t <= ceil(s T)` on every track** (`benchmark_metrics.md`).

Numbers (`results/benchmark_scoring/seq_D_*`; router - counts, 95 % CI over chips)

All 10 settings pooled (76 paired chips, settings weighted equally):

| Router | on-time | vs counts, pts | usable life (jobs) | vs counts, jobs | jobs to 1st failure | reads/job | dead at end |
|---|---|---|---|---|---|---|---|
| oracle (true defects) | 54.5 % | +5.2 [+4.7, +5.6] | 237 | +18.9 [+13.4, +24.6] | 51.3 | 0 | 52.4 |
| ours (Bayesian defect belief) | 52.4 % | +3.0 [+2.6, +3.5] | 230 | +12.2 [+7.5, +17.1] | 29.0 | 0 | 52.6 |
| blacklist | 50.2 % | +0.9 [+0.4, +1.4] | 225 | +7.0 [+3.2, +11.0] | 32.9 | 0 | 53.1 |
| counts | 49.3 % | - | 218 | - | 28.4 | 0 | 53.7 |
| elfar (full read per job) | 29.9 % | -19.4 [-20.1, -18.8] | 142 | -76.1 [-81.3, -70.7] | 20.4 | 900 | 73.9 |

The realistic main setting h0.05_c1 with sudden faults (f5e-5, 16 chips): ours +0.3 [-0.6, +1.2] pts,
life -7.9 [-16.7, +0.8] jobs, i.e. **no significant gain**; oracle +3.8 [+2.7, +4.9]. With 2x2
defect clusters (h0.05_c2_f5e-5, 12 chips) ours gains (Exp 18 SUMMARY: +5.1 [+3.8, +6.3]).

Deadline rule (all 396 chip runs): 7.7 of 400 jobs per chip end exactly at the deadline; on-time
47.2 % with `<=`, 45.2 % with `<` (-1.9 pts), about the same for every router; of all router pairs in
the 10 settings only one changes order: h0.02_c1, counts vs ours, 61.88 / 61.97 % with `<=` and
59.91 / 59.88 % with `<`, a tie either way (`seq_D_deadline_rule.csv`).

What did not work / caveats
- **Not bit-for-bit reproducible:** 7 of 396 Exp 18 chip runs differ (above). Exp 25's files are now
  the track D reference; the cause of the divergence is still open.
- **Our defect-localising controller only helps clearly with clustered defects or without sudden
  faults.** In the single-electrode defects + sudden faults setting it is level with plain `counts`.
  The pooled +3.0 is driven by c2 and fault-free settings; the paper must not quote it alone.
- **Exp 18 does not match the spec's track D size:** 400 jobs (spec: 1,000) and 8 or 16 chips
  (spec: 10). Q1 freezes the spec size; the first 400 jobs of each chip's 1,000-job list are the
  Exp 18 jobs (same random stream), so these numbers are a prefix of the v1.0 track.
- Dead electrodes at the end count hidden defects too (D() is 0 on them); `final_D_wear` (wear only)
  is saved in the `.npz` files for a wear-only column later.

Files: `experiments/exp25_hidden_defects_jobs.py`, `experiments/score_track_d.py` (new);
`tests/test_seq_scoring.py` (test added); `docs/research/benchmark_metrics.md` (deadline rule);
`results/hidden_defects_jobs/rerun.jsonl` and `run_log.txt`; `results/benchmark_scoring/seq_D_*`.
On the laptop only (gitignored, 6.6 MB + 5.8 MB, rebuilt by the two scripts in about 27 min):
`C:\Users\Gokul\meda-research\results\hidden_defects_jobs\h*\chipNN_<policy>.npz` and
`results\benchmark_scoring\seq_D_jobs.csv`.

Next step: P3 (realism table, started today in `realism.md`), then Q1 (frozen task sets).

## 2026-12-19: P2b, sequence-track scoring (tracks L and S)

Backlog item: P2b (done for tracks L and S). Track D is split off as P2c, because Exp 18 stored no
per-job data. Track A comes with the bioassay task set in Q1.

What was done
- `medaroute/seq_scoring.py`: long job format (track, setting, chip, router, job, ok, got, t, reads)
  plus a chip-end file (dead electrodes). Per-chip metrics: on-time, eventual, jobs before the
  first failure, usable life (rolling 50 jobs, level 0.5, the Exp 17 rule), late on-time (last third),
  reads per job, and dead electrodes at the end. **Paired bootstrap over chips** (stratified by setting).
  The loader refuses routers that ran on different chips or job counts. Also a command line, and
  converters from the stored Exp 17 `.npz` folders and the Exp 11 `lifetime_wear*` folders.
- `tests/test_seq_scoring.py`, 5 tests: the first-failure and life definitions, identical routers
  give 0, a clear gap is found, mismatched job counts are refused, and **exact reproduction of the
  stored numbers through the long format**: per-chip on-time, delivered and total reads of every
  Exp 17 run in 3 regimes (base, omega0, defects5) against `runs.jsonl`; the on-time and usable-life
  columns of the stored Exp 17 `SUMMARY.md` (base); and success, jobs before first failure, last-500
  success and dead electrodes of all 80 Exp 11 chip x method rows (simple and Elfar wear).
  Full suite: 65 passed.
- `experiments/score_sequence_tracks.py`: converts all 818 Exp 17 chip runs (20 regimes) and 80 Exp 11
  chip runs and scores them; visible window, 110 s.
- `benchmark_metrics.md`: new section with the sequence-track definitions and open points.

Numbers (`results/benchmark_scoring/seq_*`; router - reference, 95 % CI over chips)

Track S, Exp 17 `base` (10 chips x 600 jobs, reference = ours):

| Router | on-time | vs ours, pts | usable life (jobs) | vs ours, jobs | reads/job | dead at end |
|---|---|---|---|---|---|---|
| ours | 44.0 % | - | 283 | - | 21.1 | 56.8 |
| oracle (true health) | 44.3 % | +0.3 [-0.8, +1.4] | 282 | -1.5 [-8.2, +4.8] | 0 | 53.8 |
| none (no reads) | 44.4 % | +0.3 [-0.4, +1.0] | 292 | +8.8 [-4.5, +25.5] | 0 | 54.7 |
| periodic | 43.4 % | -0.7 [-1.8, +0.4] | 278 | -5.5 [-11.0, +0.2] | 36.0 | 57.6 |
| route_all | 39.4 % | -4.6 [-6.0, -3.2] | 261 | -22.2 [-31.7, -13.0] | 108.9 | 69.9 |
| ours, no reshaping | 30.4 % | -13.6 [-15.6, -11.9] | 202 | -80.8 [-96.7, -66.0] | 24.9 | 78.6 |
| full_job | 26.0 % | -18.0 [-19.9, -16.3] | 176 | -106.8 [-117.6, -97.1] | 900 | 179.3 |
| blind | 20.8 % | -23.2 [-25.1, -21.4] | 143 | -140.3 [-155.5, -127.1] | 0 | 226.5 |

The chip bootstrap gives exactly the CIs in the stored Exp 17 SUMMARY.md (same construction, seed 0),
with the sign flipped (there it is ours - method).

Track L, Exp 11 (10 chips x 1,000 jobs, reference = health- and velocity-aware reshaping):

| Router | simple wear: on-time | vs ref, pts | life | Elfar wear: on-time | vs ref, pts | life | dead (Elfar) |
|---|---|---|---|---|---|---|---|
| Reshaping (ref) | 48.9 % | - | 380 | 29.7 % | - | 304 | 21.1 |
| + wear anticipation | 47.4 % | -1.4 [-2.6, -0.1] | 357 | 26.8 % | -2.9 [-3.6, -2.2] | 258 | 25.9 |
| Shiro 2022 | 38.0 % | -10.9 [-12.1, -9.5] | 248 | 22.4 % | -7.3 [-8.2, -6.4] | 226 | 82.6 |
| Health-aware A* | 33.2 % | -15.7 [-17.1, -14.3] | 209 | 21.0 % | -8.7 [-9.6, -7.8] | 218 | 6.9 |

What did not work / caveats
- **Negative result for our own add-on:** "wear anticipation" is worse than plain reshaping under both
  wear models, and significantly so (-1.4 and -2.9 pts, the CIs exclude 0). Exp 11 called it new; on
  this scoring it must not be listed as an improvement.
- **Sensing does not pay off in the base regime:** reading health ("ours", 21 reads/job) is no better
  than never reading ("none") or than the oracle; all three CIs include 0. As in Exp 17, "ours" only
  wins against wasteful sensing (route_all, full_job) and blind routing.
- **Dead electrodes do not rank routers the way success does:** under Elfar wear, health-aware A*
  leaves the fewest dead electrodes (6.9) but has the lowest on-time share (21.0 %). The column must
  stay a side metric, not a score.
- **The deadline rule differs:** the sequence harnesses (Exp 11, 17) count a job that finishes exactly
  at the deadline as on time (`t <= ceil(1.5 T)`); the per-task tracks (Exp 6-24, P2) do not (`<`).
  The P2 note "the Exp 6-24 rule" holds for those tracks only. v1.0 must pick one rule (P2c / Q1).
- Usable life here uses window 50 (Exp 17). Exp 11 reported window 100, so its stored life numbers
  differ from the ones above.
- Pooled over all 20 Exp 17 regimes (`seq_S_all_table.txt`), the absolute columns cannot be compared
  between routers, because the old runs did not run every policy in every regime (ours on 153 chips,
  random on 10). Only the paired vs-ref columns can.
- Track D cannot be scored yet: Exp 18's `runs.jsonl` holds only chip aggregates, no per-job flags.

Files: `medaroute/seq_scoring.py`, `tests/test_seq_scoring.py`, `experiments/score_sequence_tracks.py`
(new); `docs/research/benchmark_metrics.md` (section added); `results/benchmark_scoring/seq_*`
(tables, per-setting and pooled CSVs, chip-end files, run log). The long job files
`seq_S_jobs.csv` (18 MB) and `seq_L_jobs.csv` (5 MB) stay on the laptop in
`C:\Users\Gokul\meda-research\results\benchmark_scoring\` (the script rebuilds them in about 2 min).

Next step: P2c. Re-run Exp 18 (hidden defects) with per-job flags saved, through a new script that
imports the Exp 18 code without editing it (about 5 s per chip run), then score track D. After that, P3.

## 2026-12-18 (evening): P2, metrics and scoring script

Backlog item: P2 (done for the per-task tracks; sequence-track metrics split off as P2b). Extra
session on Gokul's request after P1b.

What was done
- `docs/research/benchmark_metrics.md`: the results-file format (long: track, setting, task,
  router, ok, t, T), per-task metrics (on time = ok and t < ceil(s*T), the Exp 6-24 rule; eventual;
  paired time ratio on tasks both routers solved, geometric mean), leaderboard scores (headline =
  mean on-time over medium + hard settings, easy on-time as sanity, stress eventual, time vs
  reference) and 95 % paired stratified bootstrap CIs (10,000 resamples).
- `medaroute/scoring.py`: loader (refuses files where routers were not run on the same tasks),
  the metrics, the bootstrap, tiers by the spec rule, the leaderboard, a command line
  (`python -m medaroute.scoring results.csv --ref ... --slack ...`), and a converter from Exp 24's
  wide `per_task.csv`.
- `tests/test_scoring.py`, 7 tests: ceil deadline rule, paired ratio only on jointly solved
  tasks, bootstrap is exactly 0 for identical routers and finds a clear gap, unpaired files are
  rejected, a hand-made example, and **the scorer reproduces Experiment 24's stored on-time and
  eventual counts on all 64 router x setting rows at all 5 deadlines (320 checks)**. Full suite: 60 passed.
- Scored Experiment 24 (3,200 tasks, 4 routers); about 2.5 s per scoring, so no long window run.

Numbers (reference = joint planning + joint re-planning; `results/benchmark_scoring/`)

| Router | headline on-time, 2x (medium+hard, 6 settings) | vs joint, pts (95 % CI) | stress eventual, 2x | time / joint on solved tasks (95 % CI) |
|---|---|---|---|---|
| Joint planning + re-planning | 43.2 % | - | 99.2 % | 1 |
| Sequential reshaping (Exp 12) | 32.5 % | -10.7 [-12.9, -8.3] | 96.2 % | 1.104 [1.093, 1.115] |
| Health-aware A* (fixed shape) | 24.1 % | -19.1 [-21.8, -16.5] | 86.9 % | 1.189 [1.176, 1.202] |
| Shiro 2022 (velocity-aware) | 20.6 % | -22.6 [-25.2, -19.9] | 38.8 % | 1.287 [1.265, 1.309] |

- At 1.5x (5 headline settings) the order of the last two flips: health-aware A* 21.4 % vs Shiro
  23.7 % (vs joint -26.0 and -23.7 pts). The ranking of the two weakest routers therefore depends
  on the deadline; the top two do not.
- Common random numbers pay off: paired CIs on the headline difference are 4.6-5.3 pts wide,
  unpaired ones 6.4-6.7 pts (1.22-1.47x wider; `paired_vs_unpaired.txt`).

What did not work / caveats
- The headline number is only comparable under one frozen tier map: joint planning scores 47.4 % at
  1.5x and 43.2 % at 2x because a longer deadline moves different settings into medium + hard.
  Hence the rule (in the metrics doc) that tiers are stored with the task set, not recomputed.
- Shiro 2022 delivers every droplet on only 38.8 % of stress tasks at 2x (66.9 % at 1.5x is a
  different set of stress settings): in its sequential form it fails on the 50-80 % levels, which
  matches Exp 13 (e.g. 15 of 200 at 80 %, 3 droplets).
- Sequence-track metrics (lifetime, reads, violations, decision time) are not implemented yet
  (P2b).

Files: `medaroute/scoring.py`, `tests/test_scoring.py`, `docs/research/benchmark_metrics.md` (new);
`results/benchmark_scoring/` (leaderboards and per-setting tables at 1.5x and 2x, printed tables,
`paired_vs_unpaired.txt`). The 840 KB long-format copy `exp24_long.csv` stays on the laptop
(rebuilt with `scoring.wide_to_long` from `results/multi_deadline/per_task.csv`).

Next step: P2b (sequence-track scoring on the stored Exp 17/18 runs), then P3 (parameter sources).

## 2026-12-18: P1b, multi-droplet deadline (Experiment 24)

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

## 2026-12-17: P1, benchmark spec and difficulty tiers (Experiment 23)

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

## 2026-12-09: M1, prior-art check for a MEDA routing benchmark

Backlog item: M1 (done).

What was done
- Literature and code search (web, OpenAlex, GitHub, DataCite and the Mendeley API) for any existing
  MEDA or DMFB *routing* benchmark suite. Written up in `docs/research/benchmark_novelty.md`.
- No compute run was needed today.

Findings
- **No MEDA routing benchmark suite found** (about 75% confidence; IEEE Xplore, ACM DL and Scholar
  could not be searched from here).
  - Liang `meda-env`: a PettingZoo simulator, last commit June 2021, no frozen tasks.
  - Elfar `melfar87/MEDA`: reference code with a test-case generator, no suite.
  - Classic DMFB Suites I-III (2006-2009): no wear model and no public download found.
  - 2025-2026 MEDA routing papers (about 10 screened: Tokyo Tech, Shiro / Hamachiyo, VLSID 2026,
    VGAE 2026): each uses its own instances and metrics.
- Closest things to a benchmark:
  - FlockRoute dataset (Mendeley, Oct 2026, active-matrix DMF). It is only a 14 KB `figdata.xlsx`.
  - The Utah MFDA suite and CIDARLAB benchmarks: flow-based microfluidics, a different technology,
    but a precedent that this kind of paper gets published.
- Overlap to cite, not claim: `codebreaker32/meda` (another BTP, Sept-Nov 2026) already has a
  Gymnasium MEDA env (`MEDA-Routing-v0`) reimplementing Elfar TCAD 2023 with 3 routers. So we
  must not claim "first Gymnasium MEDA env".
- Safe claim (in `benchmark_novelty.md`): first open MEDA routing benchmark with frozen, versioned
  task sets including wear, graded health, hidden defects and sensing cost; fixed metrics; one
  router API; reference results from several router families.

What did not work / new risk
- Kundu et al. TIST 2025 is open access on the TUM repository (link in `papers_needed.md`). Its
  body text could not be extracted: glyph-encoded fonts, and no poppler or pypdf on the laptop. The
  readable figure labels include "Shape changing information: Morphing, Splitting" next to
  "Routing cost". This raises the novelty risk for track S (health-aware reshaping). Gokul to read
  Sections 3-5.

Files: `docs/research/benchmark_novelty.md` (new), `docs/research/papers_needed.md` (Kundu
open-access link; FlockRoute, Utah suite, Suites I/II added), `docs/research/backlog.md`.

Next step: P1, write `docs/research/benchmark_spec.md` (tracks, tiers, chip sizes, droplet model,
time budgets), reusing the protocols of Experiments 6, 11, 17, 18, 20 and 21 so that the
reference numbers already exist.

## 2026-12-08 (evening): new main target, benchmark paper

- Gokul set the main target: a benchmark paper that others use to compare their routers with all
  existing MEDA routing algorithms. Backlog reordered (M, P, Q, R, S, T). A1 is kept as done (S1).
- Next step: M1, check that no MEDA routing benchmark suite exists yet, then P1 (spec).

## 2026-12-08: A1, droplet reshaping in Liang et al.'s simulator (Experiment 22)

Backlog item: A1 (done).

What was done
- `medaroute/liang_env.py`: a droplet may now change shape in Liang et al.'s simulator, without
  editing their `meda.py`. `SHAPES` = 7x7, 6x8, 8x6, 5x10, 10x5 (area within one electrode of 49,
  since an exact 49 is only 7x7 or 1x49; aspect ratio at most 2). Actions 0-7 are their moves,
  action 8 + k reshapes to `SHAPES[k]` around the same centre (shifted onto the chip at the edges).
  A `ShapedDroplet` subclass of their `Droplet` allows rectangles and keeps radius 3, so their
  arrival and too-close rules are unchanged. A reshape succeeds with the mean health of the NEW
  footprint (their `getMoveProb` is wrapped on the env instance). New: `enable_reshaping`,
  `step_shaped`, `footprint`, `shape_prob_maps`, and `run_episode(..., reshape=True)`.
  On arrival a droplet becomes their 7x7 goal droplet (their own rule).
- `tests/test_liang_reshape.py`, 6 tests: area and aspect kept, footprint on the chip and centred,
  3,000 random moves/reshapes keep the shape and stay on the chip, reshape success uses the new
  footprint (never succeeds onto dead electrodes, always onto healthy ones), probability maps equal
  their own `getMoveProb`, and with reshaping enabled but unused 40 games give exactly the same
  results, usage and health as their unchanged simulator. Full suite: 53 passed.
- Experiment 22 (`experiments/exp22_reshape_headroom.py`, 87 s on 10 processes): how much reshaping
  could help before building the planner. Experiment 21 protocol (30x60 chip, 2 droplets, 2,000 games
  in a row per chip, 5 chips per setting), health-aware planner WITHOUT reshaping; at every step of
  every unfinished droplet: move-success probability of its 7x7 footprint vs the best of the 5 shapes
  at the same centre. Mean over 5 chips, +- = 95% CI (t, 4 df).

| degrade | games | all arrived | p (7x7) | p (best shape) | gain | steps with gain > 0.05 | expected tries per move 7x7 -> best |
|---|---|---|---|---|---|---|---|
| 0.5 | 1-500 | 96.5% | 0.833 | 0.849 | +0.016 +- 0.002 | 5.7% | 1.22 -> 1.20 |
| 0.5 | 501-1000 | 95.9% | 0.655 | 0.682 | +0.027 +- 0.002 | 18.3% | 1.55 -> 1.49 |
| 0.5 | 1001-1500 | 95.5% | 0.601 | 0.631 | +0.030 +- 0.003 | 21.4% | 1.69 -> 1.61 |
| 0.5 | 1501-2000 | 95.7% | 0.582 | 0.613 | +0.030 +- 0.002 | 22.8% | 1.75 -> 1.66 |
| 1.0 | 1-500 | 94.3% | 0.525 | 0.544 | +0.019 +- 0.001 | 6.8% | 2.53 -> 2.37 |
| 1.0 | 501-1000 | 57.5% | 0.141 | 0.156 | +0.015 +- 0.001 | 4.0% | 11.55 -> 9.72 |
| 1.0 | 1001-1500 | 16.8% | 0.067 | 0.079 | +0.012 +- 0.001 | 1.9% | 29.83 -> 20.49 |
| 1.0 | 1501-2000 | 5.8% | 0.042 | 0.052 | +0.009 +- 0.001 | 0.8% | 57.49 -> 33.25 |

What this says (honestly)
- The LOCAL headroom (same centre, best shape) is small: +0.01 to +0.03 in move-success probability,
  about 5% fewer expected tries per move on the half-degradable chip. Most of the chip wears evenly
  under a 7x7 droplet, and every shape covers ~49 of the same random electrodes.
- With every electrode degradable (degrade 1.0) the chip is dead after ~1,000 games (p ~ 0.04 under
  any shape); reshaping cannot rescue it. The larger drop in expected tries there (57 -> 33) comes
  from a few nearly dead positions (1/p is convex, p clipped at 1e-3), not from a broad gain: do not
  quote it as a headline.
- Not measured yet: the path-level gain. A reshaped droplet can take routes the 7x7 cannot use well
  (thin shapes along a worn corridor's healthy edge), which a planner over (position, shape) can
  exploit. Experiment 9 found its gain mostly that way. This is what A2 measures.

Files: `medaroute/liang_env.py`, `tests/test_liang_reshape.py`, `experiments/exp22_reshape_headroom.py`,
`results/liang_reshape/` (headroom_steps.csv per chip and quarter, headroom_summary.csv, run_log.txt).
Liang's `meda.py` stays in `data/liang_meda_env/` (gitignored, downloaded on first use).

Next step: A2. Cost-to-go over (centre, shape) in this simulator (states 30x60x5, moves keep the
shape, reshape actions with 1 / p(new footprint)), plug into PlannerAgent; pilot on 2 droplets,
degrade 0.5, 5 chips x 2,000 games against the Experiment 21 health-aware planner on the same games.
If the gain stays under ~1 point of arrival rate, note it as a negative result for random
degradation and test a structured-wear chip (worn corridors) before A3.

## 2026-12-08: set-up

- Started the daily routine on branch `research-daily` (based on `liang-benchmark`, which
  has Experiment 21 and the Liang et al. simulator wrapper).
- Wrote the ordered backlog (`backlog.md`). First item: A1, reshaping in the Liang simulator.
- Next step: A1.
