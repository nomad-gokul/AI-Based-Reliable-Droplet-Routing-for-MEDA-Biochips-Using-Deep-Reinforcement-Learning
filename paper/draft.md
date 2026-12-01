# Health- and Velocity-Aware Droplet Reshaping for Reliable Routing on Degrading MEDA Biochips

*Draft, November 2026.* Kashika Puri, Gokul Kumar, Mohammed Eshaan. Supervisor: Dr. Ankur Gupta,
Department of Computer Science and Engineering, Netaji Subhas University of Technology (NSUT), New Delhi.

All numbers in this draft come from the scripts and CSV files in this repository; each result names its experiment.

---

## Abstract

Micro-electrode-dot-array (MEDA) biochips move droplets by actuating groups of microelectrodes. The electrodes
degrade with use through charge trapping, so moves fail more often on worn parts of the chip, and bioassays miss their
time limits. Two lines of prior work address different parts of this problem. Shape-aware MEDA routers exploit
the fact that a MEDA droplet can change its aspect ratio and that its speed depends on its shape, but they ignore
electrode health. Health-aware routers, including reinforcement-learning ones, avoid degraded electrodes, but they keep the
droplet's shape fixed. We combine the two: a router that chooses the droplet's route *and* its shape to minimise the
**expected** routing time, where each step costs its shape-dependent duration divided by its health-dependent success
probability. The droplet keeps its volume (12 electrodes as 3×4, 4×3, 2×6 or 6×2), its speed follows the published
shape-dependent velocity model, and its success probability follows the published frontier-set degradation model.
We reimplement two published MEDA routers (Keszocze et al., ASP-DAC 2017; Shiro et al., IEEE Access 2022) inside the same simulator.
Our router beats both at every blockage level from 10% to 90%, on three independent task sets. For example, at
40% blocked electrodes it meets the deadline on 125 of 300 tasks against 79 and 46, and at 90% blocked it delivers
162 against 17 and 12. Over a chip's life it completes 29–33% more tasks than the shape-dependent-speed router, under both degradation models. It also completes the most runs of the published in-vitro and PCR benchmark bioassays.
We extend it to several droplets with conflict-based search in space and time, executed through an action dependency graph.
With three droplets this meets the deadline on 41–65% more tasks than planning the droplets one after another.
We also report what did not work. A learned (PPO) router cannot do much better than health-aware A\*, because on a static
chip an exact dynamic program bounds every single-droplet router to within 4 tasks in 300 of health-aware A\*. A
wear-anticipating cost did not extend chip lifetime.

## 1. Introduction

Digital microfluidic biochips run laboratory protocols on droplets of picolitre to nanolitre volume. A MEDA biochip
replaces the large electrodes of a conventional digital microfluidic biochip with a dense array of microelectrodes. Each
microelectrode has its own control and sensing circuit [Keszocze 2017; Li 2017], so the chip can sense where a droplet is,
measure the health of each microelectrode, and form droplets of different sizes and shapes.

Microelectrodes degrade: repeated charging traps charge in the dielectric, the electrowetting force drops, and a droplet over
degraded electrodes moves with lower probability. Elfar et al. monitored electrode degradation on PCB-based digital microfluidic chips and modelled the health of an
electrode after *n* actuations as *D = τ^(n/c)*, with τ ∈ [0.5, 0.7] and c ∈ [500, 800] [Elfar TCAD 2023]. A move succeeds with a
probability given by the health of the electrodes that pull the droplet (the *frontier set*) [Elfar DATE 2021].

Prior MEDA routers address either the droplet's shape or the electrodes' health:

* **Shape-aware routing.** Keszocze et al. [ASP-DAC 2017] give an exact router with diagonal moves and a library of droplet aspect
  ratios, minimising the number of steps. Shiro et al. [IEEE Access 2022] and follow-ups [Biosensors 2025] model a droplet's speed as
  depending on its shape, and route to minimise time. None of them models electrode degradation.
* **Health-aware routing.** Elfar et al. synthesise adaptive routes with formal methods [DATE 2021] and deep reinforcement learning
  [DATE 2022; TCAD 2023], and Liang et al. use multi-agent RL [ICML 2021]. These assume the droplet keeps its size and shape during a
  routing job.

**Gap.** We found no router that changes the droplet's shape *in order to avoid degraded electrodes*. A thin droplet can pass between
blocked electrodes where a square one cannot, and its leading edge, which determines how reliably it moves, covers different
electrodes. Combining the two is not a matter of adding features: speed and reliability trade off. A 2×6 droplet moves broadside
in 2 time steps but lengthwise in 6, and a reshape itself takes time.

