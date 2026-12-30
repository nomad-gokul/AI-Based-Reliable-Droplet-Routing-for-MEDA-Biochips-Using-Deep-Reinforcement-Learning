# Known limits of health- and velocity-aware reshaping (as of Experiment 256)

Every limit found so far, with its numbers and the experiment that measured it. All numbers are copied from
`findings_2026-12-27.md` and the result files named in `log.md`. "Lead" is ours minus the best other router on
v1.0's headline (medium + hard settings), 95 % paired bootstrap CI.

## Where the lead is small or zero

1. **Walled chips, mean-health move model, loose deadline.** At 2 x and 3 x the least time, Shiro 2022 is level
   with ours on V-hard (+0.3 [+0.1, +0.7] at 2 x, +0.0 at 3 x; Exps 132, 181), on 30 x 60 too (+0.4 and +0.0,
   Exp 200). The hard settings there come down to whether a route exists, and every shape-changing router finds
   the same ones. No router could do better there: at 2 x the exact optimum is 34.6 %, which ours reaches, and
   Shiro 2022 is 0.3 points below it (Exp 59). Under Elfar's move model the lead stays (+9.7 at 2 x, +3.2 at 3 x;
   Exps 144, 181). On the realistic walled board it narrows to +1.3 [+0.7, +2.1] at 3 x (fresh tasks +1.7), small but
   clear of zero (Exp 237). Against the closest prior objective (Elfar et al.'s, Exp 245) the gap there is +0.8 at
   3 x (+0.2 on V-hard-elfar).
2. **Soft chips with faults in large blocks.** At the same density, the lead over health-aware A* falls from +9.6
   (scattered) to +6.3 (2 x 2) and +2.7 [+1.6, +3.8] (4 x 4) on V-soft, and from +9.2 to +3.6 on V-soft-elfar
   (Exp 212). There nearly all the gain is from reading health (+23.6), which health-aware A* also does; speed and
   shape add +3.1 and +1.0 (Exp 213). Little room is left for any router: ours reaches 98 % of the on-time optimum
   there (40.9 against 41.9 %), and the optimum is only 3.7 points above health-aware A* (Exp 217).
3. **A tight deadline on the walled Elfar board.** At 1.25 x the least time, V-hard-elfar has only one headline
   setting and the lead is small: +3.3 [-0.3, +7.3] with one die (Exp 181), +3.5 [+2.0, +5.2] with five dice
   (Exp 215), so it is real but about a third of the lead at the v1.0 deadline. On 30 x 60 it is +3.7 [+1.3, +6.0]
   (Exp 200).
4. **Steps easier than modelled, walled mean-health chip.** If true step success is p^0.7 while every router plans
   with p, the lead over Shiro 2022 on V-hard is +1.1 (Exp 178), the narrowest of the wrong-model checks. It is not
   the model error: told the true model, ours is still +1.1 ahead (Exp 219).
5. **Small chips.** On 20 x 20 the lead is +4.5 [+2.9, +6.1] (V-soft) and +3.0 [+2.0, +3.9] (V-hard), against
   +9.6 and +4.0 on 30 x 30 (Exp 143). Routes are short there, and the lead grows with route length (Exps 129-131).
   Within one band of route length the walled chip gains about as much at 20 x 20 as at larger sizes; on the soft
   chip same-length tasks still gain less at 20 x 20 (+6.0 against +10.2 for T 31-60; Exp 216).
5b. **Short bioassays on small chips.** On the 30 x 30 chip in vitro and protein chips last only 2 to 5 runs, so ours
   ties health-aware A* on most chips there and the lead is not clear of zero on 10 of 32 bioassay tracks (all 30 x 30,
   or in vitro at 48 x 48 with 5 chips). On every 30 x 60 bioassay track ours is ahead on every chip (Exp 251).
5c. **The last points to the on-time optimum.** Ours is 1-2 points below the deadline-aware DP. Choosing among fixed
   routes for the deadline does not close any of it (Exp 255); only an adaptive policy does, at 5-17 times the planning
   time (Exp 238). A heuristic that re-chooses the route after each failure closes up to 62 % of it but is slower still
   than the exact DP (Exp 256).

## What no router here handles

6. **Defects the sensor misses.** With 3 % of electrodes dead but reading healthy, every router loses 6-8 points on 30 x 30
   (on 30 x 60 ours drops 48.0 to 34.3 % on the soft Elfar board). Ours keeps its lead (+6.3 to +14.3), but
   marking electrodes dead after unlikely failure runs and a per-electrode defect belief add nothing that holds
   (Exps 159, 160, 202). The room for any such method is small: a router that saw the defects would win back 3.9
   of the 7.5 points lost on the soft board and 0.5 of 5.9 on the walled one (Exp 218).
7. **A sensor that reads low, without self-calibration.** Reading 0.25 low costs ours most of its chip-life lead
   (27.1 to 19.6 % on L-elfar; Exps 146-151). Self-calibration restores it everywhere tested, so this is a limit of
   the router without the add-on, not with it.

## Limits of the evidence

7b. **The gain rests on an unmeasured link between shape and speed.** *(Numbers below are being corrected: the executors ignored the extra steps per move; log.md (91).)* Shiro et al.'s rule that a move takes the
   droplet's width or height in time steps is not measured on a chip (`realism.md`, 4). Weakening it by adding a
   fixed 2 or 6 steps to every move and reshape cuts the realistic lead from +35.2 to +19.7 and +9.0 (soft) and from
   +20.0 to +8.0 and +0.9 (walls) (Exp 291); with no link at all it is +0.4 (V-soft-unit). Ours stays first in every
   case, but how much of the lead a real chip shows depends on how strongly speed follows shape there. The reshape
   duration, the other unmeasured part, matters much less (+29 to +36 for one step to twice the v1.0 cost; Exp 290).
   With several droplets and the same weak link every router is near the ceiling at the 2 x deadline (sequential
   reshaping 92.5-98.8 %); planning in time is ahead only with six droplets, and clearly only over the published
   routers (Exp 292). Over a chip's life the lead survives the weak link under Elfar wear (+14.2 over health-aware A*,
   +44.9 over Shiro 2022, all 10 chips) but not under mean-health wear, where every router is at 98-100 % (Exp 293).
   Both parts of ours still add to that life lead (shape changes +8.5, durations +10.4), while on the fresh walled
   board with the weak link neither adds anything (+0.9 and +0.0; Exp 294).
   A tighter deadline keeps more of the lead (soft, 6 extra steps: +12.2 at 1.25 x against +9.0 at 1.5 x; walls, 2
   extra steps: +22.8 against +8.0), but with 6 extra steps the walled board stays near +1 at 1.25, 1.5 and 2 x (Exp 295).
   On the three bioassays the lead over health-aware A* falls to +1.1, +0.2 and +0.9 runs (PCR reaches the 30-run
   ceiling; Exp 296), so the bioassay gain also rests mainly on the shape-speed link.
   In the other direction, a stronger link (1 step less per move) makes the 1.5 x deadline nearly impossible for every
   planner (ours 3.0 and 1.6 % on the v1.0 headline settings), while at 2 x ours leads by +26.3 and +19.7 (Exp 297): the
   deadline at which the benchmark separates planners depends on the link too.

