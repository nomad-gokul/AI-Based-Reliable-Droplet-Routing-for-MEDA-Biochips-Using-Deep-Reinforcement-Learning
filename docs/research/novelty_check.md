# Prior-art check: health-aware droplet reshaping on MEDA biochips

Date: 8 Dec 2026. Read-only research; nothing in the repository was changed.

**Question.** Has anyone already published droplet routing for MEDA (or other digital microfluidic) biochips where the planner chooses both the route and the droplet's shape using electrode health information? Our method runs A* over (position, shape) states. Step cost is duration / success probability, and success probability is the mean health of the electrodes under the droplet. Shapes are 12-cell rectangles (2x6, 3x4, 4x3, 6x2); an earlier version used 3x3, 2x4 and 4x2.

## Verdict: PARTIALLY DONE

**The idea is not completely new, and the paper's current wording overclaims.**

Elfar et al.'s formal-synthesis work (DATE 2021 and the TCAD 2022 journal version) already uses one MEDA routing model that contains both parts:

- **Health.** Each microelectrode has a health level, H = floor(2^b · τ^(n/c)). The probability that a move succeeds depends on the health of the electrodes in the droplet's frontier set.
- **Morphing.** The action set includes two morphing actions, A↑ and A↓, which "change the droplet aspect ratio." Guards keep the aspect ratio between 1/2 and 2. These actions also have frontier sets and success probabilities that depend on health.

Their strategies are synthesised from the health matrix and re-synthesised when it changes, so in principle a strategy can choose to reshape a droplet because of degradation.

What they did **not** do:

- Their evaluation (Sec. VII of the TCAD 2022 version) never mentions morphing, aspect ratio or shape change.
- They do not report whether strategies use morphing, or how much it helps.
- They do not study constant-volume shape libraries or shape-dependent speed.
- They do not compare against shape-aware routers.

Their later DRL routers (DATE 2022, TCAD 2023) state that the droplet's shape and size stay fixed during a routing job.

**Confidence.**
- **High** that Elfar's formal model contains both health and morphing. I read this in their own PDFs: the action set A = Ad ∪ Add ∪ Add′ ∪ A↓ ∪ A↑, the aspect-ratio guards, and health-dependent success probability.
- **About 80%** that no published paper makes shape an explicit, evaluated decision driven by graded electrode health, as we do. The main residual risk is two papers whose full text I could not read (see "Coverage and limits").

## Closest papers