**Contributions.**

1. A health- and velocity-aware reshaping router: an exact (A\*) planner over droplet position *and* shape, whose step cost is the
   expected time *duration / p*. It uses the published shape library, edge-move rule, shape-dependent speed and frontier-set
   reliability models (Section 3).
2. A comparison on identical chips and tasks with faithful reimplementations of two published MEDA routers. Each is solved exactly for
   its own cost model, so the baselines get their best possible result (Section 5.1). The comparison is repeated under the published
   degradation model (Section 5.2), on a wearing chip (Section 5.3), and on published bioassay benchmarks (Section 5.5).
3. Joint routing of several shape-changing droplets with conflict-based search in space and time, executed through an action dependency
   graph so that the plan's order survives random move failures (Section 5.4).
4. Two negative results with explanations. An exact optimality bound shows why a learned single-droplet router cannot beat health-aware
   A\* by much on a static chip, and a wear-anticipating cost did not extend chip lifetime (Section 6).

## 2. Related work

**MEDA routing.** Li et al. introduced droplet-size-aware synthesis for MEDA with diagonal moves and shape morphing [Li 2017]. Keszocze et
al. formulated exact MEDA routing as a sequence of SMT problems, with droplets as rectangles whose corners move at most one cell per step,
a library of allowed aspect ratios, and a fluidic spacing constraint between droplets [ASP-DAC 2017]. Shiro et al. and Hamachiyo et al.
model a droplet's speed as proportional to the number of electrodes on its leading edge and inversely proportional to its volume, and
route to minimise time, including with splitting and washing droplets [IEEE Access 2022; Biosensors 2025].

**Reliability.** Microelectrode degradation by charge trapping is a central reliability problem for MEDA, since sensing also
charges the electrodes [Liang TCAD 2020]. Wear-levelling synthesis spreads actuations over the array [Zhong TCAD 2020], selective sensing reduces
them [Liang TCAD 2020], and adaptive routing uses real-time health feedback [Elfar 2021, 2022, 2023]. A recent RL synthesis method plans
reliability-aware placement and collision-free routing for droplets of different sizes [ACM TODAES 2025]. We could not access its full
text, so we do not claim it ignores shape changes during routing. Its abstract targets placement and chip area rather than health-aware reshaping.

**Multi-agent path finding.** Conflict-based search [Sharon et al., AIJ 2015] is optimal for agents on a graph. Action dependency graphs
[Hönig et al., RA-L 2019] execute such plans robustly when agents are delayed. We adapt both to droplets that change shape, keep a
spacing, and move with stochastic, health-dependent delays.

## 3. Model

**Chip.** A W×H array of microelectrodes. Each electrode has a health *D* ∈ [0, 1]. In blockage experiments an electrode is good (*D* = 1)
or blocked (*D* = 0), with blockage fraction *b* from 10% to 90%. In the **hard** variant blocked electrodes are walls and good ones are
partly worn.

**Droplet.** A rectangle of 12 electrodes: 3×4, 4×3, 2×6 or 6×2. The volume is conserved and the aspect ratio is at most 3, following
Keszocze et al.'s shape library. In one step every edge of the rectangle moves by at most one electrode [Keszocze 2017, constraint (1)],
so a step is a move in one of eight directions or a reshape, possibly with a one-cell shift.

**Speed.** A horizontal move of a *w*×*h* droplet takes *w* time steps, a vertical one *h*, a diagonal one max(*w*, *h*) [Shiro 2022;
Biosensors 2025, formula 10]. A reshape takes max(*w′*, *h′*) of the new shape. This is our conservative choice: the published morph-time
formula is ambiguous, and charging reshapes more works against our method.

**Reliability.** We use two models. (a) *Mean model*: a move succeeds with probability equal to the mean health under the droplet.
(b) *Frontier model* [Elfar 2021, 2022]: a move succeeds with probability equal to the mean health of its frontier set, the column (or row)
of electrodes the droplet moves onto. A diagonal move needs both frontier sets. A reshape uses the electrodes the new footprint adds.
In the frontier model the router sees health through a 3-bit sensor, and electrodes degrade as *D = τ^(n/c)*, where *n* counts the time
steps an electrode was actuated to pull the droplet. A failed attempt costs its full duration and is retried.

## 4. Method

