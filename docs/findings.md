# All findings, positive and negative

This page lists every finding of the project in one place, with the numbers behind it and the
experiment that produced it. Negative results are listed with the same weight as positive ones.
Each experiment page ([`experiments/`](experiments/README.md)) has the full tables, settings and
reproduction commands.

Sections 1-9 cover Experiments 1-33 (September to 23 December 2026). Section 10 covers
Experiments 34-265 (27-30 December 2026), which re-tested every claim on the frozen benchmark with
the realistic 2:1 droplet and extended it; where a later experiment changes an earlier finding,
section 10 is the current statement. Section 11 lists every known limit.

Conventions used below: *on time* = the droplet (or every droplet) arrives within the deadline,
1.5x the least possible time unless stated (2x on the multi-droplet benchmark track);
*eventually* = within 10x; *pts* = percentage points; CIs are 95 % paired bootstrap intervals.
"Health-aware A\*" (HA\*) prices each step as 1/p, the expected number of attempts.

---

## 1. Health awareness

| # | Finding | Numbers | Source |
|---|---|---|---|
| H1 | Routing on electrode health pays off, and more the more worn the chip is. | 70 % degradable electrodes: 49.2 % vs 22.8 % success (2.2x); 10 %: 100 % vs 99.4 % | [Exp 2](experiments/exp02.md) |
| H2 | Same path length, different place: HA\* plans paths of the same length as A\* and gains only by *where* it goes. | 23 moves both; expected time ~33 -> ~29 cycles | [Exp 1](experiments/exp01.md), [Exp 2](experiments/exp02.md) |
| H3 | HA\* wins at every blockage level from 10 to 90 %. | 40 % blocked: 62 % vs 31 % on time; 80 %: 82 % vs 29 % eventually; 17-27 % fewer steps on tasks both solved | [Exp 6](experiments/exp06.md) |
| H4 | With walls and no graded wear, A\* and HA\* plan identical routes: health awareness only pays when health is graded. | `hard` mode without wear | [Exp 6](experiments/exp06.md) |
| H5 | Health awareness extends chip life. | 397 vs 241 tasks before the first failure; 72 % vs 47 % of 3,000 tasks | [Exp 3](experiments/exp03.md) |
| H6 | Chip-wide mean health is a misleading lifetime metric: HA\* spreads wear, so its mean is *lower* (0.755 vs 0.79) while it has fewer dead electrodes (127 vs 144) and higher health on the electrodes it uses (0.67 vs 0.60). Lifetime is therefore reported as dead electrodes, used-electrode health and success over time. | 10 chips | [Exp 3b](experiments/exp03.md) |
| H7 | Health awareness keeps its advantage with several droplets, and the gap grows with blockage. | 3 droplets, 70 % blocked: 146-150 vs 58 delivered | [Exp 8](experiments/exp08.md) |
| H8 | In Liang et al.'s own simulator, health awareness adds clean games on wearing chips. | 2 droplets, every electrode wears: 40.2 % vs 32.0 % clean; benchmark LG at degrade 0.5: +1.1 pts [+0.6, +1.6] | [Exp 21](experiments/exp21.md), [Exp 29](experiments/exp29.md) |

## 2. Droplet reshaping

