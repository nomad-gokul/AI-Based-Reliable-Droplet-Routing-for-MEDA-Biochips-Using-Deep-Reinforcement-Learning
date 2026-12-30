# Experiment 49: Planning on the middle of the sensor bin

[<- Experiment 48](exp48.md) · [All experiments](README.md) · [Experiment 50 ->](exp50.md)

| | |
|---|---|
| **In one line** | Planning on the middle of the sensor bin |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp49_sensor_aware.py`](../../experiments/exp49_sensor_aware.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/seq_scoring.py`](../../medaroute/seq_scoring.py) |
| **Results** | [`results/sensor_aware`](../../results/sensor_aware) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (11): planning on the middle of the sensor bin (Experiment 49), a fix for coarse sensors

New router `hv-reshaping-mid` (medabench/routers.py): our router, but it plans on reading + 1 / 2^(b+1) for every
b-bit reading below 1 (the mean of the bin under a uniform prior) instead of the reading itself, which a sensor
rounds down. `ChipView.sensor_bits` tells a router the sensor's bits. Not a published router.

  | track, sensor | ours | ours + bin midpoint | lead of the midpoint version over health-aware A* |
  |---|---|---|---|
  | V-hard-elfar, 1 bit | 28.0 % | 31.1 % | +10.4 [+8.6, +12.3] (ours +7.3) |
  | V-hard-elfar, 2 bits | 29.6 % | 30.8 % | +9.5 (ours +8.3) |
  | V-hard-elfar, 3 bits | 30.9 % | 31.2 % | +9.3 (ours +8.9) |
  | L-elfar, 1 bit | 17.8 %, 20 jobs | 25.3 %, 98 jobs | +5.7 [+4.7, +6.5] (ours -1.8) |
  | L-elfar, 2 bits | 26.4 %, 103 | 27.4 %, 97 | +4.8 (ours +3.8) |
  | L-elfar, 3 bits | 27.1 %, 100 | 27.8 %, 103 | +4.3 (ours +3.7) |

  (on-time share; for L, jobs before the first late job; lead in pts with 95 % paired bootstrap CIs)

- The 1-bit reversal of Exp 37 came from planning on the lower edge of each reading: with one bit, every worn but
  usable electrode reads 0.5 and the expected-time cost doubles its price, so the router avoids most of the chip.
  Planning on the bin's middle removes the reversal (-1.8 -> +5.7 points; 20 -> 98 jobs before the first late one)
  and makes a 1-bit sensor almost as good as a 3-bit one (25.3 % against 27.1 % on-time jobs).
- The gain shrinks as the sensor gets finer (+0.7 pts at 3 bits on L, +0.3 on V), as it should.
- For hardware this matters: a 1-bit (good / worn) sensor is cheaper and faster to read than a 3-bit one.

Files: `medabench/api.py` (sensor_bits), `medabench/routers.py` (hv-reshaping-mid), `experiments/exp49_sensor_aware.py`,
`results/sensor_aware/`, `results/benchmark/{V-hard-elfar*,L-elfar*}/hv-reshaping-mid.*`.

### Research log, 2026-12-27 (12): the bin-midpoint estimate for health-aware A* too (Experiment 49, part 2)

`health-astar-mid`: health-aware A* (fixed shape, cost 1 / p) planning on the bin midpoint.
- L-elfar: +1.8 [+1.4, +2.3] pts over plain health-aware A* with 1 bit (74 jobs before the first late one, against
  14), +0.7 with 2 bits, +0.3 with 3 bits. V-hard-elfar: +0.9 [-0.2, +2.1] with 1 bit, not significant.
- Ours gains far more from the same estimate (+7.5 pts of on-time jobs at 1 bit on L), so the estimate matters most
  for a cost that multiplies durations by 1 / p and for a router that can steer the droplet's footprint.
- Compared fairly, both with the midpoint estimate, ours still leads with every sensor: L-elfar 25.3 % against
  21.4 % (1 bit), 27.4 % against 23.4 % (2 bits), 27.8 % against 23.8 % (3 bits); V-hard-elfar 31.1 against 21.7,
  30.8 against 21.8, 31.2 against 22.3.
- Benchmark consequence: every health-aware router submitted to a sensed-health track should state how it reads
  the sensor (lower edge or bin estimate), since that alone moves results by up to 7 points on coarse sensors.

## Protocol as documented in the script

`experiments/exp49_sensor_aware.py`:

```text
Experiment 49: a sensor-aware health estimate for coarse sensors.

Our router plans on the sensor's reading, which a b-bit sensor rounds DOWN to a multiple of 1 / 2^b.
hv-reshaping-mid plans instead on the middle of each reading's bin (reading + 1 / 2^(b+1); a reading of 1
stays 1). Compared with the plain router and health-aware A* on V-hard-elfar and L-elfar with 1, 2 and 3-bit
sensors (the tracks of Experiment 37). Does it remove the 1-bit reversal on the wearing chip?

    python experiments/exp49_sensor_aware.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp49_sensor_aware.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp49_sensor_aware.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/sensor_aware` (7 files): `L-elfar-b1_jobs.csv`, `L-elfar-b2_jobs.csv`, `L-elfar_jobs.csv`, `SUMMARY.md`, `V-hard-elfar-b1_long.csv`, `V-hard-elfar-b2_long.csv`, `V-hard-elfar_long.csv`