**Single droplet.** A\* over states (position, shape). The cost of a step is its expected time *d / p*: duration *d* from the speed
model, success probability *p* from the sensed health. The heuristic is Chebyshev distance × the smallest possible move duration, which
is admissible. The published routers are the same search with different step costs: Keszocze et al. minimise steps (cost 1); Shiro et
al. minimise time (cost *d*). Health-aware A\* keeps the shape fixed with cost 1/*p*.

**Several droplets.** Droplets must keep at least one free electrode between them, the fluidic constraint of Keszocze et al. *Sequential*
planning routes them one after another, longest first. Later droplets pay extra near earlier routes, and during execution a droplet waits when its next step
would come too close, then re-plans around the others. *Joint* planning runs conflict-based search in space and time. Time in the plan is
the expected time of each step, ⌈*d* / *p*⌉. A conflict is two droplets too close at overlapping times. After 120 search nodes it falls back
to prioritised space-time planning, trying every droplet order. The plan is executed with an action dependency graph: a droplet starts a step only
after every step that another droplet makes earlier in the plan, at a conflicting place, has finished. This keeps the plan's order under
random failures.

## 5. Results

### 5.1 Against published routers (mean model)

30×30 chips, 300 tasks per blockage level, 3 independent task sets (Experiment 10). Deadline: 1.5× the least possible time on that
chip, the same for every router. Tasks meeting the deadline / delivered eventually (budget 10×), mean of the three task sets:

| Blocked | A\* | Health-aware A\* | Keszocze 2017 | Shiro 2022 | **Ours** |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 20% | 189 / 300 | 240 / 300 | 189 / 300 | 265 / 300 | **283** / 300 |
| 30% | 111 / 300 | 166 / 300 | 111 / 300 | 179 / 300 | **226** / 300 |
| 40% | 46 / 300 | 92 / 300 | 46 / 300 | 79 / 300 | **125** / 300 |
| 50% | 19 / 299 | 36 / 300 | 19 / 299 | 31 / 299 | **50** / 300 |
| 80% | 0 / 131 | 1 / 278 | 0 / 131 | 0 / 129 | **1 / 294** |
| 90% | 0 / 12 | 0 / 104 | 0 / 12 | 0 / 17 | **0 / 162** |

Our router is best at every level on every task set, and fastest on the tasks all routers solved (74.8 vs 83.6 time steps for Shiro et al.
at 40%). With blocked electrodes as walls the margin over Shiro et al. is smaller, 6–12%, because there geometry decides more than health.
On soft chips Keszocze et al.'s fewest-steps router never reshapes and equals A\*.

### 5.2 Under the published degradation model

The same comparison under the frontier-set model with a 3-bit health sensor (Experiment 10, `--model elfar`). Tasks meeting the
deadline / delivered eventually, mean of three task sets of 300:

| Blocked | A\* | Health-aware A\* | Keszocze 2017 | Shiro 2022 | **Ours** |
|:---:|:---:|:---:|:---:|:---:|:---:|
| 10% | 156 / 294 | 270 / 300 | 156 / 294 | 258 / 298 | **294 / 300** |
| 20% | 42 / 264 | 176 / 300 | 42 / 264 | 146 / 281 | **243 / 300** |
| 30% | 11 / 186 | 77 / 300 | 11 / 186 | 61 / 234 | **140 / 300** |
| 40% | 2 / 106 | 27 / 300 | 2 / 106 | 19 / 164 | **43 / 300** |
| 60% | 0 / 8 | 0 / 276 | 0 / 8 | 1 / 34 | **1 / 297** |
| 80% | 0 / 0 | 0 / 10 | 0 / 0 | 0 / 0 | **0 / 120** |

With walls and partly worn good electrodes it meets the deadline on 146 vs 85 tasks (Shiro et al.) at 2% blocked, and 81 vs 53 at 10%.
The ranking is unchanged and the margins are larger than under the mean model. Under the frontier model a droplet's reliability depends on
the electrodes ahead of it, so choosing a shape whose leading edge lies on healthy electrodes pays off directly.

### 5.3 Chip lifetime

10 fresh 30×30 chips, 1,000 back-to-back tasks between 6 fixed sites (Experiment 11).

| Router | Tasks meeting the deadline | Tasks before first failure |
|---|:---:|:---:|
| Health-aware A\* (fixed shape) | 33% | 26 |
| Velocity-aware routing [Shiro 2022] | 38% | 71 |
| **Ours** | **49%** | 92 |
| Ours + wear anticipation | 47% | 95 |

Under the published degradation model (D = τ^(n/c), Elfar et al.'s estimated parameters, frontier-set moves, 3-bit sensor), on 10 further
chips: our router meets the deadline on **29.7%** of 1,000 tasks, against 22.4% for Shiro et al. and 21.0% for health-aware A\*. Its first
failure comes at task 105 on average, against 85 and 38. Wear anticipation was again worse (26.8%, better on 0 of 10 chips).

### 5.4 Several droplets

200 tasks per level on 30×30 chips (Experiments 12, 13). Tasks meeting the deadline:

| Droplets, blocked | Health-aware A\* | Shiro 2022 | Ours, sequential | **Ours, joint** |
|---|:---:|:---:|:---:|:---:|
| 2, 10% | 152 | 163 | 171 | **197** |
| 2, 30% | 58 | 67 | 102 | **122** |
| 3, 10% | 109 | 130 | 134 | **189** |
| 3, 20% | 69 | 83 | 98 | **162** |
| 3, 30% | 48 | 52 | 66 | **103** |

Joint planning also routes 12–20% faster with three droplets, and delivers every droplet on all tasks up to 70% blocked. Its cost is
planning time: 5–19 s per 3-droplet task in Python.

### 5.5 Published bioassays

We ran the multiplexed in-vitro diagnostics (4 samples × 4 reagents; 80 operations, 64 droplet transports), protein (118 operations,
107 transports) and PCR (16 operations, 14 transports) benchmark assays of the UCR MFSimStatic suite (Experiment 14). Each ran repeatedly on the same 24×24
chip under the published degradation model, 5 chips per assay. A run succeeds if it finishes within 1.5× its ideal time. Reservoirs,
mixers and detectors have a fixed layout and the operations run in graph order, one transport at a time, identically for every router.

| Successful runs per chip (mean of 5 chips) | A\* | Health-aware A\* | Keszocze 2017 | Shiro 2022 | **Ours** |
|---|:---:|:---:|:---:|:---:|:---:|
| In-vitro (of 60 runs) | 2.0 | 2.8 | 2.0 | 2.8 | **3.6** |
| Protein (of 60 runs) | 1.0 | **2.0** | 1.0 | 1.0 | **2.0** |
| PCR (of 150 runs) | 7.2 | 11.8 | 7.2 | 11.0 | **14.8** |

Our router completes the most runs on every assay: 25–29% more than the best other router on in-vitro and PCR, and it ties health-aware A\* on
protein. The absolute numbers are small. Under the published wear rates (c = 500–800 actuations), the large assays wear out the electrodes at
the fixed module sites within a few runs for every router, because every transport converges on the same few sites. Moving the modules
between runs would be the obvious remedy, and is outside the scope of routing.

### 5.6 Learned routers and an optimality bound

PPO agents trained on blocked chips (12×12, 3×3 droplet) improved once the observation was centred on the droplet and included the
health-aware cost-to-go map, with a warm start from health-aware A\*. The improved agent beats PPO with and without the health map at every
blockage level over 3 seeds (e.g. 187 vs 148 and 151 tasks at 40% blocked), but stays below health-aware A\* (194). An exact dynamic
program that maximises the probability of meeting the deadline beats health-aware A\* by at most 4 tasks in 300 on the same tasks (e.g. 125
vs 121 at 50%). On a static chip, health-aware A\* is therefore near-optimal for one droplet, and a learned router can only pay off where
the problem goes beyond a static single-droplet one: several droplets, wear during routing, or richer actions such as reshaping.

## 6. Negative results and limitations

* **Wear anticipation did not help.** Estimating each electrode's decay from sensed health and the controller's own actuation count, and
  penalising fragile electrodes, did not extend chip life (47% vs 49% of tasks, better on 3 of 10 chips; under the published model 26.8% vs
  29.7%, better on 0 of 10). With fixed reservoir and module
  sites, traffic has little freedom, and reacting to sensed health already moves it off worn electrodes.
* **Learned routers** did not beat the planner (Section 5.6).
* **Model simplifications.** The reshape duration is our choice, a partial diagonal move counts as a failure, mixing does not change droplet
  volume in the bioassay simulation, and the bioassay layout and schedule are ours (the original benchmark placements are not public).
  The published routers are re-solved exactly with A\* rather than with their SMT or ILP formulations; for one droplet this gives the same
  optimum. We did not reproduce their original benchmark numbers.
* **Simulation only.** All results come from simulation with published models. A hardware check on a MEDA prototype is the necessary next step.

## 7. Conclusion

Changing a droplet's shape to avoid degraded electrodes is a simple idea that prior MEDA routers have not used. Planned exactly with
expected time as the cost, it beats published shape-aware routers at every blockage level. Its advantage carries over to a wearing chip, to several
droplets (most of all when they are planned jointly), and to published bioassays. The main open questions are a physically validated
reshape model and faster joint planning.

## References

Checked on 1 December 2026 against the publishers' or authors' own records (IEEE/DATE/PMLR/MDPI/Elsevier pages, university
repositories and author PDFs). Items marked *(unverified)* could not be confirmed from a reachable source.

* O. Keszocze, Z. Li, A. Grimmer, R. Wille, K. Chakrabarty, R. Drechsler, "Exact routing for micro-electrode-dot-array digital microfluidic biochips," *Proc. 22nd ASP-DAC*, pp. 708–713, 2017, doi:10.1109/ASPDAC.2017.7858407.
* C. Shiro, H. Nishikawa, X. Kong, H. Tomiyama, S. Yamashita, S. Roy, "Shape-dependent velocity based droplet routing on MEDA biochips," *IEEE Access*, 2022. *(Volume, pages and the DOI 10.1109/ACCESS.2022.3223054 unverified: IEEE Xplore was not reachable.)*
* C. Shiro, H. Nishikawa, X. Kong, H. Tomiyama, S. Yamashita, "Simultaneous routing with washing droplets based on shape-dependent velocity model in MEDA biochips," *Biosensors*, 15(8):533, 2025, doi:10.3390/bios15080533.
* Y. Hamachiyo, C. Shiro, H. Nishikawa, H. Tomiyama, S. Yamashita, "Target-guided droplet routing on MEDA biochips considering shape-dependent velocity models and droplet splitting," *Biosensors*, 15(8):500, 2025, doi:10.3390/bios15080500.
* Z. Li, K. Y.-T. Lai, P.-H. Yu, K. Chakrabarty, T.-Y. Ho, C.-Y. Lee, "Droplet size-aware high-level synthesis for micro-electrode-dot-array digital microfluidic biochips," *IEEE Trans. Biomedical Circuits and Systems*, 11:612–626, 2017, doi:10.1109/TBCAS.2017.2653808.
* M. Elfar, T.-C. Liang, K. Chakrabarty, M. Pajic, "Formal synthesis of adaptive droplet routing for MEDA biochips," *Proc. DATE*, pp. 324–329, 2021, doi:10.23919/DATE51398.2021.9474144.
* M. Elfar, T.-C. Liang, K. Chakrabarty, M. Pajic, "Adaptive droplet routing for MEDA biochips via deep reinforcement learning," *Proc. DATE*, pp. 640–645, 2022, doi:10.23919/DATE54114.2022.9774737.
* M. Elfar, Y.-C. Chang, H. H.-Y. Ku, T.-C. Liang, K. Chakrabarty, M. Pajic, "Deep reinforcement learning-based approach for efficient and reliable droplet routing on MEDA biochips," *IEEE Trans. CAD*, 42(4):1212–1222, 2023, doi:10.1109/TCAD.2022.3194808.
* T.-C. Liang, J. Zhou, Y.-S. Chan, T.-Y. Ho, K. Chakrabarty, C.-Y. Lee, "Parallel droplet control in MEDA biochips using multi-agent reinforcement learning," *Proc. 38th ICML*, PMLR vol. 139, pp. 6588–6599, 2021.
* T.-C. Liang, Z. Zhong, M. Pajic, K. Chakrabarty, "Extending the lifetime of MEDA biochips by selective sensing on microelectrodes," *IEEE Trans. CAD*, 39(11):3531–3543, 2020, doi:10.1109/TCAD.2020.3012746.
* Z. Zhong, T.-C. Liang, K. Chakrabarty, "Enhancing the reliability of MEDA biochips using IJTAG and wear leveling," *IEEE Trans. CAD*, doi:10.1109/TCAD.2020.3032629 (early access 2020). *(Final volume, issue and pages unverified.)*
* "Reinforcement learning-based reliable synthesis of bioassays on MEDA digital microfluidic biochips," *ACM Trans. Design Automation of Electronic Systems (TODAES)*, doi:10.1145/3773910. *(Title and DOI confirmed by the ACM listing; authors, year, volume and full text unverified: the ACM page and the author PDF were not reachable.)*
* G. Sharon, R. Stern, A. Felner, N. R. Sturtevant, "Conflict-based search for optimal multi-agent pathfinding," *Artificial Intelligence*, 219:40–66, 2015, doi:10.1016/j.artint.2014.11.006.
* W. Hönig, S. Kiesel, A. Tinka, J. W. Durham, N. Ayanian, "Persistent and robust execution of MAPF schedules in warehouses," *IEEE Robotics and Automation Letters*, 4(2):1125–1131, 2019. *(DOI not found.)*
* UCR Digital Microfluidic Static Synthesis Simulator (MFSimStatic) benchmark assays (PCR mixing tree, multiplexed in-vitro diagnostics, protein assay), https://microfluidics.cs.ucr.edu/dmfb_static_simulator/benchmarks, source at github.com/UCRMicrofluidics/MFSimStatic.
