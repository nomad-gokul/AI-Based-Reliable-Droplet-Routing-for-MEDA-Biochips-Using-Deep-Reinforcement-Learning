# Benchmark v1.1: proposals from the 27 Dec experiments

Each proposal names the experiment behind it. Nothing here changes v1.0; the frozen task sets and the v1.0 scoring
stay as they are.

1. **Optimum rows (Exps 56-59).** Publish the deadline-aware DP value as an upper-bound row on every single-droplet
   track with an exact sensor (V-soft, V-hard), and the independence bound on M (Exp 60). Ours is at 98-99 % of the
   optimum on V, so V now measures single-droplet routing that a planner nearly solves; M, L and the sensing tracks
   carry the open headroom.
2. **Several dice per task (Exps 50, 60, 64, 68).** On V-soft 90 % of the per-task variance of a lead is the move
   dice; 5 dice per task halve the CI width at no change to the tasks. Keep the one-die run as the reproducible
   board, and add a 5-dice score (seeds seed + 1 + d x 10^7) for the paper's numbers.
3. **Track A as chip life (Exps 47, 66).** Every router completes runs until the chip is worn out, then none, so
   score A as runs before the first late run, over 20 chips, with the schedule capped near the longest life
   (PCR 30 runs at 1.5 x; in vitro and protein 20 runs at 3 x, which they need to separate routers).
4. **Keep the 1.5 x deadline on V (Exps 36, 59).** It separates the published routers best; tighter or looser
   deadlines do not open headroom for ours (within 1.5 points of the optimum at 1.25, 1.5 and 2 x).
5. **Expose the speed model, require routers to read it (Exp 62).** A router that assumes the wrong speed model
   loses up to 8 points; ChipView.unit_speed already says which model a chip uses.
6. **Robustness variants as optional tracks (Exps 41, 45, 54, 55).** Fresh task sets, chip sizes 20 and 45,
   droplet volumes 6, 20, 24, sensor noise 0.05-0.2: all keep the ranking; publish them as checks, not as scored
   tracks.
7. **Portable fingerprints (Exp 51).** Done: rounded chip fingerprints in the manifest; keep both.
8. **More droplets (Exps 63, 68).** M-k4 (4 droplets) separates joint from sequential planning by 32 points; worth a
   scored setting in M.
