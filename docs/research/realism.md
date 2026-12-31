# Simulator realism: where every parameter comes from (backlog P3)

Started 2026-12-23. One row per simulator parameter used by the benchmark tracks: the value, where it
sits in the code, the source, and **how the source was checked**. Status words:

- **verified**: read in the source's own text during this pass (section or line given).
- **verified (code)**: read in the source's released code (Liang et al. `meda.py`, commit `e0ba12a`).
- **cited, not re-read**: our code or notes cite the source, but the full text was not read again here.
- **ours**: a modelling choice of this repository, no published value. Must be named as such in the paper
  and, where it matters, swept.

Sources read in this pass: Elfar et al., IEEE TCAD 42(4) 2023, doi:10.1109/TCAD.2022.3194808
(author copy, NSF PAR 10462362); Elfar et al., DATE 2022 (author copy, Duke CPSL); Elfar et al.,
"Formal Synthesis of Adaptive Droplet Routing for MEDA Biochips", DATE 2021 (NSF PAR 10335275) and its
14-page journal version, IEEE TCAD 2022 (NSF PAR 10335276), below "Elfar TCAD 2022"; Shiro et al.,
Biosensors 15(8):533, 2025 (open access, MDPI); Liang et al. `meda.py` (ICML 2021 release).

## 1. Wear and health

| Parameter | Value in the benchmark | Code | Source | Status |
|---|---|---|---|---|
| Wear law (Elfar model) | D = tau^(n / c) = exp(-lam n), n = actuations | `shapes.elfar_degradation`, `sensing.TrueChip.D` | Elfar TCAD 2023 Sec. III.A, eq. (1); same in DATE 2022 | **verified** |
| tau range | U(0.5, 0.7) per electrode | `sensing.TAU`, `shapes.elfar_degradation` | Elfar TCAD 2023 Sec. V.A: "tau in [0.5, 0.7] and c in [500, 800]"; also DATE 2022 | **verified** |
| c range | U(500, 800) per electrode | same | same | **verified** |
| Fitted values on real electrodes | (tau, c) = (0.556, 822.7), (0.543, 805.5), (0.530, 788.4) for 2, 3, 4 mm electrodes, adj. R^2 > 0.94 | - | Elfar TCAD 2022 Sec. IV.A, eq. (2) (fitted to the relative EWOD force F = tau^(2n/c); health D = V/Va = tau^(n/c), eq. (3)) | **verified**; all three fits lie inside our U(0.5, 0.7) x U(500, 800) box |
| Ranges in other Elfar papers | - | - | Elfar TCAD 2022 Sec. VII.B simulates c ~ U(200, 500), tau ~ U(0.5, 0.9) (faster wear in c, slower in tau) | **verified**; the published ranges are not one set. We follow TCAD 2023 (the measured box); a v1.1 setting could use the TCAD 2022 box |
| What tau, c were measured on | - | - | Elfar TCAD 2023 Sec. V.A: **PCB-based DMFBs** with 2-4 mm electrodes (capacitance via RC charging time, EWOD force derived), *not* MEDA microelectrodes; the paper says DMFBs "utilize the same EWOD principle as MEDA" | **verified**; caveat for the paper: the wear rate is borrowed from mm-scale electrodes |
| MEDA charge limit | - | - | Liang, Zhong, Pajic, Chakrabarty, CASES 2020 (ESWEEK-TCAD): cite "the electrode can only be charged up to 200 times before it is completely degraded"; lifetimes projected for limits 200-1,000 | **verified** (full text); a cutoff, not a decay constant; same order as c in [500, 800] |
| MEDA operational cycle | - | - | Same paper: "An operational cycle requires a total of 1003.6 ms"; scan chain at 1 MHz; sensing 250 ms | **verified** (full text); planning time compared in log 2026-12-30 (25) |
| Parameters unknown to the controller | the router never sees tau, c | `sensing.Belief` | Elfar TCAD 2023 Sec. III.A: "generally unknown, although their range can be experimentally estimated" | **verified** |
| Wear law (Liang model) | health *= decay factor each time an electrode's usage counter passes the threshold, then the counter resets | `env.py` (`usage_threshold`), `liang_env.py` (unchanged `meda.py`) | Liang `meda.py` `updateHealth`: `m_usage > 50.0` | **verified (code)**. Our `env.py` triggers at `>= 50` (Liang: `> 50`, i.e. every 51 actuations): a small difference, to be named in the paper or aligned in v1.0 |
| Decay factor (Liang) | U(0.6, 1.0) on degradable electrodes | `env.py` `decay_range` | Liang `meda.py`: `rand * 0.4 + 0.6` | **verified (code)** |
| Share of degradable electrodes (Liang) | 0.3 default in `env.py`; 0.5 for worn blockage chips; track LG uses Liang's `per_degrade` 0 / 0.5 / 1.0 | `env.py`, `blockage.py` | Liang `meda.py` default `per_degrade = 0.1`; our 0.3 / 0.5 are **ours** | **verified (code)** for Liang's default; the values we use are ours |
| Sudden faults | hazard 5e-5 per charge cycle on **every** electrode (D = 0 after an exponential number of cycles) | `sensing.TrueChip` `fault_rate` | Elfar TCAD 2022 Sec. VII.C: a configurable share of electrodes is "faulty" and shows "a sudden failure at random actuation n" (D = 0); the rest only wear. Ours differs: every electrode has the same small hazard; the hazard value is **ours** | idea **verified**; form and value **ours** |
| Fault injection share (Elfar) | not used as such | - | Elfar TCAD 2023 Sec. V.B (10 % and 20 % fault injection in training) and Sec. VI.C (0 % and 10 % in the chip experiments): injected faults, "set to a low voltage", given to the agent as the health matrix | **verified** |

