# Experiment 55: A noisy health sensor

[<- Experiment 54](exp54.md) · [All experiments](README.md) · [Experiment 56 ->](exp56.md)

| | |
|---|---|
| **In one line** | A noisy health sensor |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp55_sensor_noise.py`](../../experiments/exp55_sensor_noise.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py), [`medaroute/seq_scoring.py`](../../medaroute/seq_scoring.py) |
| **Results** | [`results/sensor_noise/SUMMARY.md`](../../results/sensor_noise/SUMMARY.md), [`results/sensor_noise`](../../results/sensor_noise) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (19): a noisy health sensor (Experiment 55)

New: `FrontierChip(noise=sigma, noise_seed)`: the sensor reads health plus N(0, sigma) per electrode, fresh at
every reading (each refresh on the lifetime track), clipped to [0, 1], then rounded down to the 3 bits of v1.0.
`Track.noise`; frozen variants V-hard-elfar-n05 / n10 / n20 and L-elfar-n05 / n10 / n20 (sigma 0.05, 0.1, 0.2).
Default noise 0 leaves every existing track and fingerprint unchanged.

  | router | V-hard-elfar: none / 0.05 / 0.1 / 0.2 | L-elfar on time: none / 0.05 / 0.1 / 0.2 |
  |---|---|---|
  | ours + bin-midpoint estimate | 31.2 / 30.9 / 30.7 / 29.2 % | 27.8 / 27.8 / 27.5 / 26.3 % |
  | ours | 30.9 / 30.4 / 30.2 / 27.9 % | 27.1 / 27.1 / 26.6 / 26.0 % |
  | health-aware A* | 21.9 / 22.1 / 21.5 / 20.3 % | 23.4 / 23.8 / 23.4 / 22.4 % |
  | Shiro 2022 (ignores health) | 19.5 % at every sigma | 21.7 % at every sigma |
  | Elfar 2023 (rebuilt) | 4.2 / 3.6 / 3.8 / 4.4 % | 9.0 / 8.9 / 9.1 / 8.8 % |
  | lead of ours over health-aware A* | +8.9 / +8.3 / +8.7 / +7.6 pts | +3.7 / +3.3 / +3.2 / +3.6 pts |
All leads significant (95 % CIs in `results/sensor_noise/SUMMARY.md`).

What this says
- The ranking and the lead survive sensor noise up to sigma 0.2 (a fifth of the health range): ours loses
  3 points on walled chips at sigma 0.2 and 1 point on wearing chips; health-aware A* loses about as much, so
  the lead stays at 7.6-8.9 (walls) and 3.2-3.7 (wear).
- The bin-midpoint estimate (Exp 49) keeps helping under noise (+1.3 pts at sigma 0.2 on walled chips).
- Routers that ignore health (A*, Shiro) are unaffected by construction, and still trail.

Files: `medaroute/shapes.py` (FrontierChip noise), `medabench/tracks.py`, `medabench/tasks/*-n*.json`,
`experiments/exp55_sensor_noise.py`, `results/sensor_noise/`, `results/benchmark/*-n*/`.

## Protocol as documented in the script

`experiments/exp55_sensor_noise.py`:

```text
Experiment 55: is the ranking robust to a noisy health sensor?

Elfar et al.'s frontier move model, with the 3-bit sensor of v1.0 reading health plus Gaussian noise
(sigma 0.05, 0.1, 0.2, fresh noise at every reading, clipped to [0, 1], then rounded down to 3 bits),
on V-hard-elfar and L-elfar. Routers as in Experiment 49 plus A*, Shiro 2022 and the rebuilt Elfar 2023.
Single-task tracks use the frozen tiers of V-hard-elfar (Exp 34); lifetime tracks are scored per chip.

    python experiments/exp55_sensor_noise.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp55_sensor_noise.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp55_sensor_noise.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/sensor_noise` (9 files): `L-elfar-n05_jobs.csv`, `L-elfar-n10_jobs.csv`, `L-elfar-n20_jobs.csv`, `L-elfar_jobs.csv`, `SUMMARY.md`, `V-hard-elfar-n05_long.csv`, `V-hard-elfar-n10_long.csv`, `V-hard-elfar-n20_long.csv`, `V-hard-elfar_long.csv`