| # | Paper | Health / degradation | Reshaping | Overlap with ours |
|---|---|---|---|---|
| 1 | Elfar, Liang, Chakrabarty, Pajic, "Formal Synthesis of Adaptive Droplet Routing for MEDA Biochips," DATE 2021, [doi:10.23919/DATE51398.2021.9474144](https://doi.org/10.23919/DATE51398.2021.9474144), [PDF](https://cpsl.pratt.duke.edu/sites/cpsl.pratt.duke.edu/files/docs/elfar_date21.pdf) | Yes. 2-bit sensed health; move success depends on the frontier set's health | **Yes, in the model.** Morphing actions a↑ and a↓ change the aspect ratio | **Highest.** Both are in one model, but morphing is never evaluated or reported |
| 2 | Same authors, journal version, IEEE TCAD 41(8):2504–2517, 2022, [doi:10.1109/TCAD.2021.3110190](https://doi.org/10.1109/TCAD.2021.3110190), [PDF](https://cpsl.pratt.duke.edu/sites/cpsl.pratt.duke.edu/files/docs/elfar_tcad21.pdf) | Yes. Strategies are synthesised from H and re-synthesised when H changes | **Yes, in the model.** A↓/A↑ with aspect ratio in [1/2, 2]. Constant area is not stated | **Highest.** Same as #1. The results section does not mention morphing |
| 3 | Elfar et al., "Adaptive Droplet Routing for MEDA Biochips via DRL," DATE 2022, [doi:10.23919/DATE54114.2022.9774737](https://doi.org/10.23919/DATE54114.2022.9774737) | Yes. Health map is part of the observation | No. "droplet size is preserved throughout a single routing job" | Health only |
| 4 | Elfar et al., "DRL-Based Approach for Efficient and Reliable Droplet Routing on MEDA Biochips," IEEE TCAD 42(4), 2023, [doi:10.1109/TCAD.2022.3194808](https://doi.org/10.1109/TCAD.2022.3194808) | Yes | No. Same fixed-size assumption | Health only |
| 5 | Liang et al., "Dynamic Adaptation Using DRL for DMFBs," ACM TODAES 29(2), 2024, [doi:10.1145/3633458](https://doi.org/10.1145/3633458) | Yes. Degradation is learned, not observed | No. 4-direction moves | Health only |
| 6 | Liang et al., "Parallel Droplet Control in MEDA Biochips using MARL," ICML 2021 | Yes | No | Health only |
| 7 | Shiro et al., "Shape-Dependent Velocity Based Droplet Routing on MEDA Biochips," IEEE Access 10, 2022, [doi:10.1109/ACCESS.2022.3223054](https://doi.org/10.1109/ACCESS.2022.3223054) | No | Yes. Speed depends on shape; minimises time | Reshaping only |
| 8 | Shiro et al., "Simultaneous Routing with Washing Droplets …," Biosensors 15(8):533, 2025, [doi:10.3390/bios15080533](https://doi.org/10.3390/bios15080533) | Binary only. "unavailable cells due to MC degradation and contamination," known in advance and treated as obstacles | Yes. Morphing is chosen in an ILP | Reshaping around **binary** blocked cells, with no graded health |
| 9 | Hamachiyo et al., "Target-Guided Droplet Routing … Droplet Splitting," Biosensors 15(8):500, 2025, [doi:10.3390/bios15080500](https://doi.org/10.3390/bios15080500) | Binary obstacles only. Degradation is mentioned as motivation | Yes. Morphing and splitting | Reshaping only |
| 10 | Hamachiyo et al., "Accelerated Droplet Routing on MEDA … Guidance and Lower-Bound Constraints," Applied Sciences 16(3):1421, 2026, [doi:10.3390/app16031421](https://doi.org/10.3390/app16031421) | Binary obstacles ("due to electrode failures") | Yes | Reshaping only. Cites degradation work as related |
| 11 | Eenhakkattu Mana, Baban, Zhang, Wang, Ma, Ho, "Optimization of Droplet Routing in Microfluidic Biochips Using Calibrated Droplet-Shape Morphing," IEEE TCAD 44(7):2683–2696, 2025, [doi:10.1109/TCAD.2024.3524475](https://doi.org/10.1109/TCAD.2024.3524475) | No. The abstract does not mention health | Yes. Morphing calibrated with simulations and experiments on MEDA and active-matrix chips; minimises time | Reshaping only. **Not cited in our paper yet** |
| 12 | Keszocze et al., "Exact Routing for MEDA DMFBs," ASP-DAC 2017; and "Harnessing the Granularity of MEDA Architectures for Optimizing Droplet Routing," ACM TODAES 2019, [doi:10.1145/3365993](https://doi.org/10.1145/3365993) | No | Yes. Reshaping inside SAT/SMT exact routing | Reshaping only |
| 13 | Kundu, Vamsi, Veman, Mahidhar, Roy, "RL-based Reliable Synthesis of Bioassays on MEDA DMFBs," ACM TIST 17(1), 2025, [doi:10.1145/3773910](https://doi.org/10.1145/3773910); conference version GLSVLSI 2023, [doi:10.1145/3583781.3590209](https://doi.org/10.1145/3583781.3590209) | Yes. Reliability against dielectric breakdown from repeated or prolonged actuation | Rectilinear **module** shapes at placement, not droplet shape during routing. The routing part (CAMR) only avoids collisions | Analogous idea at a different stage (placement). Abstract only; full text not read |
| 14 | "Online Synthesis of MEDA Biochips with Area and Reliability-Aware Module Placement …," ACM 2025, [doi:10.1145/3774890](https://doi.org/10.1145/3774890) | Yes. Placement reliability enhancer | No droplet reshaping in routing | Placement only |
| 15 | Liang, Zhong, Pajic, Chakrabarty, "Extending the Lifetime of MEDA Biochips by Selective Sensing," IEEE TCAD 2020 | Sensing cost | No | Background for our sensing-cost part |
| 16 | Flow-based MEDA routers (FCDR, APCCAS 2025; IEICE 2026); VGAE homogeneous routing (2026); "Cooperative MARL for DMFB routing," IEEE TCAD 2022, [doi:10.1109/TCAD.2022.3233019](https://doi.org/10.1109/TCAD.2022.3233019) | FCDR penalises rarely used cells, which reduces how many cells are used; it does not model health. The MARL paper is health-aware but uses no reshaping | No | None |

## Gap wording that is safe to claim

Suggested sentence for the related-work section and the contribution list:

> Elfar et al. [3] include aspect-ratio morphing actions in a stochastic-game model whose move probabilities depend on microelectrode health, so their synthesised strategies could in principle reshape a droplet; their evaluation, however, does not report whether or how morphing is used, and the later health-aware DRL routers [4]–[6] keep the droplet's shape fixed. Shape-aware routers [2], [7]–[9], [Mana 2025] minimise routing time and treat each electrode as either usable or blocked. To our knowledge, this is the first work to make droplet shape an explicit, evaluated decision for avoiding degraded electrodes under graded health, to quantify the gain over health-aware fixed-shape routing and over shape-aware routers, and to show that the gain requires both: reshaping without health information gives no improvement.

Claims we **cannot** make:

- "first to combine health-awareness and reshaping"
- "no earlier router changes a droplet's shape to avoid degraded electrodes"
- "health-aware routers keep the shape fixed" (as a blanket statement)

Elfar 2021/2022 contradicts all three.

Claims we **can** make, because they are distinct from Elfar:

- Shape is treated as a first-class decision, and its effect is measured with an ablation (reshaping alone, health alone, both together).
- A constant-volume shape library with shape-dependent speed, in the style of Shiro and Keszocze. Elfar's morph actions have no stated constant-area rule and no speed model.
- Expected-time A* that scales to the chip sizes we test, where Elfar's PRISM-style synthesis does not.
- Results under two success models: our mean-footprint model and Elfar's frontier-set model (Exps. 17–18).
- Head-to-head comparisons with reimplemented shape-aware routers.

## Required edits to the current paper (MEDA_routing_IEEE_paper_final.pdf)

1. **Contribution 2** currently says: "We found no earlier router that changes a droplet's shape in order to avoid degraded electrodes." This is not safe. Replace it with: "Formal health-aware synthesis [3] allows morphing in principle but does not evaluate it; we make shape an explicit, evaluated decision under graded health."
2. **Section II-B** currently says: "These routers keep the droplet's shape fixed during a routing job." This is wrong for [3]. Replace it with: "The DRL routers [4]–[6] keep the droplet's shape fixed during a routing job; the formal model of [3] also includes morphing actions that change the aspect ratio, but its evaluation does not report their use."
3. **Reference [3]** cites the DATE 2021 version. Add the TCAD 2022 journal version (vol. 41, no. 8, pp. 2504–2517, doi:10.1109/TCAD.2021.3110190), which has the fuller morphing definitions.
4. **Add Eenhakkattu Mana et al., TCAD 2025** to the shape-aware routers. It is the most recent high-profile morphing paper, and reviewers will expect it.
5. **Optional but useful:**
   - Cite Kundu et al. TIST 2025 as reliability-aware use of shape at the placement stage.
   - Cite Hamachiyo et al. 2026 as the latest shape-dependent router.
6. The same overclaim probably appears in the BTP reports (Updated and 25-page versions) and the slides. Check them for "no prior" / "first" wording about reshaping plus health.

## Coverage and limits

**Searched:**
- Web search (standard and extended) over many term combinations: morphing, aspect ratio, reshaping, deformation, adaptive droplet size, degradation-aware, reliability-aware, fault-tolerant, microelectrode health, charge trapping.
- OpenAlex title/abstract boolean search: droplet AND (shape/morphing/reshaping/aspect ratio) AND (degradation/health/reliability/charge trapping) AND (biochip/electrowetting/DMF), 2016 onward. Only 5 hits, none relevant.
- OpenAlex keyword search for "micro-electrode-dot-array droplet", 2018 onward. All MEDA routing hits were screened.
- Forward citations (OpenAlex) of Elfar DATE 2021, Elfar DATE 2022, Elfar TCAD 2023, Mana TCAD 2025, Shiro Access 2022 and Keszocze TODAES 2019: 46 citing works, all titles screened, abstracts of the relevant ones read.
- Semantic Scholar for the Kundu paper and Elfar TCAD 2022 citations.
- Google Patents search: nothing relevant beyond the MEDA architecture patents (US8815070, US8834695).
- PubMed Central and MDPI for the Shiro and Hamachiyo papers.

**Not fully covered:**
- IEEE Xplore and ACM DL full-text search, Google Scholar and Scopus could not be queried directly because of bot walls and rate limits. Coverage comes from OpenAlex and Semantic Scholar, which index both publishers.
- Full text of Kundu et al. TIST 2025 and Mana et al. TCAD 2025 was not read; only the abstracts. Neither abstract mentions health-driven droplet reshaping in routing.
- Elfar's PhD dissertation (Duke) was not checked. It probably repeats the TCAD 2022 model.
- Non-English literature was not checked.

Before submission, read the experiments section of Mana et al. 2025, and run one Google Scholar search from a university network for: "MEDA" morphing degradation.

## Addendum, 29 December 2026: self-calibrating health sensing (Exps 146-152)

Question: has anyone corrected a miscalibrated MEDA health sensor from the outcomes of droplet moves?

Checked (web search, standard; three query sets on MEDA health sensing, sensor error and online degradation
estimation in DMF routing; papers read where the abstract was not enough):
- Elfar, Liang, Chakrabarty, Pajic, "Formal Synthesis of Adaptive Droplet Routing for MEDA Biochips" (TCAD; the
  2-bit capacitive health sensor). Health is read by the sensor and treated as exact ("the health matrix H is
  visible to the droplet controller ... a full-information game"); no sensor error, bias or calibration.
  https://cpsl.pratt.duke.edu/sites/cpsl.pratt.duke.edu/files/docs/elfar_tcad21.pdf
- Elfar et al., "Deep Reinforcement Learning-Based Approach for Efficient and Reliable Droplet Routing on MEDA
  Biochips" (TCAD 2023). Health from the measurement unit, degradation constants estimated offline; no online
  estimate from move outcomes, no sensor error. https://par.nsf.gov/servlets/purl/10462362
- Kawakami, Shiro et al., "A Deep Reinforcement Learning Approach to Droplet Routing for Erroneous Digital
  Microfluidic Biochips" (Sensors 2023, conventional DMFB). Unknown errors are added to the state when a droplet
  moves irregularly (fault location feedback), not a calibration of health readings.
  https://www.ncbi.nlm.nih.gov/pmc/articles/PMC10649759/

Reading: no paper found that estimates a health-sensor offset from move outcomes, or that tests routers against a
biased sensor. Safe wording: "to our knowledge, prior MEDA routers take the sensed health as correct; we show that
a sensor reading low removes most of the health-aware advantage over a chip's life, and that a per-chip offset
estimated from the droplet's own move outcomes restores it." Not covered: full-text search of IEEE Xplore and ACM DL,
and Liang et al.'s DRL papers, which adapt to degradation implicitly and should be cited as the closest idea.

## Addendum, 30 December 2026: running the closest prior objective (Exp 245)

Elfar et al.'s synthesis query (DATE 2021, full text read on the authors' lab page) is "Rmin=? [ (not h) U g ]":
"minimize the number of cycles required to eventually reach a goal state ... while never encountering a hazard
state", with health-dependent success and the two morphing actions; no deadline in the query and no synthesis times
reported, on a simulated 30 x 60 chip. On the benchmark's executor a failed step leaves the droplet in place, so that
minimum is a shortest path with step cost 1 / p over position-and-shape states: the ablation corner
`abl-health-reshape`. Run as a stand-in (Dijkstra, not PRISM-games; no hazard bounds; not the authors' code), it is
behind ours on every board and chip-life track tested: +2.2 to +12.8 points on the v1.0 boards, +22 to +37 under
Shiro et al.'s diagonal rule, +32 to +38 on the realistic boards, +2.9 to +20.9 over chip life (10/10 chips each);
24 of 24 hold after Holm. What ours adds over that objective is the shape-dependent step time (cost duration / p).

So the safe wording: the closest prior model already has health and morphing, but optimises cycle count, which
ignores that a droplet's speed depends on its shape; planning expected time with both is what produces the gain, and
it is what the morphing-in-the-model papers never evaluated.

Planning time: Elfar et al.'s DRL paper (journal version of DATE 2022) reports their formal-synthesis router at "5 to
48 sec" per routing job; ours plans in 18-60 ms (Exp 238), and is exact for expected time (Exp 248).
