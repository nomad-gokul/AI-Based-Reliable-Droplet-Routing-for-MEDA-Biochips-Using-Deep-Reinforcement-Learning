# Experiment 17: Sensing-aware routing: do routers need a health map?

[<- Experiment 16](exp16.md) · [All experiments](README.md) · [Experiment 18 ->](exp18.md)

| | |
|---|---|
| **Question** | Health reads charge electrodes (up to 94 % of actuations in Liang et al. TCAD 2020). Does reading the full health map pay for the wear it causes? |
| **Result** | Reading the whole map every job loses 18 pts of on-time jobs and 107 jobs of life. Routing on actuation counts alone (zero reads) reaches 96-100 % of perfect knowledge. Selective reads stay within 1.8 pts of perfect knowledge at 1-6 % of the read cost, but beat a zero-read belief only when there are dead electrodes at start. |
| **Type** | Positive and negative results |
| **When** | 1 Dec 2026 (phase: Sensing) |
| **Scripts** | [`experiments/exp17_sensing_lifetime.py`](../../experiments/exp17_sensing_lifetime.py), [`experiments/run_sensing_all.py`](../../experiments/run_sensing_all.py), [`experiments/exp17_summary.py`](../../experiments/exp17_summary.py), [`experiments/exp17_figures.py`](../../experiments/exp17_figures.py) |
| **Library code** | [`medaroute/sensing.py`](../../medaroute/sensing.py), [`medaroute/fastplan.py`](../../medaroute/fastplan.py) |
| **Results** | [`results/sensing/`](../../results/sensing/), [`docs/sensing_findings.md`](../../docs/sensing_findings.md) |

## Set-up, results and findings

_From [`docs/sensing_findings.md`](../../docs/sensing_findings.md)._

### 1. The gap

Degradation-aware droplet routers for MEDA biochips read the health of **every**
microelectrode, either before each routing job (Elfar et al., DATE 2021) or at every
routing step (Elfar et al., DATE 2022; IEEE TCAD 42(4), 2023). These papers treat the read
as free. It is not: reading an electrode charges and discharges it. Liang et al. (IEEE TCAD
39(11), 2020) report that sensing makes up **up to 94% of all microelectrode actuations** in
their MEDA bioassays (actuations, i.e. charge events, not measured wear), and they extend
chip lifetime by switching sensing off where it is not needed. Elfar et al. also note that
the wear parameters are "generally unknown" and "not directly observable".

So two lines of published work point in opposite directions. Health-aware routing needs a
full health map, and lifetime-aware sensing wants to read as little as possible. We found no
paper that decides *where and when* to read health during routing, or that estimates each
electrode's wear rate online.

### 2. What we built

* **A wear model with costly reads.** Electrode health is D = τ^(n/c), with τ ∈ [0.5, 0.7] and
  c ∈ [500, 800]. Elfar et al. fitted these values on PCB-based DMFBs, not on MEDA chips. A
  move succeeds with the mean health of its frontier set, and a b-bit sensor reads
  ⌊2^b·D⌋ (b = 2). Electrodes can also fail suddenly. Each actuation cycle adds 1 to n, and each
  health read adds ω (ω = 1 by default, with a sweep from 0 to 1).
