# Experiment 67: Spreading actuations on wearing chips

[<- Experiment 66](exp66.md) · [All experiments](README.md) · [Experiment 68 ->](exp68.md)

| | |
|---|---|
| **In one line** | Spreading actuations on wearing chips |
| **Type** | Negative result |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp67_usage_spreading.py`](../../experiments/exp67_usage_spreading.py) |
| **Library code** | [`medaroute/seq_scoring.py`](../../medaroute/seq_scoring.py) |
| **Results** | [`results/usage_spreading`](../../results/usage_spreading) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (33): spreading actuations on wearing chips (Experiment 67, negative)

`hv-wear-<lambda>` and `hv-wear-rel-<lambda>` (`medabench/routers.py`): our router with step cost
x (1 + lambda x the router's own mean actuation time under the footprint / scale); scale = 50 steps, or the most-used
electrode's usage (relative, penalty at most lambda). The router counts its own actuations per chip.
  | track | router | on time | jobs before the first late job | lead over health-aware A* |
  |---|---|---|---|---|
  | L-simple | ours | 48.7 % | 105 | +9.8 [+8.9, +10.8] |
  | L-simple | spreading, lambda 0.25 / 1 / 4 | 40.0 / 38.4 / 37.7 % | 87 / 60 / 34 | +1.1 / -0.4 / -1.2 |
  | L-simple | relative spreading, lambda 0.25 / 1 | 48.5 / 47.0 % | 92 / 95 | +9.6 / +8.1 |
  | L-elfar | ours | 27.1 % | 100 | +3.7 [+2.8, +4.5] |
  | L-elfar | spreading, lambda 0.25 / 1 / 4 | 26.0 / 25.8 / 25.6 % | 82 / 52 / 20 | +2.5 / +2.3 / +2.1 |
  | L-elfar | relative spreading, lambda 0.25 / 1 | 27.1 / 27.2 % | 104 / 108 | +3.6 / +3.7 |

What this says
- Spreading wear does not help on either wear model. The unbounded penalty grows with the chip's age and sends
  droplets on long detours (up to -11 points on simple wear); bounded, it changes nothing measurable (within
  0.2 points on L-elfar, -0.2 to -1.7 on L-simple).
- Together with Exp 11's wear anticipation (also negative) and Exp 8 (life is lost at the fixed sites, which every
  job must use), the evidence is that on these tracks routing cannot shift wear away from where it matters; the
  health-aware route already avoids the worn electrodes. A lifetime gain would have to come from the sites (where
  droplets wait and which shape they arrive in), not the routes between them.

Files: `medabench/routers.py` (_HVWear), `experiments/exp67_usage_spreading.py`, `results/usage_spreading/`,
`results/benchmark/L-*/hv-wear-*`.

## Protocol as documented in the script

`experiments/exp67_usage_spreading.py`:

```text
Experiment 67: spreading actuations to keep a wearing chip alive (L-simple, L-elfar; 10 chips x 1,000 jobs).

`hv-wear-<lambda>` (medabench/routers.py) is our router with step cost x (1 + lambda x the router's own mean
actuation time under the footprint / 50), counted by the router itself on each chip. lambda 0.25, 1 and 4 against
our router (lambda 0) and health-aware A*; the relative variants (hv-wear-rel-) divide by the most-used
electrode's usage instead of 50, so the penalty stays at most lambda; per-chip bootstrap (seq_scoring).

    python experiments/exp67_usage_spreading.py
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp67_usage_spreading.py
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp67_usage_spreading.py`**

_No command-line options (settings are fixed in the script)._

## Result files in the repository

- `results/usage_spreading` (3 files): `L-elfar_jobs.csv`, `L-simple_jobs.csv`, `SUMMARY.md`