## 2. Hidden defects (track D)

| Parameter | Value | Code | Source | Status |
|---|---|---|---|---|
| Share of hidden defects | 0, 2, 5, 10 % (5 % is the main setting) | `hidden_faults.HiddenChip` | Elfar TCAD 2023 Sec. VI.C (same text in DATE 2022): inherent defects (coating, PCB manufacturing) "cannot be easily sensed", not given to the agent; "around 5% of electrodes" on their boards | **verified** |
| Defect behaviour | dead when actuated (health 0), read as healthy | same | Elfar: not sensed, not given to the router; *how* a defect acts on a move is not described | value **ours** (the simplest reading) |
| Clustering | single electrodes (c1) or 2x2 blocks (c2) | same | Elfar TCAD 2022 Sec. VII.A and VII.C: "uniform" and "clustered" fault-injection modes, clusters of 2x2 faulty electrodes; Sec. III.C: faulty electrodes "more likely to appear in clusters" | **verified** (for their visible faults; we use the same two modes for hidden defects) |
| Controller's prior | 5 % (swept 1 % and 20 %) | `hidden_faults.DefectRouter` | **ours**, set to the Elfar share | ours |

## 3. Move model

| Parameter | Value | Code | Source | Status |
|---|---|---|---|---|
| Move success, Liang model | mean health of the electrodes under the droplet | `env.py`, `blockage.py` | Liang `meda.py` `getMoveProb`: average of `m_health` over the droplet | **verified (code)** |
| Move success, Elfar model | mean health of the frontier set; diagonal = product of both sets | `shapes.FrontierChip`, `sensing.run_job` | Elfar TCAD 2022 Sec. V.B, Table II and worked example: p(NE) = mean of the north frontier set x mean of the east frontier set (5 and 4 electrodes, = 0.532); TCAD 2023 Sec. III.A uses the same model | **verified** |
| Health sensor | b-bit reading H = floor(2^b D) | `sensing.TrueChip.read`, `FrontierChip` | Elfar TCAD 2023 eq. (1) | **verified**: Elfar TCAD 2022 Sec. IV.B, "we use two bits in the MC design" (their cell design, Sec. III). Our b = 2 in tracks S and D matches; b = 3 (`FrontierChip` default, used by some Exp 10-16 settings) is **ours** |
| Read cost | a read charges the electrode like one actuation (omega = 1) | `sensing.TrueChip.read` | Liang et al., IEEE TCAD 2020 (selective sensing): sensing is up to 94 % of all microelectrode charging; not re-read here. omega = 1 itself is **ours** | cited, not re-read; value ours |
| Move set | 8 directions (single droplet) or 4 + wait (multi) | `env.py`, `multi.py` | Elfar TCAD 2023 Sec. III.A: single- and double-step moves in cardinal and ordinal directions; Liang `meda.py` moves | **verified**; we use single steps only (ours) |
| Reward (LG track) | +1 goal, -0.05 closer, -0.1 otherwise, -0.8 too close | `liang_env.py` | Liang `meda.py` `moveOneDroplet` | **verified (code)** |

## 4. Droplet shape and speed (reshaping settings)