| # | Finding | Numbers | Source |
|---|---|---|---|
| S1 | Letting the planner choose the droplet's shape as well as its route gave the largest single gain of the project. | 50 % blocked: 137 vs 90 on time (+52 %); 90 % blocked: 220 vs 87 delivered (2.5x); walls at 10 %: 258 vs 71 (3.6x); 3 independent task sets and a 12x12 chip | [Exp 9](experiments/exp09.md) |
| S2 | Reshaping needs health awareness. Without health, the reshaping planner never reshapes on soft chips and equals A\*. | soft model | [Exp 9](experiments/exp09.md) |
| S3 | With a realistic droplet (constant volume, shape-dependent speed), health- and velocity-aware reshaping beats both published routers we reimplemented, at every blockage level, in both chip models, on all 3 task sets. | 40 % blocked: 125 vs 79 (Shiro 2022) vs 46 (Keszocze 2017), HA\* 92; 90 % blocked: 162 vs 17 vs 12 delivered | [Exp 10](experiments/exp10.md) |
| S4 | The lead over Shiro 2022 is small where geometry dominates. | walls: +6-12 % | [Exp 10](experiments/exp10.md) |
| S5 | The ranking holds, and the margins grow, under Elfar et al.'s published degradation model. | 30 % blocked: 140 vs 61 on time; 80 %: 120 delivered vs at most 10 | [Exp 14](experiments/exp14.md) |
| S6 | Over a chip's life, reshaping completes more tasks. | 1,000 tasks, 10 chips: 49 % vs 38 % (Shiro) vs 33 % (HA\*); Elfar wear 29.7 % vs 22.4 % vs 21.0 % | [Exp 11](experiments/exp11.md), [Exp 14](experiments/exp14.md) |
| S7 | Reshaping is the largest single factor in the sensing-aware controller too. | turning it off costs 13.6 pts of on-time jobs [11.9, 15.5] and 81 jobs of life | [Exp 17](experiments/exp17.md) |
| S8 | **Correction: about half (simple wear) to two thirds (Elfar wear) of the reshaping gain comes from thin 2x6 / 6x2 shapes**, which Elfar et al.'s 2:1 aspect-ratio rule forbids. Under 2:1 the gain is smaller but still significant. | gain over fixed-shape HA\*: +15.7 -> +8.3 pts (simple), +8.7 -> +2.9 pts (Elfar) | [Exp 26](experiments/exp26.md) |
| S9 | Under the benchmark's v1.0 rules (2:1 shapes, T_r2 deadline), the reshaping router keeps a clear lifetime lead. | track L: +10.1 pts (simple), +3.2 pts (Elfar) over fixed-shape HA\* | [Exp 29](experiments/exp29.md) |
| S10 | On published bioassays the reshaping router completes the most runs, but every router wears out the fixed module sites within a few runs. | PCR: 14.8 vs 11.8 (HA\*) runs per chip; protein ties HA\* at 2.0 | [Exp 14](experiments/exp14.md) |
| S11 | Local reshaping headroom inside Liang et al.'s simulator is small. | +0.01 to +0.03 move-success probability, ~5 % fewer tries per move | [Exp 22](experiments/exp22.md) |
| S12 | **Novelty is only partial.** Elfar et al. (DATE 2021; TCAD 2022) already have morphing actions with health-dependent success in a formal model (never evaluated). Safe claim: first to make the shape an explicit, *evaluated* decision for avoiding degraded electrodes, and to show the gain needs both health and reshaping. | - | [`research/novelty_check.md`](research/novelty_check.md) |

## 3. Several droplets

| # | Finding | Numbers | Source |
|---|---|---|---|
| M1 | Simple priority planning helps most on lightly blocked chips. | 3 droplets, 20 %: 91 vs 67 on time | [Exp 8](experiments/exp08.md) |
| M2 | The reshaping router's advantage carries over to several droplets; Shiro 2022 collapses at high blockage with several droplets (droplets waiting on bad electrodes block each other). | 2 droplets, 30 %: 102 vs 67 vs 58; 2 droplets, 80 % delivered: 191 vs 39 vs 167 | [Exp 12](experiments/exp12.md) |
| M3 | Joint planning (Conflict-Based Search in space-time, executed with an action dependency graph) is the largest multi-droplet gain. | 3 droplets: +41-65 % on-time tasks at 10-30 % blocked (20 %: 162 vs 98); 12-20 % faster | [Exp 13](experiments/exp13.md) |
| M4 | Trying every planning order in the fallback removed all failed deliveries; the joint re-planning safeguard never triggered. | up to 5 % failures before the fix | [Exp 13](experiments/exp13.md) |
| M5 | A longer deadline separates multi-droplet routers more, not less; the benchmark M track uses 2x. | 3 droplets, 40 %: 2x gives 81 / 65 / 88 / 148 on time (HA\* / Shiro / sequential / joint) | [Exp 24](experiments/exp24.md) |
| M6 | Coordination matters more as the chip gets crowded. | 4 droplets, 40 % blocked: joint 74 % vs sequential reshaping 36 % vs HA\* 27 % vs Shiro 25 % (2x) | [Exp 31](experiments/exp31.md) |
| M7 | Joint planning is slow in Python. | 5-19 s per task with 3 droplets | [Exp 13](experiments/exp13.md) |

## 4. Learning (deep RL)

