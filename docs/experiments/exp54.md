# Experiment 54: Droplet volume

[<- Experiment 53](exp53.md) · [All experiments](README.md) · [Experiment 55 ->](exp55.md)

| | |
|---|---|
| **In one line** | Droplet volume |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp54_droplet_volume.py`](../../experiments/exp54_droplet_volume.py) |
| **Library code** | [`medaroute/scoring.py`](../../medaroute/scoring.py) |
| **Results** | [`results/droplet_volume`](../../results/droplet_volume) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (17): droplet volume (Experiment 54)

New: `Track.volume` and `shapes_and_base(aspect, volume)` (start shape = the squarest h <= w shape, 3x4 for 12, so
every existing track is unchanged); frozen variants V-soft/V-hard-v6, -v20, -v24 with Elfar's 2:1 limit as in v1.0:
6 electrodes = 2x3 / 3x2, 20 = 4x5 / 5x4, 24 = 4x6 / 6x4. The four planners (the learned routers take only the
12-electrode droplet). Headline on time (medium + hard settings), tiers from each set's own results:

  | track | volume | ours | health-aware A* | Shiro 2022 | A* | lead over next best |
  |---|---|---|---|---|---|---|
  | V-soft | 6 | 50.7 % | 36.6 % | 28.6 % | 15.1 % | +14.1 [+11.4, +17.0] |
  | V-soft | 12 (frozen) | 47.1 % | 37.6 % | 32.9 % | 21.2 % | +9.6 [+7.2, +11.9] |
  | V-soft | 20 | 44.4 % | 39.7 % | 35.8 % | 24.0 % | +4.8 [+3.0, +6.7] |
  | V-soft | 24 | 43.0 % | 32.3 % | 34.6 % | 21.6 % | +8.4 [+6.4, +10.6] (vs Shiro) |
  | V-hard | 6 | 61.0 % | 40.9 % | 50.2 % | 27.1 % | +10.8 [+9.3, +12.2] (vs Shiro) |
  | V-hard | 12 (frozen) | 52.1 % | 38.2 % | 48.1 % | 31.1 % | +4.0 [+2.8, +5.2] (vs Shiro) |
  | V-hard | 20 | 43.3 % | 33.8 % | 40.3 % | 29.5 % | +3.0 [+2.1, +4.0] (vs Shiro) |
  | V-hard | 24 | 41.8 % | 28.2 % | 39.1 % | 24.3 % | +2.7 [+1.9, +3.7] (vs Shiro) |

What this says
- Our router is first at every volume, and the lead is significant everywhere. The ranking is unchanged
  (Kendall tau 1.00) except V-soft-v24, where Shiro passes health-aware A* (tau 0.67).
- On soft chips the lead follows how much the two shapes differ in speed: the long side over the short side is
  1.5 for 2x3 and 4x6 (leads +14.1 and +8.4), 1.33 for 3x4 (+9.6) and 1.25 for 4x5 (+4.8). Another sign that the
  gain comes from shape-dependent speed (Exp 35 and 46).
- On walled chips the lead shrinks as the droplet grows (+10.8, +4.0, +3.0, +2.7): a large droplet fits through
  fewer gaps in either orientation, so reshaping opens fewer routes that Shiro's reshaping router misses.

Files: `medabench/tracks.py` (volume), `medabench/tasks/V-*-v*.json`, `experiments/exp54_droplet_volume.py`,
`results/droplet_volume/`, `results/benchmark/V-*-v*/`.

## Protocol as documented in the script

`experiments/exp54_droplet_volume.py`:

```text
Experiment 54: does the leaderboard depend on droplet size? (6, 20 and 24 electrodes against the frozen 12)

The same generator with droplets of 6 (2x3, 3x2), 20 (4x5, 5x4) and 24 (4x6, 6x4) electrodes, Elfar's 2:1
aspect limit as in v1.0, for V-soft and V-hard; the four planners (the learned routers only take the
12-electrode droplet), scored with the v1.0 protocol (tiers from each set's own results).

    python experiments/exp54_droplet_volume.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp54_droplet_volume.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp54_droplet_volume.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/droplet_volume` (9 files): `SUMMARY.md`, `V-hard-v20_long.csv`, `V-hard-v24_long.csv`, `V-hard-v6_long.csv`, `V-hard_long.csv`, `V-soft-v20_long.csv`, `V-soft-v24_long.csv`, `V-soft-v6_long.csv`, `V-soft_long.csv`