8. **Simulation only.** No experiment runs on a fabricated chip. The wear constants come from PCB-based DMFBs with
   2-4 mm electrodes, not MEDA microelectrodes (Elfar TCAD 2023 Sec. V.A; `realism.md`). For MEDA, Liang et al.
   (CASES 2020) cite a charge limit of about 200 actuations and project lifetimes for limits of 200 to 1,000, the same
   order as our c in [500, 800]; no measured MEDA decay curve has been found. With wear 2 and about 3 times faster
   (c x 0.5, x 0.3) the realistic chip-life lead keeps the same relative size (Exp 244).
9. **Baseline fidelity.** The published routers are our implementations on the benchmark's move model; Elfar 2023
   is retrained here, not the authors' policy. Shiro et al.'s morphing time and anchoring and Keszocze et al.'s
   shape rules are still to be checked against the papers (`baseline_fidelity.md`, `papers_needed.md`).
10. **Move-model choices.** v1.0 charges a diagonal move max(h, w) steps; Shiro et al. state h + w. With their rule
    the lead is larger everywhere (Exps 190, 193, 209), so v1.0 understates it, but the benchmark's own rule is a
    choice, not a measurement. A one-step reshape makes droplets travel by reshaping (Exp 191), so the reshape time
    needs the paper's definition. The positive health x speed interaction, part of the case for planning the three
    together, also depends on the h + w rule (negative without it; Exps 35, 197, 231-232): under h + w a health-only router's
    diagonal-heavy plans become slow (Exp 235). It holds for single routes only: over chip life on the realistic track
    it is -1.2 (Exp 236), and it is negative on all four chip-life tracks (-3.5 to -1.2, Exp 239).
