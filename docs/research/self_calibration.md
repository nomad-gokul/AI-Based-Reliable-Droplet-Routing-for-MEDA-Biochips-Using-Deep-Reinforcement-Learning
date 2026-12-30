# Self-calibrating health sensing: summary of Experiments 146-165

All numbers from `docs/research/log.md`, entries 2026-12-29 (23) to (42); per-job success over 10 chips x 1,000 jobs
unless stated. "Ours" is health- and velocity-aware reshaping (`hv-reshaping`).

## Problem

Every MEDA router reads electrode health from the on-chip sensor and takes the reading as correct (novelty check,
addendum of 29 December). A sensor that reads low makes worn-but-working electrodes look dead. On L-elfar a reading
0.25 low takes ours from 27.1 % to 19.6 %, level with health-aware A* (19.2 %); 0.4 low takes it to 17.5 % (Exps
146-149). Reading high costs almost nothing.

## Method (`hv-calibrated-chip`, `medabench/routers.py`)

Plan on the reading shifted by one offset d for the whole chip. For every move attempt, store the log-likelihood of
its outcome (success or failure) under the step probability each candidate d (grid -0.5 to +0.5, step 0.05)
predicted at that moment; every 8 attempts set d to the most likely value over the last 2,000 attempts, and re-plan
from where the droplet is if d changed. No knowledge of the fault, the sensor resolution or the wear model.

## Results (chip life, L-elfar; correct sensor: ours 27.1 %)

| sensor fault | ours | ours + self-calibration | Exp |
|---|---|---|---|
| none | 27.1 % | 27.5 % (+0.4, n.s.) | 148 |
| 0.1 / 0.25 / 0.4 low | 25.6 / 19.6 / 17.5 % | 27.6 / 27.7 / 27.9 % | 148-149 |
| 0.25 high | 27.4 % | 26.8 % (-0.7) | 149 |
| per-electrode N(-0.25, 0.15) | 20.8 % | 26.8 % | 150 |
| per-electrode N(0, 0.2) | 25.7 % | 26.6 % | 150 |
| drifting to 0.4 low over the life | 25.4 % | 27.6 % | 152 |
| 1-bit sensor | 17.8 % (midpoint rule 25.3 %) | 25.6 % | 153 |
| random noise 0.05-0.2 | 26.0-27.1 % | 26.5-27.5 % (level with the midpoint rule) | 155 |
| gain 0.7 / 0.5 | 19.7 / 19.0 % | 27.6 / 26.8 % | 156 |

- Bioassays (20 chips, chip life in runs, sensor 0.25 low): PCR 10.2 -> 13.2 (unbiased 13.2), in-vitro 2.3 -> 3.0,
  protein 1.8 -> 2.0; no change with a correct sensor (Exp 151).
- Works as an add-on: health-aware A* 19.2 -> 24.0 % (0.25 low), 11.1 -> 23.1 % (gain 0.5); ours + calibration stays
  3.6-4.2 points ahead of calibrated health-aware A* under every sensor (Exps 157, 169).
- Settings: window 500-8,000 attempts and update every 2-32 attempts all within 0.5 points (Exp 158); cost within
  the timing spread (Exp 158).
- Pays from the first 100 jobs (+11 to +16 points), most in jobs 101-300 (+24 to +31) (Exp 164).
- Wear: under wear twice as fast, half as fast, deeper and shallower (tau 0.3-0.5, 0.7-0.9), with the sensor 0.25
  low, it reaches the correct-sensor level each time (+4.1 to +18.1 points, 10/10 chips, Exp 172).
- Several droplets: the same estimate under joint-on-time-fast (`joint-on-time-fast-calibrated`) restores the
  two-droplet chip life with a sensor 0.25 low (39.4 % against 39.5 % with a correct sensor; plain 33.6 %,
  Exp 171), and costs nothing with a correct sensor (39.5 % both).
- Sudden fault (correct for 150 jobs, then 0.25 low): +4.5 points over ours with the default window, +5.3 with a
  window of 500 attempts, which recovers within 50 jobs (79 % against 70 %; correct sensor 80 %) and costs nothing
  on a correct, steady or drifting sensor; 500 is the better default (Exp 173). Across 12 sensors the 500
  window is within -0.4 to +0.8 points of 2,000 and never significantly worse (Exp 174).
- On the fabricated chip's 30 x 60 shape, sensor 0.25 low: 23.5 -> 31.5 % (correct sensor 31.5 %), 10/10 chips;
  no cost with a correct sensor (Exp 185); on the bioassays there, PCR 15.1 -> 19.1 runs (correct 19.2), in-vitro
  4.0 -> 5.0, protein 2.0 -> 3.0 (Exp 188).
- Under Shiro et al.'s diagonal rule (h + w): the low sensor costs ours only 1.1 points there; calibration restores
  it (32.1 % against 32.0 % correct) (Exp 198).
- Sudden fault on the 30 x 60 chip: +5.2 (window 2,000) and +5.4 (window 500), both back to the correct-sensor
  level over the life (Exp 199).
- Realistic chip-life track (30 x 60, Elfar model, Shiro et al.'s diagonal rule), sensor 0.25 low: 35.4 to 37.5 %
  with calibration, the correct-sensor level, on 10 of 10 chips (Exp 224).
- Against a router told the true offset (+0.25): level on L-elfar-30x60-bm25 and L-elfar-real-bm25, +0.8 above it
  on L-elfar-bm25 (Exp 225). No room is left for a better estimator.
- Realistic bioassays (30 x 60, diagonal rule), sensor 0.25 low: PCR 20.3 to 21.8 runs with calibration (correct
  sensor 21.6); in-vitro and protein lose nothing to the low sensor (Exp 228).
- Sudden fault on the realistic chip-life track: costs 1.9 points; calibration recovers it (37.3 % against 37.5 %
  correct), 10 of 10 chips (Exp 229).
- Statistics: 10 of 10 "calibrated beats ours" claims on faulty-sensor tracks and 4 of 4 "ours + calibration beats
  calibrated health-aware A*" claims survive Holm (Exps 154, 169).

## Limits

- The estimate must be kept per chip: within one task there are too few moves (V tracks, 30 x 30 and 60 x 60: from
  -3.0 to +4.7 points, Exps 147, 165).
- One additive offset: it removes a mean error and a gain error, not per-electrode spread (residual about 1 point,
  Exp 150) or isolated sensor-missed defects (Exps 159-161, negative: per-electrode beliefs cost 0.7-2.1 points).
- Tested under Elfar's frontier move model only, the one model here with a sensor (the mean-health model reads
  true health). If that model is itself off, calibration absorbs part of an optimistic error (true success p^0.7:
  +1.7 points) and is neutral under a pessimistic one (p^1.5: -0.1) (Exp 175). Adding a move-model exponent to the estimate gains
  +0.9 more under the optimistic error and is safe elsewhere; under the pessimistic one even the true model plans
  0.6 points worse, so there is nothing to recover (Exp 179).
