# Prior-art check: is there already a MEDA / DMFB droplet-routing benchmark?

Date: 9 Dec 2026 (backlog item M1). Read-only research; no code changed.

**Question.** Does a MEDA (or other DMFB) *routing* benchmark suite already exist? By that we mean
frozen, versioned task sets that anyone can download, fixed metrics, several reference routers run
on the same tasks, and a results table or leaderboard. A simulator alone, or the test cases of one
paper, does not count.

## Verdict: NOT FOUND (no MEDA routing benchmark suite exists that we can find)

Nothing we found combines the parts listed above. What exists:

1. **Simulators without task sets** (Liang meda-env, Elfar's reference code, a 2026 student
   reimplementation).
2. **Classic DMFB routing benchmark suites from 2006-2009** (Suites I, II, III). They are for
   unit-cell droplets on conventional DMFBs, have no electrode wear or health model, and have no
   clear public download.
3. **Per-paper MEDA test cases (2025-2026).** Each recent MEDA routing paper uses its own instances,
   chip sizes and metrics, so their numbers cannot be compared.
4. **Benchmark suites for flow-based (continuous-flow) microfluidics** (Utah MFDA suite, CIDARLAB).
   These are a different technology, but they show that a benchmark paper is publishable in
   microfluidic design automation.

**Confidence.** About 75% that no MEDA routing benchmark suite has been published. The remaining
risk comes from: IEEE Xplore, ACM DL and Google Scholar not being searchable from the laptop (bot
walls); the FlockRoute paper (Oct 2026) not being indexed yet; and possible 2026 Tokyo Tech / Shiro
group theses that ship instance files.

## What exists, in detail

| Resource | What it is | Wear / health | Frozen task sets | Fixed metrics | Several baselines | Leaderboard |
|---|---|---|---|---|---|---|
| Liang et al. `tcliang-tw/meda-env` (ICML 2021) | PettingZoo simulator for multi-agent RL. Last commit 4 Jun 2021 | Yes (their degradation model) | No (random tasks from a seed) | No | No (only their MARL) | No |
| Elfar `melfar87/MEDA` (code for DATE 2022 / TCAD 2023) | Reference DRL code with `gen_testcases.py`, bioassay scripts. Last commit 8 Oct 2024 | Yes (tau^(n/c), b-bit sensing) | Generator only; we did not open the generator to check for fixed seeds | No | No | No |
| `codebreaker32/meda` "meda-gnn-routing" (created 23 Sep 2026, last push 5 Nov 2026) | Another BTP's tested reimplementation of Elfar TCAD 2023: Gymnasium env `MEDA-Routing-v0`, COVID-RAT/PCR bioassays, baseline and PRISM-style "formal" routers | Yes (Elfar model) | No published task sets found | No | 3 routers (DRL, baseline, formal) | No |
| Cho & Pan, TCAD 2008, Benchmark Suite I; Huang & Ho, ICCD 2009, Suite II (30 hard cases); Su et al. 2006 / Yuh et al. 2008, Suite III | Classic DMFB routing test cases (unit droplets, blockages) | No | Cases exist in the papers; no public download found | Per paper | Used across papers | No |
| UCR microfluidics group, "DMFB static simulator / benchmarks" page | Re-hosts the PCR mixing tree, in-vitro diagnostics and protein assay *synthesis* benchmarks | No | Yes, but for synthesis, not routing | No | No | No |
| FlockRoute dataset, Mendeley Data, doi:10.17632/h3gd3fhttd (Wang, Shandong Univ., 12 Oct 2026) | Active-matrix DMF routing. Contains one 14 KB `figdata.xlsx` of figure data. The paper is not indexed yet | Unknown | No (figure data only) | No | No | No |
| MEDA routing papers 2025-2026: Tokyo Tech flow-based routers (APCCAS 2025, IEICE 2026), Shiro / Hamachiyo shape-dependent velocity (ITC-CSCC 2025 x2, Biosensors 2025 x2, Applied Sciences 2026, ICEIC 2026), Dijkstra polynomial router (VLSID 2026), VGAE homogeneous routing (Eng. Res. Express 2026) | Each paper has its own instances. For example, the Applied Sciences 2026 paper reports a solve rate of 33.3% -> 85.3% "over all problem instances" of its own set | Mostly none (shape and velocity only) | Not that we found (abstracts only) | Per paper | 1-2 each | No |
| Snelgrove, Stockham, Gaillardon (Utah), benchmark suite for microfluidic design automation (par.nsf.gov/servlets/purl/10609952); CIDARLAB `Microfluidics-Benchmarks` | Benchmark suites for **flow-based** microfluidics (netlists, LFR / MINT designs) | n/a | Yes | Yes (Utah) | Yes | Partly |