| Parameter | Value | Code | Source | Status |
|---|---|---|---|---|
| Volume kept on reshape | w h = V | `shapes.shape_library` | Shiro Biosensors 2025 formula (1): w x h = Vol at every step; Keszocze ASP-DAC 2017 (cited) | **verified** (Shiro) |
| Aspect ratio <= 3 | shapes 3x4, 4x3, 2x6, 6x2 for V = 12 | same | Keszocze 2017 (cited, not re-read). Shiro 2025 has **no** aspect-ratio limit (only 1 <= w, h <= Vol). **Elfar TCAD 2022 Sec. V.B: the aspect ratio "may not go above 2/1 or below 1/2 to avoid unintentional splitting"** (guards on morph actions, example r = 3/2) | **verified**: our 2x6 and 6x2 shapes (ratio 3) break Elfar's 2:1 limit. **Realism gap**; see the open points |
| Move duration | horizontal w, vertical h, diagonal max(w, h) time steps | `shapes.py` | Shiro Biosensors 2025 formula (10). Its Sec. 3.1 says A+B for a diagonal, which contradicts formula (10); we follow formula (10) | **verified**, with the paper's own inconsistency noted |
| Reshape duration | max(w', h') of the new shape | `shapes.py` | Shiro 2025 is inconsistent: Sec. 3.1 "one unit of operation time", Fig. 3(e, f) B or A steps, formula (10) abs(w - h + 1). Our max(w', h') is **ours** (conservative) | ours; on the realistic boards the lead is +23 to +36 whether a reshape takes one step or twice max(w', h') (Exp 290, corrected in Exp 299) |
| Is the speed model measured? | - | - | Shiro 2025 attributes the speed-shape link to Li et al. (TBCAS 2017) and Joshi et al. (Sensors 2020); no measurement on a chip is reported, and it was only tested with 2-electrode droplets on a 10x10 chip | **verified**; caveat: the speed model is not experimentally calibrated, and the size of our lead depends on it (a weaker link cuts the realistic lead to +8.6 to +23.5 and a stronger one raises it; Exps 291, 297, 299, limits.md 7b) |
| Nearest speed measurements found (30 Dec) | - | - | Hamachiyo, Shiro et al., Biosensors 2025 (doi 10.3390/bios15080500) again take shape-dependent speeds (1 or 2 time units per move) from the literature and say the values "may vary depending on the device and environment"; no MEDA measurement of speed against droplet aspect was found. On a conventional EWOD chip, Nahar et al., Micromachines 2016 (doi 10.3390/mi7040071) measure the same 400 nL droplet at about 20 mm/s on 2 x 2 mm electrodes and 33-37 mm/s on 2 x 0.4 mm slender electrodes, so actuation geometry can change speed by about 1.8 x, more than the 4:3 of our 3 x 4 droplet; this is an electrode-shape effect, not droplet aspect on MEDA, so it neither calibrates nor contradicts the rule | open; limits.md 7b gives our results across 0, 2 and 6 extra steps |

## 5. Chip, tasks, deadlines

| Parameter | Value | Code | Source | Status |
|---|---|---|---|---|
| Chip sizes | 30x30 (most tracks), 30x60 (LG), 40x40 (M large) | track specs | Elfar TCAD 2023 Sec. IV.A trains on 30x30 up to 180x180; Liang 30x60 is their benchmark size (code) | **verified** (Elfar text, Liang code) |
| Deadline | ceil(1.5 T) on-time, 10 T eventual (single droplet); 2 T multi-droplet | `sensing.run_job`, Exp 24 | **ours** (benchmark choice, P1 / P1b) | ours |
| Deadline rule | `t <= ceil(s T)` on every track (decided in P2c, 23 Dec 2026) | - | **ours** | ours |

## Open points

- **Aspect ratio (new realism gap).** Elfar's limit 2:1 against splitting rules out 2x6 / 6x2 for
  volume 12; only 3x4 and 4x3 are left (no other factor pair of 12 has ratio <= 2). Options for v1.0:
  (a) keep max ratio 3 and name it as ours; (b) use max ratio 2, which for every volume leaves only
  the near-square shapes (V = 12: 3x4 and 4x3; V = 24: 4x6 and 6x4; V = 36: 6x6 alone, 4x9 is 2.25),
  so reshaping becomes a quarter-turn between two orientations. Whether our reshaping gain survives
  max ratio 2 must be measured before the paper (new backlog item S1b).
- Read Liang et al. TCAD 2020 (selective sensing) for the 94 % sensing-charge figure and whether a read
  wears an electrode like an actuation (omega).
- Keszocze et al. ASP-DAC 2017 for the aspect-ratio rule.
- Decide whether `env.py` should trigger wear at `> 50` like Liang (changes stored numbers of Exps 1-16,
  so only for v1.0 tasks, with the old rule kept as a flag).