* **A belief about every electrode** (`medaroute/sensing.py`). The controller knows every
  count n, because it issues all actuations and reads. It does not know τ, c, or which
  electrodes have failed. Per electrode it keeps a distribution over 24 equal-probability
  wear-rate bins (λ = −ln τ / c) plus a "failed" state. The belief is updated in three ways:
  as cycles accumulate (the fault hazard), from health reads (the likelihood of the quantised
  reading), and from **whether each move succeeded** (an assumed-density update on the
  move's frontier electrodes, which costs no reads).
* **Selective reads.** Before a job, plan on the belief, then read only the electrodes where
  |∂(expected route time)/∂D| × (belief std) > η, then re-plan. Repeat this up to 3 times.
  After 2 failed attempts on the same step, read that step's frontier.
* **Planner.** The health- and shape-aware expected-time router from Experiments 9 to 11
  (route and droplet shape, cost = duration / success probability). It is now an exact
  Dijkstra over a prebuilt state graph (`medaroute/fastplan.py`), about 20× faster than before
  and checked to give identical costs.

### 3. Set-up

* 30×30 chip, 12-electrode droplet (3×4, 4×3, 2×6, 6×2), 6 fixed reservoir/module sites.
  600 jobs per chip life. Deadline = 1.5× the least possible time on a fresh chip.
* 10 independent chips per condition. Every method sees the same chip, jobs and random
  move outcomes. Statistics are paired over chips: mean difference, a 95% bootstrap
  confidence interval, and the Wilcoxon signed-rank p-value. With 10 chips the smallest
  possible p is 0.002.
* Methods: perfect knowledge (a bound that can't be built), health-unaware (fixed shape,
  least time), counts only (0 reads), counts + move outcomes (0 reads), full read every
  step, full read every job, full read every 25 jobs, selective reads (ours), and the
  ablations below.

### 4. Findings

#### Finding 1: reading the whole health map costs a lot of chip life

Published wear model (10 chips; full read every step on 3 chips, because it is very slow):

| Method | Jobs meeting deadline | Usable life (jobs)¹ | Health reads per job |
|---|---:|---:|---:|
| Perfect knowledge (bound) | 44.3% | 282 | 0 |
| Counts only | 43.3% | 278 | 0 |
| Counts + move outcomes | 44.4% | 292 | 0 |
| Full read every step (Elfar et al. 2022/2023 setting) | 2.8% | 50 | 103,954 |
| Full read every job (Elfar et al. 2021 setting) | 26.0% | 176 | 900 |
| Full read every 25 jobs | 43.4% | 278 | 36 |
| **Selective reads (ours)** | **44.0%** | **283** | **21** |
| Ours without droplet reshaping | 30.4% | 202 | 25 |
| Health-unaware, fixed shape | 20.8% | 143 | 0 |

¹ Jobs until the share of on-time jobs over the last 50 first drops below 50%.

Reading every electrode before each job loses 18 points of on-time jobs compared with ours
(95% CI +16.3 to +19.9, p = 0.002) and 107 jobs of usable life. On a 60×60 chip (3 chips)
the loss grows, because a full read costs 3,600 reads: 39% against 89%. Ours needs only 8
reads per job there. The loss shrinks as reads get cheaper. With a read costing 0.3 of an
actuation cycle, the full read still loses 8 points (p = 0.002). At 0.1 of a cycle it loses
3 points (p = 0.002), and only free reads make it harmless (`read_cost.png`).

#### Finding 2: the health map is worth very little, because the controller already counts

Routing on the actuation counts alone, with zero reads, reaches 96–100% of perfect knowledge
on the published wear model. It does the same with the other published parameter range, when
the true wear curve has a different shape from the one assumed (k = 2 and k = 0.5), and when
the initial health is unknown (`regimes.png`). Adding the outcome of every move, still with
zero reads, closes the rest of the gap. The counts are informative because wear is driven by
use: the electrodes a router would use are the ones it has used before, and it knows exactly
how much.

Counts are not enough where wear is *not* driven by use. With 5% of electrodes dead from
manufacturing, counts-only reaches 87% of perfect knowledge. With 6× more sudden faults it
reaches 90%.

#### Finding 3: selective reads stay close to perfect knowledge in every case, at 1–6% of the cost

Jobs meeting the deadline (10 chips each). In brackets: ours minus that method, 95% CI;
\* marks p < 0.05.

| Condition | Perfect knowledge | Counts only | Counts + outcomes | Full read / job | Full read / 25 jobs | **Ours** (reads/job) |
|---|---:|---:|---:|---:|---:|---:|
| Published wear (PCB) | 44.3 | 43.3 | 44.4 | 26.0 | 43.4 | **44.0** (21) |
| Published wear (sim. range) | 33.6 | 32.4 | 32.8 | 19.4 | 32.7 [+0.8*] | **33.5** (40) |
| 5% dead at start | 36.4 | 31.5 [+4.6*] | 34.6 [+1.5*] | 21.7 | 35.5 | **36.1** (31) |
| 6× sudden faults | 34.4 [−0.9*] | 31.0 [+2.4*] | 32.5 | 20.0 | 33.0 | **33.5** (56) |
| Wrong wear curve, k = 2 | 72.9 [−1.8*] | 69.8 [+1.4*] | 70.8 | 43.5 | 70.2 [+0.9*] | **71.2** (10) |
| Wrong wear curve, k = 0.5 | 16.8 | 16.2 | 16.0 | 9.4 | 15.9 | **16.5** (44) |
| Unknown initial health | 27.1 | 26.3 | 26.5 | 16.5 | 26.2 | **26.1** (43) |
| Unknown initial + 5% dead | 20.9 [−1.1*] | 17.9 [+2.0*] | 19.9 | 13.3 | 20.2 | **19.8** (59) |

Ours is never more than 1.8 points below perfect knowledge. It beats the full read every
job everywhere (p = 0.002), by 7 to 28 points. It is significantly better than counts only
in 4 of 8 conditions, which are the ones with faults or a wrong model. Against the
**zero-read belief (counts + outcomes)** it is significantly better only with dead
electrodes at start (+1.5 points). Against a full read every 25 jobs it is tied or slightly
better, and uses fewer reads in 3 of 8 conditions.

#### Finding 4: the reads must be chosen well, but the gain over choosing them at random is small

On the published wear model, reading the whole planned route (109 reads/job) loses 4.6
points against ours (p = 0.002), because those reads wear exactly the electrodes the droplet
needs. Reading 20 random electrodes per job ties with ours (43.9% vs 44.0%). The sensitivity
threshold η barely matters between 0.1 and 2 (43.6–44.6%, 20–37 reads/job). A full read
every 50 jobs (18 reads/job) also ties. **Honest reading:** on this wear model, the benefit
of our method comes from the belief and from *not* reading. Which electrodes it reads
matters only where there are faults the counts can't predict.

#### Finding 5: droplet reshaping is the largest single factor

Turning reshaping off costs 13.6 points of on-time jobs (CI +11.9 to +15.5, p = 0.002) and
81 jobs of usable life. That is more than any sensing decision except reading the whole map.

### 5. What this means

* **Design rule for MEDA controllers:** keep per-electrode actuation counters and learn from
  move outcomes. Do not read the full health map. If health is read at all, read a few
  electrodes chosen by their effect on the route, or read the full map rarely. This
  supports Liang et al.'s selective-sensing hardware: switching most sensing off costs
  routing almost nothing.
* **Correction to prior work's assumption:** routers that consume a full health map every
  job or step (Elfar et al. 2021–2023) pay for it in chip life. In our model that cost
  outweighs everything the map buys, unless a read costs less than about a tenth of an
  actuation.

### 6. Limits (to state plainly)

* Simulation only. The read cost ω is the key unknown. ω = 1 follows Liang et al.'s counting
  of sensing as charge events, but nobody has measured how much a health read wears an
  electrode compared with an actuation. We therefore report the whole range 0–1.
* The wear parameters were fitted on PCB-based DMFBs, not MEDA chips. The reservoir layout,
  job mix and deadline rule are ours.
* Full read every step was run on 3 chips and the 60×60 chip on 3 chips, so the p-values
  there cannot go below 0.25. The effects are very large, though.
* Single droplet at a time. Several droplets and real bioassays are the natural next step.
* Deep RL is not part of this result. The belief is a Bayesian filter and the planner is
  exact.

## Protocol as documented in the script

`experiments/exp17_sensing_lifetime.py`:

```text
Experiment 17 - Sensing-aware routing over a chip's life.

Every method routes the same sequence of jobs between fixed sites (reservoirs /
mixers) on the same fresh chip, whose electrodes wear by actuation AND by health
reads (Liang et al., IEEE TCAD 2020). Methods differ only in which electrodes they
read and when (see medaroute/sensing.py):

  oracle      knows the true health, reads nothing (upper bound, not realisable)
  blind       ignores health, least-time fixed-shape routing (Shiro et al. 2022 style)
  none        belief from move outcomes only, reads nothing
  full_step   reads the whole array before every step (Elfar et al., TCAD 2023)
  full_job    reads the whole array before every job (Elfar et al., DATE 2021)
  periodic    reads the whole array every 25 jobs
  ours        reads only electrodes whose reading can change the route
  ablations   ours_noreshape, ours_nooutcome, route_all (reads every frontier
              electrode of the planned route), random (20 random reads per job)

  python experiments/exp17_sensing_lifetime.py --chips 0 1 2 --tasks 1500
  python experiments/exp17_sensing_lifetime.py --summary
Outputs: results/sensing/<tag>/
```

`experiments/run_sensing_all.py`:

```text
Runs every configuration of Experiment 17 (sensing-aware routing) in parallel,
then writes the summary and figures. Finished runs are skipped, so it can be
stopped and restarted at any time.

  python experiments/run_sensing_all.py              # everything (10 chips)
  python experiments/run_sensing_all.py --chips 3    # quick version
  python experiments/run_sensing_all.py --workers 6
```

`experiments/exp17_summary.py`:

```text
Summary of Experiment 17 runs: per regime and method, mean over chips of
  * met     share of jobs that met their deadline
  * life    usable life: jobs until the rolling share of deadline-met jobs
            (window 50) first drops below 50%
  * reads   electrode health reads per job
with paired statistics against `--ref` (default: ours): mean difference with a
95% bootstrap CI over chips, and the Wilcoxon signed-rank p-value.

  python experiments/exp17_summary.py                 # every regime in results/sensing
  python experiments/exp17_summary.py --tags dev       # selected regimes
```

`experiments/exp17_figures.py`:

```text
Figures for Experiment 17 (sensing-aware routing). Writes results/sensing/*.png.
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp17_sensing_lifetime.py --chips 0 1 2 --tasks 1500
python experiments/exp17_sensing_lifetime.py --summary
python experiments/run_sensing_all.py              # everything (10 chips)
python experiments/run_sensing_all.py --chips 3    # quick version
python experiments/run_sensing_all.py --workers 6
python experiments/exp17_summary.py                 # every regime in results/sensing
python experiments/exp17_summary.py --tags dev       # selected regimes
python experiments/exp17_figures.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp17_sensing_lifetime.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--size` | `30` | int |  |
| `--ports` | `6` | int |  |
| `--tasks` | `1500` | int |  |
| `--chips` | `list(range(20))` | int (nargs +) |  |
| `--policies` | `list(POLICIES)` | (nargs +) |  |
| `--omega` | `1.0` | float | charge cycles per health read |
| `--bits` | `2` | int | health sensor resolution (Elfar DATE 2021: 2) |
| `--fault` | `5e-5` | float | sudden-fault hazard per charge cycle |
| `--params` | `"pcb"` | ["pcb", "sim"] | pcb: tau 0.5-0.7, c 500-800 (Elfar et al. TCAD 2023, measured);                      "sim: tau 0.5-0.9, c 200-500 (Elfar et al. DATE 2021 simulations) |
| `--defects` | `0.0` | float | fraction of dead electrodes at start, 2x2 clusters |
| `--k` | `1.0` | float | true wear D = exp(-(lam n)^k); the controller assumes k = 1 (k != 1: model mismatch) |
| `--a_min` | `1.0` | float | initial health of each electrode ~ U(a_min, 1), unknown to the controller |
| `--period` | `25` | int |  |
| `--eta` | `0.5` | float | read threshold (time steps) |
| `--slack` | `1.5` | float |  |
| `--tag` | `None` |  |  |
| `--summary` | `flag` |  |  |

**`run_sensing_all.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--chips` | `10` | int |  |
| `--tasks` | `600` | int |  |
| `--workers` | `max(1, (os.cpu_count() or 2) - 1)` | int |  |

**`exp17_summary.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--tags` |  | (nargs *) |  |
| `--ref` | `"ours"` |  |  |
| `--window` | `50` | int |  |
| `--out` | `os.path.join(ROOT, "SUMMARY.md")` |  |  |

**`exp17_figures.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/sensing/` (863 files): `SUMMARY.md`, `base/` (115 files), `base_eta0.1/` (12 files), `base_eta0.25/` (12 files), `base_eta1/` (12 files), `base_eta2/` (12 files), `base_period10/` (12 files), `base_period100/` (12 files), `base_period5/` (12 files), `base_period50/` (12 files), `defects5/` (72 files), `faults_high/` (72 files), `init_health/` (72 files), `init_health_defects/` (72 files), `mismatch_k05/` (72 files), `mismatch_k2/` (72 files), `omega0/` (42 files), `omega0.1/` (42 files), `omega0.3/` (42 files), `over_life.png`, `read_cost.png`, `reads_vs_success.png`, `regimes.png`, `sim_params/` (72 files), `size60/` (17 files)