11. **Several droplets.** The remaining headroom is coordination, not routing (Exp 60), and under the frontier model
    choosing the joint plan by its on-time probability adds little (+1.6, not significant; Exp 112).
    With every realism option the multi-droplet board is near the ceiling (joint planning 98.3 % on time) and joint
    planning's lead over sequential reshaping shrinks to +8.5 (from +17.8 without the diagonal rule and clusters;
    Exp 222). Both options make the tasks easier; alone, the diagonal rule widens the lead (+21.3) and clustered
    walls narrow it (+13.2) (Exp 223). With two droplets over a realistic chip's life, joint planning adds only +0.5
    [+0.0, +1.0] over running our router droplet by droplet (Exp 226), and +2.3 [+1.2, +3.7] with three (Exp 227).
    Joint planning is also slow in the tail on the realistic board: with the 120-node CBS limit one joint plan has a
    median of 0.1-0.6 s but a 90th percentile of 0.8-8.5 s and a worst case of 172-278 s (Exp 270). A 5-node limit
    caps it at 2.5-10 s (90th percentile 0.7-1.7 s) for no clear loss (-0.8 [-1.8, +0.0] and +0.0 [-0.7, +0.8];
    Exp 271), but against a MEDA cycle of about 1 s a plan can still take several cycles before the droplets move.
    With more droplets it gets worse: with the 5-node limit, four to six droplets take a median of 1.5-3.9 s and a
    worst case of 106-356 s (Exp 275). Keeping each state's steps for the whole search (Exp 276; same plans) cuts the
    worst cases to 82-272 s but not the medians. The tail is the prioritised fallback, which tries droplet orders (up to
    120 for five droplets) when CBS fails: with the 5-node limit CBS solves only 9 of 40 four-droplet tasks, and all
    eight slowest plans come from the fallback (Exp 277). Capping the fallback's searches at 5,000 expansions cuts the
    worst plans (six droplets: 152 to 6 s) but costs on-time deliveries, -1.5 with two droplets to -30.0 with six
    (Exp 278): the slow searches are what make joint planning work with many droplets.
    Conflict-based search itself adds nothing measurable: going straight to prioritised planning in space and time
    over droplet orders matches CBS joint planning on all twelve multi-droplet settings tested (every difference
    within -1.3 to +0.5, every CI spanning zero; Exps 280, 281). The method should be described that way.
    Trying droplet orders adds 0 to 5 points (more with more droplets); with one order only it still beats sequential
    reshaping by far (88.8 % against 42.5 % with six droplets; Exp 282), so most of the gain is planning in time.
    Trying only k + 1 orders (rotations and the reverse) instead of every order scores the same (within -1.3, every CI
    spanning zero) and halves the worst plans (four droplets 82 to 44 s, five 250 to 123 s; Exp 288), but the medians
    stay at 1-1.6 s. Indexing the constraint checks by rectangle (same plans; Exp 289) brings four droplets to a
    median of 0.8 s and a worst case of 14 s, and five droplets to 1.0 s and 38 s, with the k + 1 orders.
    Planning in time is not enough on its own: with Shiro et al.'s cost in the same planner the realistic board loses
    20-40 points, and with min expected cycles 36-64 (Exp 283). The gain needs both parts.
    The near-ceiling result is for 2-3 droplets: with four on the realistic board joint planning's lead over sequential
    reshaping is +24.2 [+15.8, +33.3], with five +35.0 and with six +51.2 (Exps 273, 274), so the headroom there is not
    exhausted.

## What did not turn out to be a limit

Ours is behind no published router on any single setting in 3,018 comparisons (every tier, 30 x 30 and 30 x 60, both
diagonal rules, fresh task sets, fault clusters, deadlines 1.25 to 3 x, joint planning with several droplets, and the
most realistic board on frozen and fresh task sets at four deadlines; Exps 205-220, 233, 237), and 639 of 653 "ours beats X" claims hold after Holm (Exp 177 and earlier families); the fourteen that do not are seven of the nine multi-droplet claims under a weak shape-speed link, where every router is near the ceiling (Exp 292), the small multi-droplet leads over sequential reshaping with two and three droplets at 3 T and with two droplets and a 1-bit sensor (Exps 284, 287), +0.9 over health-aware A* on the walled realistic board with a weak shape-speed link (Exp 291), and three bioassay claims with that link, where every health-reading router is near the ceiling (in-vitro over health-aware A* and over the stand-in, PCR over the stand-in; Exp 296).
On the most realistic board (30 x 60, Elfar's move model, Shiro et al.'s diagonal rule, clustered faults) the lead is
the largest found: +35.2 (soft) and +20.0 (walls) (Exp 220; +32.5 and +20.5 on fresh task sets, Exp 230), and +10.2 over a chip's life (Exp 221).