9. **Several droplets with walls (Exps 81-83).** M-hard separates the routers more than M (joint planning +22 over
   sequential, reshaping +13.3 inside joint planning); add it as a scored multi-droplet setting. Draw only routable
   tasks (every droplet's goal reachable with reshaping): as frozen, 43 % of its headline tasks cannot be routed by
   any router (Exp 87), as in V-hard (Exp 44). Built as M-hard-r (Exp 115): with only routable tasks every
   setting is easy for joint planning (81-99 %), so it needs more walls: M-hard-r2 (10 and 12 % walls, Exp 116) has a 3-droplet headline
   where joint planning doubles every sequential router; propose it.
10. **A stronger LG reference (Exps 73-75).** The windowed space-time planner is +7.0 points over the Exp 21 planner
    on the frozen LG board; use it as LG's reference router.
11. **Report the routable share and a routable-only headline (Exps 44, 87, 89).** A third or more of the walled
    headline tasks cannot be routed by any router; report each level's routable share and the headline on routable
    tasks next to the all-task headline (routable = goal reachable with reshaping, every droplet). Or draw routable
    tasks only: V-hard-r (Exp 119) keeps all 8 wall levels in the headline, ours +25.2 over health-aware A*.
12. **A fast multi-droplet reference (Exps 94-98).** `joint-on-time-fast` (CBS limit 5, deadline-aware plan
    choice) is as good as or better than joint-on-time on M, M-k4 and M-hard at half the scoring time; use it as the
    multi-droplet reference router, and report planning time next to on-time rate.
13. **Offer the bin-midpoint health estimate in the API (Exps 49, 80, 108, 113, 114).** Every planner gains from
    reading a b-bit sensor at the middle of its bin, most with 1 bit and several droplets (+10.4 with the plan
    choice); add `ChipView.health_estimate` (reading + 1 / 2^(b+1) below 1) so submissions need not reimplement it.
14. **Score with 3 dice per task (Exp 121).** Dice are 59-90 % of the variance of a paired difference; 3 dice per
    frozen task shrink the headline intervals by 25-40 % at no freezing cost. Walled tracks gain more from more
    tasks than from more dice. The runner takes `--die d` (Exp 122).
15. **Large-chip tracks (Exps 127, 128, 137).** V-soft/V-hard at 60 x 60 and 90 x 90 and L-*-s60 are frozen. They keep
    the ranking (Kendall tau 1.00), separate the routers more than 30 x 30 (V-hard lead +4.0 at 30, +13.8 at 90) and
    the exact optimum is still computable (about 6 min per track with 4 processes), so they can carry optimum rows.
16. **Report useful chip life, not only mean success (Exps 134-136).** Under Elfar wear every chip is used up within
    about 700 jobs, so L-elfar already covers the whole life; report successful jobs per chip (ours 271, health-aware
    A* 234) and the index of the last success. Chip life is limited by site wear, so a placement variant (a spare
    footprint per site, +8-11 % jobs for any router) could be an optional design track, kept apart from routing.
17. **Sensor-calibration tracks (Exps 146-151).** L-elfar-bm25 (sensor 0.25 low), its per-electrode variant
    L-elfar-bm25-sd15 and A-pcr-c20-bm25 separate routers that check their sensor from those that trust it (ours
    27.7 % with per-chip self-calibration against 19.6 % without on L-elfar-bm25). An optional robustness board;
    the frozen boards keep an unbiased sensor.
18. **The fabricated chip's shape (Exps 182-184).** Every v1.0 track is square; the fabricated MEDA biochip is
    60 x 30 microelectrodes (Liang et al., TCAD 2020). V-soft/V-hard(-elfar)-30x60, L-simple/L-elfar-30x60,
    M-hard-r-30x60 and A-pcr/-invitro/-protein-30x60 are frozen: the ranking is unchanged on all four boards and the leads are larger than on 30 x 30 (V-hard +8.4
    against +4.0; chip life under Elfar wear +8.6 against +3.7). Propose them as the realistic-size boards, beside
    or instead of 60 x 60.
19. **A move-model robustness board (Exps 175-180).** Tracks whose true step success is p ** 0.7 or p ** 1.5 while
    routers plan with p (L-elfar-m07/-m15, V-*-m07/-m15, M-hard-r-m07/-m15) test whether a router depends on the
    simulator's move model being exact. Ours stays first on all of them; the narrowest case is V-hard-m07 (+1.1
    over Shiro 2022). Optional, like proposal 17.
20. **Shiro et al.'s diagonal rule as an option (Exps 190, 193).** The v1.0 simulator charges a diagonal move
    max(h, w) steps; Shiro et al. state h + w. With their rule ours leads by more everywhere (bioassays on 30 x 60:
    PCR 21.6 runs against 10.2). Keep max(h, w) for v1.0 comparability, offer `diag_sum` as a documented option,
    and consider the 30 x 60 bioassays with it as the most realistic board. A one-step reshape is not a sensible
    option in this move model (Exp 191).
21. **Clustered faults as an option (Exps 210-214).** v1.0 scatters dead electrodes; Elfar et al. also use 2 x 2
    clusters (TCAD 2022 Sec. VII). `cluster=c` puts them in aligned c x c blocks of the same density, keeping each
    task's start, goal and wear. The ranking is unchanged on every board, but the size of the gap depends on it:
    on soft chips our lead over health-aware A* falls from +9.6 (scattered) to +2.7 (4 x 4), and on walled chips
    it grows. Add the -c2 boards beside the scattered ones so that a router's gain is not tied to one fault layout;
    joint planning's lead with several droplets is unchanged (+24.0 on M-hard-r-c2).
22. **Partly successful diagonal moves (Exp 245, not yet built).** In Elfar et al.'s model (DATE 2021, Fig. 5) a
    diagonal action's outcomes appear to include moving along only one axis, with the probabilities of the two axis
    components multiplied (inferred from the figure; the text does not say so). v1.0's diagonal step succeeds or
    fails as a whole. An option for this needs the executor to report where the droplet ended and every offline
    router to replan from there; the effect on the ranking is not known.

23. **Tell routers the deadline (Exp 255).** v1.0's single-droplet scorer gives a router the long eventual budget and
    reads on time from that run, so a deadline-aware router must recompute the deadline from the public rule. Pass it
    as an explicit argument (and keep the budget for the eventual run), so that submitters cannot get it wrong.
