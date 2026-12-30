# Experiment 8: First step towards multi-droplet routing

[<- Experiment 7](exp07.md) · [All experiments](README.md) · [Experiment 9 ->](exp09.md)

| | |
|---|---|
| **Question** | Does health-awareness keep its advantage with 2-3 droplets that must stay apart? |
| **Result** | Yes, and the gap grows with blockage (3 droplets, 70 % blocked: 146-150 vs 58 delivered). Simple priority planning helps on lightly blocked chips. |
| **Type** | Positive result |
| **When** | Nov 2026 (phase: Multi-droplet) |
| **Scripts** | [`experiments/exp8_multi_droplet.py`](../../experiments/exp8_multi_droplet.py) |
| **Library code** | [`medaroute/blockage.py`](../../medaroute/blockage.py), [`medaroute/routers.py`](../../medaroute/routers.py) |
| **Results** | [`results/multi_droplet/`](../../results/multi_droplet/) |

## Set-up, results and findings

2 or 3 droplets (3×3) move on a 20×20 chip at the same time and must never touch (centres at least 4 apart, otherwise they would merge).
A droplet whose next move would come too close waits; after 3 waits it re-plans around the other droplets. A task succeeds when every droplet
has arrived ([`exp8_multi_droplet.py`](../../experiments/exp8_multi_droplet.py), 200 tasks per level). **Priority** = droplets plan one after another (longest first)
and later ones pay extra for passing close to earlier routes.

| Droplets, blocked | A\* | Health-aware A\* | Health-aware A\* + priority |
|---|:---:|:---:|:---:|
| 2 droplets, 30%, deadline met | 78 | 101 | **114** |
| 2 droplets, 70%, all delivered | 101 | **183** | 182 |
| 3 droplets, 20%, deadline met | 62 | 67 | **91** |
| 3 droplets, 70%, all delivered | 58 | 146 | **150** |

<p align="center">
  <img src="../../results/multi_droplet/multi_count_3.png" width="100%" alt="Three droplets at once vs blockage">
</p>

- Health-aware routing keeps its advantage with several droplets on the chip, and the gap grows with blockage.
- Simple priority planning helps most on lightly blocked chips, where droplets mainly get in each other's way.
- This is a baseline for joint (multi-agent) routing; the 2-droplet charts are in [`results/multi_droplet/`](../../results/multi_droplet/).

## Protocol as documented in the script

`experiments/exp8_multi_droplet.py`:

```text
Experiment 8 - First step towards multi-droplet routing.

Several 3x3 droplets move on the same chip at the same time. Two droplets must
never touch (they would merge), so their footprints must stay at least one
electrode apart: centre distance (Chebyshev) >= 4. The chip is the blockage
chip of Experiment 6 ("soft" mode): each electrode is blocked with probability
b, and a move succeeds with probability = share of good electrodes under the
droplet. A task succeeds when EVERY droplet has reached its goal.

Execution (the same for all methods): every time step each droplet that has
not arrived tries the next move of its route. A move that would bring it too
close to another droplet is not tried (the droplet waits); after 3 waits in a
row the droplet re-plans around the other droplets' current positions.

Methods:
  A*                         each droplet plans its own shortest route
  Health-aware A*            each droplet plans its own fastest route (cost 1/p)
  Health-aware A* + priority droplets plan one after another (longest task first);
                             later droplets pay extra for passing close to the
                             routes already planned, so they avoid meeting

Deadline: 1.5 x the longest droplet's shortest path; "eventually" uses 10x.

  python experiments/exp8_multi_droplet.py
Outputs go to results/multi_droplet/.
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp8_multi_droplet.py   # 8: 2 and 3 droplets at once, 20×20 chip (~5 min)
python experiments/exp8_multi_droplet.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp8_multi_droplet.py`**

| Option | Default | Type / choices | Meaning |
|---|---|---|---|
| `--levels` | `[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]` | float (nargs +) |  |
| `--droplets` | `[2, 3]` | int (nargs +) |  |
| `--n` | `200` | int | tasks per level |
| `--size` | `20` | int |  |
| `--slack` | `1.5` | float |  |
| `--out` | `os.path.join(HERE, "..", "results", "multi_droplet")` |  |  |

## Result files in the repository

- `results/multi_droplet/` (6 files): `multi_count_2.png`, `multi_count_3.png`, `multi_droplet_results.csv`, `multi_example.png`, `multi_time_2.png`, `multi_time_3.png`
