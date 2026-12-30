# Baseline fidelity (backlog R4, started 2026-12-29)

What each published router specifies against what our benchmark version does. A row marked "to check" needs the
paper itself (see `papers_needed.md`). Our versions are planners on the benchmark's move model; where the paper
solves the same objective exactly (ILP, SAT), an optimal search on the same model gives the same routes up to ties.

## The speed model (Shiro et al.), shared by every router on the benchmark

| item | Shiro et al. (as restated in their 2025 paper, PMC12385100, Section 3.1) | benchmark (`medabench/api.py: step_duration`) | match |
|---|---|---|---|
| horizontal move of an A x B droplet | "B adjacent cells are activated, and the movement takes A time steps" | width w steps (moving along x) | yes, if A is the extent along the motion |
| vertical move | "B time steps are required" | height h steps | yes, same reading |
| velocity rule | proportional to the cells adjacent in the direction of motion, inversely to volume | time = extent along the motion = volume / frontier | yes |
| diagonal move | "a combination of horizontal and vertical movements", A + B time steps | max(h, w) steps | **no**: ours is faster. With their rule our lead is larger everywhere (Exp 190), so the deviation understates it |
| reshape (morphing) | one operation; the text and its figure disagree on A or B steps | max of the new shape's sides | to check against the 2022 paper, with whether a morph keeps the droplet in place. With the v1.0 shapes a reshape already keeps the centre within half a cell (Exp 192), but at one step a reshape those half cells add up and droplets travel by reshaping (Exp 191), so a one-step morph would need a rule against it |

## Routers

| router | paper | what the paper does | our version | deviations / to check |
|---|---|---|---|---|
| keszocze2017 | Keszocze et al., ASP-DAC 2017, exact routing for MEDA | exact (SAT-based) routing, fewest steps, droplet morphing allowed | A* on the benchmark's moves, unit step cost, reshaping on, health ignored | exact on the same objective; their morphing rules (aspect ratio) to check |
| shiro2022 | Shiro et al., IEEE Access 2022 | least routing time under the shape-dependent velocity model, with morphing; their later papers solve it by ILP | A* with step cost = duration, reshaping on, health ignored | diagonal duration differs (above); solver differs but both are exact for least time |
| health-astar | the health-aware A* family (Elfar et al.) | A* with cost 1 / p (p the step's success probability), fixed shape | same | none known |
| elfar2023 | Elfar et al., TCAD 2023 | learned (DRL) router on the frontier model, 3-bit sensing | the paper's network, observation and actions (eight directions, no reshaping: the DRL paper keeps the droplet size fixed during a job, log 2026-12-30 (42)), retrained here (`medabench/learned.py`; 30 x 30 only) | on its own training chips it delivers 96.7 % of droplets, in line with the paper (log, Exp 38) |
| liang2021 | Liang, Elfar, Chakrabarty, Pajic, ICML 2021 | parameter-sharing PPO, each droplet on its own view (no health map), 8 one-electrode moves | the paper's set-up retrained here on Liang et al.'s chip distribution (`medabench/learned.py: LiangEnv`) | to check: training budget against the paper's |

Sources: PMC12385100 (Shiro et al., 2025, Section 3.1, read 2026-12-29). The 2022 paper's own text has not been
read here: Gokul can check the diagonal and morphing rows against it.
