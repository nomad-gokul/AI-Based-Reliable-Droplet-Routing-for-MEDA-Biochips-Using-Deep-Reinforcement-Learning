# Experiment 18: electrode defects that health sensing cannot see

## The gap (from the papers' own text)
- Elfar et al., IEEE TCAD 42(4), 2023, Section VI.C: "the inherent defects cannot be easily sensed", "the information about these defects is not provided to the DRL routing agent", "around 5% of electrodes suffer from inherent defects". The paper does not describe any way to handle them.
- Liang et al., IEEE TCAD 39(11), 2020 (selective sensing) choose what to sense with fixed rules and list "real-time feedback and probability models" as future work.
- Elfar et al. (DATE 2021, TCAD 2023) find manufacturing defects only by post-fabrication testing. We found no MEDA paper that finds faulty electrodes online from whether droplet moves succeed or fail.

## What we built
- `medaroute/hidden_faults.py` models a "hidden" defect as an electrode that gives no force when actuated but reads as healthy.
- A move succeeds with a probability equal to the mean health of its frontier electrodes. So one dead electrode among 3-4 only lowers the odds, and a failure does not tell us which electrode is at fault.
- Our controller keeps a probability that each electrode is defective. It updates that probability after every move, success or failure, with an exact Bayes update for each step. The planner then uses expected health, which is predicted wear x P(not defective).
- No extra sensing is needed, so the method adds no sensing wear.
- Baselines:
  - **counts**: no defect knowledge, the best realistic baseline from Exp 17.
  - **failure-count blacklist**: a common error-recovery rule.
  - **elfar**: a full health read before every job.
  - **oracle**: knows every defect.

## Results (30x30 chip, 400 jobs over the chip's life, Elfar wear model, 8-16 chips per setting)
On-time = delivered within 1.5x the shortest time. Gains are paired by chip, with 95% bootstrap intervals. Full tables are in `SUMMARY.md` and the chart is `hidden_defects.png`.

| defects | knows-all bound vs counts | blacklist vs counts | **ours vs counts** | share of gap ours closes |
|---|---|---|---|---|
| 5% in 2x2 clusters (Elfar's fault model) | +7.4 pts | +2.9 | **+6.5 (+5.0, +7.8)** | 88% |
| 10% in 2x2 clusters | +9.3 | +3.6 | **+7.3 (+5.7, +8.8)** | 78% |
| 5% clusters + sudden faults | +7.1 | +1.2 | **+5.1 (+3.8, +6.3)** | 72% |
| 5% single electrodes | +4.0 | +0.1 | **+2.3 (+1.2, +3.4)** | 58% |
| 10% single electrodes | +8.7 | +0.1 | **+3.7 (+2.0, +5.2)** | 43% |
| 5% single + sudden faults | +3.8 | -0.1 | +0.3 (-0.6, +1.2) | not significant |
| no defects (cost check) | -0.4 | -0.1 | -1.1 (-2.8, +0.5) | small, not significant cost |

- Clustered defects, which are the fault model Elfar et al. use, are where the method works best. It closes 72-88% of the gap to perfect knowledge. The common blacklist rule closes only 15-40%.
- The method's defect flags are right 70-83% of the time, against 33-58% for the blacklist.
- Reading the full health map does not help here, because hidden defects read as healthy. It is 13-28 points worse than counts, because the reads themselves wear the chip (the sensing-aware routing finding).
- The assumed defect rate matters little. On 5% single defects, assuming 1% gives 53.8% on-time and assuming 5% gives 53.5%. Assuming 20% drops it to 50.8%, which is slightly worse than counts.

## Negative results and limits (honest)
- **Single scattered defects plus sudden faults: no significant gain** over the whole life (+0.3). The method still helps early in the chip's life, at 94.0% vs 91.5% on-time in the first quarter of jobs. The gain is lost later, when wear and new faults dominate and some electrodes are wrongly flagged (about 12 of 32 flags are false).
- Late in life, wear makes every method fail (last-quarter on-time is 5-14% for all of them, including the oracle). Defect learning cannot fix that.
- Simulation only. The "dead electrode, healthy reading" model is our reading of Elfar et al.'s sentence, not a measured fault model, and their 5% figure (and the wear parameters) come from PCB-based DMFB boards, not a MEDA chip.
- **Deep RL is not what wins here.** The method is a Bayesian filter plus an exact planner. The sensing-aware routing pilot showed that routing on actuation counts is already within 1-2% of perfect wear knowledge, so a learned "which electrode to sense" policy has almost nothing left to gain on wear. The only clear headroom we found is defects that sensing cannot see, and sensing cannot locate those by definition. An honest place for deep RL would be learning *exploratory* routes that test suspected electrodes on purpose. We did not try that.

## Reproduce (cloud, about 15 minutes on 4 cores)
```
python experiments/exp18_hidden_defects.py --hidden 0.05 --cluster 2 --tasks 400 --fault 0 --chips 0 1 2 3 4 5 6 7 --tag h0.05_c2
python experiments/exp18_summary.py
python experiments/exp18_figure.py
```