## What is missing, which a MEDA routing benchmark can fill

- **Electrode wear and health as part of the task.** No suite has chips that wear down over a
  lifetime, graded health, hidden defects, or a cost for reading health (sensing).
- **Frozen, versioned tasks with checksums** for MEDA. Today each paper draws its own random
  chips, so reported numbers cannot be compared. The Elfar reimplementation above reports 94-99%
  success, and the Shiro-style papers report solve rates. These are on different chips and use
  different metrics.
- **One router interface, plus a Gymnasium env for learning agents**, so planners, ILP routers,
  DRL and MARL can run on the same tasks. Liang's env is PettingZoo (2021, unmaintained); the
  2026 reimplementation is Gymnasium but covers a single paper's model.
- **Reference baselines from different router families on one table**: shortest path, health-aware
  A*, Keszocze 2017, Shiro 2022, Liang MARL, Elfar-style PPO, and our planners.
- **Multi-droplet tracks (2/3/4+) under wear, and reshaping-allowed vs fixed-shape tracks.**
- **A leaderboard and a DOI'd release** (Zenodo).

## Safe novelty claim (wording for the paper)

> "To our knowledge, this is the first open benchmark for droplet routing on MEDA biochips. It
> provides frozen, versioned task sets with electrode wear, graded health, hidden defects and
> sensing cost; fixed metrics; one router interface with a Gymnasium environment; and reference
> results for N routers from different families (search-based, shape-aware, and DRL/MARL)."

Do **not** claim:
- "first MEDA simulator": Liang 2021 and Elfar's code came first;
- "first Gymnasium MEDA env": the 2026 reimplementation already has one;
- "first microfluidics benchmark": the Utah and CIDARLAB suites exist for flow-based chips.

Cite the classic Suites I-III as the DMFB-era precedent and say what they lack: wear, MEDA
droplet sizes and shapes, and a download.

## Novelty risk for track S (health-aware reshaping): new finding

The full text of Kundu et al., ACM TIST 2025 ("RL-based Reliable Synthesis of Bioassays on MEDA
DMFBs") has an open-access copy at `https://mediatum.ub.tum.de/doc/1838841/document.pdf` (TUM
repository; curl downloads it, the web fetcher hits a bot wall). We could not extract the body
text without a PDF tool: its fonts are glyph-encoded and poppler / pypdf are not installed. The
figure labels that could be read include **"Shape changing information: Morphing = 1,
Splitting = 2"**, next to "Routing Subproblem" and "Routing cost". So their RL state seems to
encode droplet morphing during synthesis/routing, in a reliability-aware method. This raises the
risk for our health-aware reshaping claim. **Gokul: please read Sections 3-5 of this PDF**
(it is not paywalled) and check whether morphing is chosen *because of* electrode health.

## Coverage and limits

Searched (9 Dec 2026): web search (standard and extended) for MEDA / DMFB routing benchmark,
suite, dataset, leaderboard and Gymnasium; OpenAlex for "benchmark droplet routing microfluidic"
(2018 onward, 50 hits screened) and "MEDA droplet routing" (2025 onward, all MEDA hits screened);
GitHub repository search for "MEDA biochip"; DataCite and the Mendeley API for FlockRoute.
Not covered: IEEE Xplore / ACM DL full text, Google Scholar, Scopus, Chinese-language venues;
the FlockRoute paper itself; the inside of Elfar's `gen_testcases.py`.