| # | Finding | Numbers | Source |
|---|---|---|---|
| L1 | Plain PPO learns to route but does not beat HA\*, and the health map does not help it. | test success: PPO 0.684 / 0.662 (no health / health), A\* 0.644, HA\* 0.788 | [Exp 4](experiments/exp04.md) |
| L2 | PPO on blockage chips performs about like plain A\*. | 12x12, 40 % blocked: 0.49 vs 0.52 (A\*) vs 0.65 (HA\*) | [Exp 6](experiments/exp06.md) |
| L3 | Reward shaping, extra input channels and warm start alone changed little; the **droplet-centred view** is what made a health-aware PPO beat both PPO baselines at every level over 3 seeds. It stays below HA\*. | 40 % blocked: 187 vs 148 / 151 (PPO baselines), HA\* 194 | [Exp 7](experiments/exp07.md) |
| L4 | **For one droplet on a fixed chip, no router can beat HA\* by much.** The exact deadline-optimal router (dynamic programming over position and steps left) gains at most 4 tasks in 300; on the Exp 4 chips 0.796 vs 0.788. | - | [Exp 7b](experiments/exp07.md), [Exp 15](experiments/exp15.md) |
| L5 | Imitation of HA\* (behaviour cloning + DAgger) is what makes the health map pay off for a learned agent; PPO fine-tuning at the normal learning rate undoes most of it. | 0.740 with health vs 0.662 without (+8 pts); normal-rate PPO fine-tuning 0.746 -> 0.692 | [Exp 15](experiments/exp15.md) |
| L6 | Plain PPO stays at 0.65-0.69 whatever is changed (penalties, deadline-aware training, extra channels, curriculum). | ~10 variants | [Exp 15](experiments/exp15.md) |
| L7 | The learned agents' ranking carries over to a wearing chip. | 12x12 lifetime: 0.738 (with health) vs 0.633 (without) vs 0.782 (HA\*) | [Exp 16](experiments/exp16.md) |
| L8 | Headroom audit: execution decisions (who goes first) are worth at most +0.3 to +3 pts even for an all-knowing chooser; re-planning after every failure *hurts* (-10 to -18 pts). The only real room is choosing the joint plan for 3 droplets: +7.9 pts. | - | [Exp 19](experiments/exp19.md) |
| L9 | **Where learning wins: a learned plan critic** (MLP on 19 plan features, Monte-Carlo value learning on 264,704 simulated runs) beats the joint planner, matching a 40-runs-per-plan simulation pick at about 4,000x less decision time. | 3 droplets: 58.5 % vs 54.0 % (+4.5 pts [+3.0, +6.2]); 30 % blocked +8.6; 4 droplets 48.9 vs 45.4; 40x40 chip 64.6 vs 60.8; every seed in every set-up wins | [Exp 20](experiments/exp20.md) |
| L10 | End-to-end PPO executor for several droplets did **not** beat the planner (0/1 reward too noisy; the decisions are worth at most 1-3 pts). | - | [Exp 20](experiments/exp20.md) |
| L11 | Retraining Liang et al.'s multi-agent RL on a 16-thread laptop CPU reached only random-level success after 133k steps per seed (they report needing ~100k-200k games). No claim is made about their trained agents. | 3.5-7 % arrived | [Exp 21](experiments/exp21.md) |
| L12 | On the frozen benchmark, the best learned router (warm-started health-aware PPO) still loses to HA\* by about 2 pts, and PPO with the health map is no better than without. | track B soft12: 40.2-40.6 % vs 42.7 % | [Exp 33](experiments/exp33.md) |
| L13 | Rebuilt literature RL routers (branch `benchmark-suite`, PR #20): Elfar 2023-style DRL delivers about as many droplets as A\* but misses most 1.5x deadlines; Liang 2021-style MARL delivers every droplet in ~95 % of 2-droplet tasks up to 50 % blocked but has no health map. Both are smaller-scale CPU retrainings, not the papers' own models. | blockage-soft 40 %: elfar2023 12 / 300 on time vs hv-reshaping 132 | [Benchmark](benchmark_overview.md#9-the-medabench-package-experiments-34-265) |
| L14 | RL sample cost is itself a wear problem: PPO with 500k steps on one chip would mean ~30k actuations per electrode, against a half-life of 500-1,550 actuations under Elfar's parameters (a back-of-envelope estimate made while planning Exp 19, not the output of a script). | - | [Exp 19](experiments/exp19.md) |

## 5. Lifetime and wear

| # | Finding | Numbers | Source |
|---|---|---|---|
| W1 | **Wear anticipation (negative).** Adding a cost for electrodes likely to wear fast did not improve lifetime in any measurement; on the benchmark it is significantly worse. | Exp 11: 47 % vs 49 %; track L v1.0: -4.9 pts [-5.7, -4.1] pooled; Elfar wear -8.9 pts | [Exp 11](experiments/exp11.md), [Exp 26](experiments/exp26.md), [Exp 29](experiments/exp29.md) |
| W2 | Wear-aware A\* (charges routes for the wear they cause, estimates decay factors from health^(1/k)) matches HA\*; even the true decay factors gain under 1 pt. | 0.715 vs 0.716; true factors 0.722 | [Exp 16](experiments/exp16.md) |
| W3 | **The chip wears out where no router can avoid it**: the fixed sites. Making the sites' own electrodes wear-free recovers 57 % of the lost success, the ring around them another 27 %. The lever is moving the sites (a synthesis/scheduling decision), not routing. | usable life 1,324 -> 2,655 (r = 1) -> 3,000 (r = 2) | [Exp 16](experiments/exp16.md) |
| W4 | Dead-electrode counts do not rank routers the way success does (Elfar wear: HA\* leaves the fewest dead electrodes but has the lowest on-time share). Kept as a side metric. | 6.9 dead, 21.0 % on time | [benchmark scoring, P2b](benchmark_overview.md#7-development-steps-that-are-not-numbered-experiments) |

## 6. Health sensing

| # | Finding | Numbers | Source |
|---|---|---|---|
| R1 | **Reading the full health map costs a lot of chip life**, because each read charges the electrode. | full read every job: 26.0 % vs 44.0 % on time and 176 vs 283 jobs of life; every step: 2.8 % | [Exp 17](experiments/exp17.md) |
| R2 | **Counting actuations is almost as good as knowing the health.** Routing on counts alone (zero reads) reaches 96-100 % of perfect knowledge on the published wear model and under model mismatch; adding move outcomes closes the rest. | 43.3 % (counts) vs 44.3 % (oracle) | [Exp 17](experiments/exp17.md) |
| R3 | Counts are not enough where wear is not driven by use (dead electrodes from manufacturing, frequent sudden faults). | 87 % / 90 % of perfect knowledge | [Exp 17](experiments/exp17.md) |
| R4 | Selective reads stay within 1.8 pts of perfect knowledge in every regime at 1-6 % of the read cost, but beat the zero-read belief significantly only with dead electrodes at start (+1.5 pts). On the frozen benchmark (track S), reading health does not pay: `ours` is level with `none` and `counts`. | track S: 35.0 % vs 34.9 % vs 34.9 % | [Exp 17](experiments/exp17.md), [Exp 28](experiments/exp28.md) |
| R5 | Which electrodes are read matters little on this wear model: 20 random reads per job tie with our selection; reading the whole planned route loses 4.6 pts. | - | [Exp 17](experiments/exp17.md) |
| R6 | The full-read penalty shrinks as reads get cheaper; only near-free reads (< 0.1 of an actuation) make it harmless. | omega 0.3: -8 pts; omega 0.1: -3 pts | [Exp 17](experiments/exp17.md) |
| R7 | Design rule: keep per-electrode actuation counters and learn from move outcomes; do not read the full map, or read it rarely. | - | [Exp 17](experiments/exp17.md) |

## 7. Hidden defects

| # | Finding | Numbers | Source |
|---|---|---|---|
| D1 | Defects that read as healthy can be located from move outcomes alone (Bayesian defect belief, no extra reads). With clustered defects (Elfar's fault model) it closes 72-88 % of the gap to perfect knowledge; a failure-count blacklist closes 15-40 %. | 5 % in 2x2 clusters: +6.5 pts [+5.0, +7.8] over counts | [Exp 18](experiments/exp18.md) |
| D2 | **Single scattered defects plus sudden faults: no significant gain** over the chip's life (+0.3 [-0.6, +1.2]); it helps early (94.0 % vs 91.5 % in the first quarter) and loses it later. | - | [Exp 18](experiments/exp18.md), [Exp 25](experiments/exp25.md) |
| D3 | Reading the full health map is useless against hidden defects (they read healthy) and costs 13-28 pts through read wear. | - | [Exp 18](experiments/exp18.md) |
| D4 | The defect flags are right 70-83 % of the time (blacklist 33-58 %). The assumed defect rate matters little between 1 % and 5 %. | - | [Exp 18](experiments/exp18.md) |
| D5 | Under the v1.0 benchmark rules the defect belief gains +1.6 pts [+0.6, +2.6] with single defects (different chips and shape library from Exp 18, so not a clean before/after). | track D | [Exp 28](experiments/exp28.md) |
| D6 | Late in life, wear makes every method fail (last-quarter on-time 5-14 % for all, including the oracle). | - | [Exp 18](experiments/exp18.md) |

## 8. Benchmark design

| # | Finding | Numbers | Source |
|---|---|---|---|
| B1 | No MEDA (or DMFB) routing benchmark suite with frozen tasks, wear, defects and sensing cost was found (about 75 % confidence). The closest are Liang's meda-env (a simulator) and the classic DMFB Suites I-III (no wear, no public download). | - | [`research/benchmark_novelty.md`](research/benchmark_novelty.md) |
| B2 | Every stored result reproduces through the benchmark runner: B 54/54, M 12,800/12,800, D+S 283/283 chip runs, LG 180,000 games, R 68/68, ML 600/600, PPO 99/99. | - | [Exps 27-33](experiments/README.md) |
| B3 | Two stored results do not reproduce exactly: 7 of 396 Exp 18 chip runs diverge late in the sequence (cause open, within CIs); the Exp 11 wear-anticipation rows (cause open). | - | [Exp 25](experiments/exp25.md), [Exp 26](experiments/exp26.md) |
| B4 | The deadline of a reshaping track depends on the shape library used for the least time (+5 to +7 pts for every router when 2x6/6x2 are dropped). v1.0 fixes one deadline library (2:1, T_r2) independent of the router. | - | [Exp 26](experiments/exp26.md) |
| B5 | Deadline rule: Exp 6 already counted arrival on the last allowed step (`t <= D`); only the multi-droplet harness of Exps 12-24 used `<`. v1.0 uses `t <= ceil(sT)` everywhere; on track D this changes on-time by 1.9 pts, evenly for all routers. | - | [Exp 25](experiments/exp25.md), [Exp 27](experiments/exp27.md) |
| B6 | Past its usable life (~200 jobs) a chip is worn out and every job runs to its 10x budget; scoring jobs 401-1,000 of track D adds 86 % of the run time for 0.1 % on-time. v1.0 scores the first 400 (D), 600 (S), 1,000 (L) jobs. | - | [Exp 28](experiments/exp28.md) |
| B7 | Tiers from the *best* reference router mislabel settings: 12 of 22 "easy" settings still separate routers by >= 20 pts. Proposal (not applied): tiers from the *median* reference router, exclusion from the best one, frozen in the manifest. | - | [Exp 32](experiments/exp32.md) |
| B8 | Common random numbers make the paired CIs 1.22-1.47x narrower than unpaired ones. | - | [P2](benchmark_overview.md#7-development-steps-that-are-not-numbered-experiments) |
| B9 | The order of the two weakest multi-droplet routers depends on the deadline (HA\* vs Shiro flips between 1.5x and 2x); the top two do not. | - | [P2](benchmark_overview.md#7-development-steps-that-are-not-numbered-experiments) |

## 9. Simulator realism (limits to state in any paper)

- Simulation only. No measured MEDA chip data were used.
- The wear parameters (tau, c) were fitted by Elfar et al. on **PCB-based DMFB electrodes of 2-4 mm**, not on MEDA microelectrodes.
- Our 12-electrode shape library allows aspect ratio 3; Elfar et al. limit droplets to 2:1 (see S8).
- Shiro et al.'s speed model is not calibrated on a chip, and its own text is inconsistent about diagonal moves and morph time; our reshape cost max(w', h') is our choice.
- The read cost omega = 1, the sudden-fault hazard 5e-5, the hidden-defect behaviour ("dead when actuated, healthy when read") and all deadlines are our modelling choices.
- Our `env.py` wears an electrode at `usage >= 50`; Liang's `meda.py` at `> 50`.
- Every parameter with its source and status: [`research/realism.md`](research/realism.md).

---

## 10. Experiments 34-265 (27-30 December 2026)

Copied from [`research/findings_2026-12-27.md`](research/findings_2026-12-27.md), the consolidated
statement of this phase; the shortlist of experiments a paper would rest on is
[`research/core_evidence.md`](research/core_evidence.md), and the self-calibration results are summarised in
[`research/self_calibration.md`](research/self_calibration.md). "Ours" is health- and velocity-aware
reshaping with Elfar et al.'s 2:1 shape limit; "lead" is the headline on-time difference (medium + hard
settings, v1.0 rules) with a 95 % paired bootstrap interval.

### 10.1 Eight statements (as written for the benchmark paper)

1. Health- and velocity-aware reshaping is first against every published router on every single-droplet track (89 of
   89 with all five planners, clear of zero on all but the unit-speed check; Exp 249) and over chip life on all 30
   chip-life tracks (Exp 250); with several droplets joint planning is first on all 19 multi-droplet tracks (Exp 252), and
   reaches 98-99 % of the provable best on-time rate (96-99 % on 60 x 60 and 90 x 90 chips, 98-99 % on the fabricated chip's 30 x 60, 97-98 % under Shiro et al.'s diagonal rule, 97-98 % on the most realistic boards with 95-96 % of the headroom above the best other router, Exp 234;
   Exps 34, 56, 64, 137, 186, 194): +8.4 [+7.1, +9.6] (soft) and
   +14.5 [+13.2, +15.7] (walls) over health-aware A* with 5 dice per task. On the most realistic board the benchmark can build (30 x 60, Elfar's
   move model, Shiro et al.'s diagonal rule, 2 x 2 fault clusters) the lead is +35.2 (soft) and +20.0 (walls) (Exp 220), and +10.2 over a chip's life (Exp 221). The closest prior model
   (Elfar et al., health and morphing planned for the fewest cycles), run as a stand-in, is behind ours on every board,
   chip-life track and bioassay tested (+32 to +38 on the realistic boards, +30 to +37 with its ties broken by time, +34 to +36 for joint planning with several droplets; Exps 245-247, 254), except that a 3 T deadline
   closes the gap on walled chips.
2. The gain needs the right speed model and comes from health and speed on soft chips, from shape on walled chips
   (Exps 35, 46, 62; the same on the 30 x 60 chip, Exp 196; under Shiro et al.'s diagonal rule speed is the largest
   part, Exp 197). On the most realistic boards the three parts reinforce each other (health x speed +9.2, speed x shape
   +11.7, Exp 231; both repeat on fresh task sets, Exp 232), which is the case for planning them together; health x speed
   needs Shiro et al.'s diagonal rule, under which a health-only plan's diagonals turn slow (Exp 235). Over chip life
   speed x shape holds (+7.5) but health x speed does not (-1.2, Exp 236; negative on all four chip-life tracks, Exp 239),
   likely because there both parts save much of the same move time (a pattern over four tracks, not a test; Exp 240).
   With Shiro et al.'s own diagonal rule (h + w steps; ours charges max(h, w)) the lead is larger on every board
   and over chip life (Exp 190), and on the published bioassays at 30 x 60 ours more than doubles PCR chip life
   (21.6 runs against 10.2, Exp 193), so the simulator's rule understates it.
3. It holds across deadlines, task sets, chip sizes (20 x 20 to 90 x 90, and the fabricated chip's 30 x 60 with a
   larger lead on all four boards, over chip life and on all three bioassays, Exps 182-187; the lead is larger on the largest chip than the smallest, not step by step, Exp 143), droplet
   volumes, sensor precision, sensor noise and both wear constants (Exps 36, 37, 41, 45, 49, 54, 55, 103-104, 127-128).
   The lead grows with route length (all three parts gain, shape most on walled chips) because the others arrive
   late, not because they lose droplets (Exps 129-131). Limit: on walled mean-health chips with a deadline of 2 x or
   looser, Shiro 2022 is level with ours (Exp 132; the same on v1.0's headline measure, +0.0 to +0.3, Exp 181); under Elfar's move model ours still leads there (+10 at 3 x,
   Exp 144; +3.2 on the headline measure, Exp 181). Limit: on soft chips whose dead electrodes come in large blocks the lead narrows
   (+2.7 over health-aware A* with 4 x 4 clusters, Exp 212): there almost all of the gain is from reading
   health, which health-aware A* also does (Exp 213), and ours is at 98 % of the optimum (Exp 217). Over chip life the realistic lead repeats on ten fresh chips (+9.5, Exp 241). Over chip life it also holds when the move model itself is off, steps truly easier or harder than
   modelled (+4.6 and +2.4 over health-aware A*, Exp 175), and ours is first on the single-droplet Elfar
   boards either way (+3.6 to +9.8, Exp 176) and under the mean-health model (Exp 178; narrowest +1.1 over Shiro
   2022 on walled chips when steps are easier than modelled).
4. With several droplets the headroom is coordination, not routing (Exp 60); choosing the joint plan by its exact
   on-time probability gains +1.6 to +4.1 points on M, M-2to1, M-k4 and ML, as much as a learned critic (Exps 61, 68, 72).
5. Learned routers trail the planners where step-level control is learned (Elfar 2023, Liang 2021, PPO), and the one
   place learning helped (plan choice) is matched by a closed-form value (Exps 34, 38, 39, 72).
6. Joint planning's lead over sequential routing grows with droplets (+11 with 2-3, +33 with 4, +37 with 5) and holds
   with walls and under Elfar's move model; it delivers 99.4 % of the walled tasks known to be solvable, and a
   5-node search limit loses nothing while cutting planning time by 7-13x (Exps 86-99). On a routable-only track
   with dense walls it doubles every sequential router (+36.5, Exp 116); with a 1-bit sensor, reading it at the bin
   middle and picking the plan for the deadline gives back the whole loss against 3 bits (+10.4, Exps 113-114).
   On walled chips the lead does not shrink with a looser deadline (+38 at 5 x, Exp 133): sequential routing
   deadlocks rather than runs late. It also holds when the move model is off either way (+21.8 to +25.1 over
   sequential reshaping, Exp 180), on the fabricated chip's 30 x 60 shape (+20.5, Exp 184; +17.8 under Elfar's model, Exp 189;
   +18.5 on a fresh task set, Exp 204) under Shiro et al.'s diagonal rule (+23.8, Exp 209) and with walls in 2 x 2 clusters
   (+24.0, Exp 214).
7. Every "ours beats X" claim on the six frozen boards and both chip-life tracks survives a Holm correction, and
   ours is behind no router in any headline setting or on any chip (Exps 100-102); so do the 37 claims on the
   large-chip, long-life and 48 x 48 bioassay tracks (Exp 139), and the later ones (Exps 154, 169, 177): 481 of
   481 in all. Setting by setting, easy and stress levels included, ours is behind no published router in 3,018
   comparisons (30 x 30 and 30 x 60 boards, Shiro et al.'s rule, fresh task sets, 2 x 2 fault clusters, deadlines 1.25
   to 3 T, and joint planning against sequential routing with several droplets, and the most realistic board on frozen and fresh task sets at four deadlines; Exps 205-220, 233, 237).
8. A miscalibrated health sensor that reads low costs ours most of its chip-life lead (reading 0.25 low: 27.1 to
   19.6 % on L-elfar); estimating one offset per chip from the droplet's own move outcomes restores it at every
   offset from -0.4 to +0.25, with per-electrode spread, and on the published bioassays, at no cost with a correct
   sensor (Exps 146-151); it also follows a sensor that drifts over the chip's life (Exp 152) and, with a 1-bit sensor, matches the
   bin-midpoint rule without being told the resolution (Exp 153); it also corrects a wrong sensor gain (Exp 156),
   and works as an add-on for health-aware A* as well, with ours still ahead (Exp 157), and for the joint
   planner of several droplets (Exp 171). It recovers from a sudden sensor fault, fastest with a 500-attempt
   window, which is safe on 12 sensors (Exps 173-174), and is as good as a router told the true offset (Exp 225).
   Candidate second method contribution.

### 10.2 Main claim and how far it holds

| Question | Result | Experiment |
|---|---|---|
| Against every published router | Ours first on all single-droplet tracks; joint planning first with several droplets | 34 |
| Effect of the 2:1 shape limit | Lead over health-aware A* 13.6 -> 9.6 pts (soft), 26.2 -> 13.9 (walls) | 34 |
| Why it shrinks on walls | At 10 % walls, 2x6 shapes make 78 % of tasks routable, 2:1 shapes 40 %, a fixed shape 26 % | 44 |
| Where the gain comes from | Soft chips: health +15.8, speed +8.3, shape +2.3, speed x shape +2.3; walls: shape +9.6 is largest | 35 |
| Does it rest on the speed model | Soft chips: yes (unit speed: +0.4, n.s.); walls: no (+9.7 with unit speed) | 46 |
| Other deadlines | Ours first at 1.25x-3x; at 1.25x Shiro 2022 beats health-aware A* on soft chips | 36 |
| Other task sets | Same ranking on two fresh task sets (Kendall tau 1.00); lead 7.4-9.6 (soft), 4.0-5.4 (walls) | 41 |
| Other chip sizes | Ours first at 20, 30, 45 wide; lead grows with size (soft +4.5, +9.6, +10.7) | 45 |
| Sensor precision | Lead holds from 2 bits; with 1 bit on a wearing chip it reverses (-1.8 [-3.0, -0.8]) | 37 |
| DP with a 1-bit sensor | DP + midpoint +12.5 on walled chips (best); on wearing chips the DP alone turns -1.8 into +4.7, ours + midpoint stays best (+5.7) | 80 |
| Fix for coarse sensors | Planning on the middle of each sensor bin: 1-bit lead -1.8 -> +5.7 [+4.7, +6.5]; 1 bit almost as good as 3 bits | 49 |
| By blockage level | Peaks at 20-40 % blocked (soft), 4-8 % walls; on dense walls Shiro 2022 catches up | 48 |
| Several droplets, 2:1 | Joint planning +10.5 over sequential reshaping (+11.4 with 3:1) | 34 (M-2to1) |
| Bioassays | Ours first, small lead (PCR +1.1 to +1.5 at 1.5x-3x); the track is limited by chip wear | 34, 47 |
| Lifetime | Ours +9.8 pts of on-time jobs (simple wear), +3.7 (Elfar wear); +31.9 / +17.9 jobs before first failure | 34 |

### 10.3 Learning-based routers

| Question | Result | Experiment |
|---|---|---|
| Rebuilt Elfar 2023 (DRL) on the benchmark | 4-7 % headline against 22-38 % for health-aware A* | 34 |
| On its own training chips | Delivers 96.7 % (A* 85.7 %), as the paper reports, but only 13.3 % on time (health-aware A* 37.0 %, ours 42.0 %) | 38 |
| With a time-aware reward | No better (12.3 % on its own chips; 3.5-5.3 % headline): negative result | 38 |
| Rebuilt Liang 2021 (MARL) | 4.0 % headline on M, never merges, 31.1 % eventual in the stress tier | 34 |
| Liang 2021 + a health map | Worse, not better: 0.2 % headline on M (plain rebuild 4.0 %), routes 2.6x slower than joint planning, although it succeeds in 83 % of episodes on its own chips | 39 |
| Learned plan critic (Exp 20) | +3.5 to +3.8 pts over joint planning on all 3 seeds, equal to 40 simulations per plan, 0.1 ms | 42 |
| Decision time | Planners 0.5-9 ms per task; the DRL router 13-87 ms | 43 |

Reading (revised by Exp 72): learning does not pay when it replaces the planner step by step; for choosing among joint
plans the learned critic is matched by the exact on-time value (+4.1 against +3.5 to +3.8), with no training.

### 10.4 Changes to earlier findings

| Earlier finding | Current statement | Experiments |
|---|---|---|
| S8: reshaping gain shrinks under the 2:1 shape limit | confirmed on the benchmark: lead over health-aware A* 13.6 -> 9.6 pts (soft), 26.2 -> 13.9 (walls); ours is still first on every single-droplet track | 34, 44, 249 |
| S12: novelty only partial (Elfar et al.'s formal model has morphing with health) | Elfar et al.'s objective (fewest expected cycles, with morphing) was run as a stand-in for the closest prior method: behind ours on all 20 boards and 4 chip-life tracks (+32 to +38 on the realistic boards); fewest cycles is not least time | 245-247, 254, 261-265 |
| L9: the learned plan critic beats joint planning | the exact on-time value of each candidate plan matches it with no training (+4.1 vs +3.5 to +3.8) | 42, 61, 72 |
| L13: rebuilt literature RL routers | Elfar 2023 rebuild delivers 96.7 % on its own chips (as the paper reports) but only 13.3 % on time; a time-aware reward does not help; Liang 2021 with a health map is worse | 34, 38, 39 |
| W1: wear anticipation is negative | a usage-spreading penalty also does not help | 67 |
| R1-R7: health sensing | new method: per-chip self-calibration of a biased sensor from move outcomes, restoring the lead at every offset tested | 146-174, 224-229 |
| D2: defect belief has no clear gain with single defects | per-electrode and per-chip defect beliefs and failure-driven marking all add nothing that holds; little room for any router | 159-161, 202, 218 |
| M3: joint planning is the largest multi-droplet gain | first on all 19 multi-droplet tracks; lead grows with droplets (+11 with 2-3, +33 with 4, +37 with 5); a 5-node CBS limit loses nothing and is 7-13x faster | 86-99, 252 |
| L4: single-droplet router close to optimal | ours at 96-99 % of the exact on-time optimum on every chip size and board; its plan is the exact minimum expected time over adaptive policies | 56, 137, 186, 194, 234, 248 |

## 11. Every known limit

The full list, with numbers, is [`research/limits.md`](research/limits.md). In short: no headroom on
walled mean-health chips at loose deadlines (Shiro 2022 level with ours, and both at the optimum);
narrower lead on soft chips with large fault clusters; small lead at very tight deadlines on the
walled Elfar board; smaller lead on small chips and short bioassays; the last 1-2 points to the
on-time optimum need an adaptive policy that is 5-17x slower; defects the sensor misses cost every
router alike; a low-reading sensor needs self-calibration; simulation only, with wear constants
from PCB DMFBs; our versions of the published routers (baseline fidelity,
[`research/baseline_fidelity.md`](research/baseline_fidelity.md)); move-model choices (diagonal
rule, reshape time); with several droplets the remaining headroom is coordination.
