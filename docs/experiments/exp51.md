# Experiment 51: Portable chip fingerprints

[<- Experiment 50](exp50.md) · [All experiments](README.md) · [Experiment 52 ->](exp52.md)

| | |
|---|---|
| **In one line** | Portable chip fingerprints |
| **When** | 2026-12-27 (benchmark phase, 27-30 Dec 2026) |
| **Scripts** | [`experiments/exp51_portable_fingerprints.py`](../../experiments/exp51_portable_fingerprints.py) |
| **Results** | [`results/portable_fingerprints/SUMMARY.md`](../../results/portable_fingerprints/SUMMARY.md) |

## Set-up, results and findings

_Copied from the research log ([`docs/research/log.md`](../research/log.md)). Consolidated statements of this phase: [`findings_2026-12-27.md`](../research/findings_2026-12-27.md), [`core_evidence.md`](../research/core_evidence.md), [`limits.md`](../research/limits.md)._

### Research log, 2026-12-27 (15): portable chip fingerprints (Experiment 51), fixing the six failing task-set tests

Cause found
- 28 of the 90 frozen task sets fail their exact chip-fingerprint check on this machine (Linux, numpy 2.5.3,
  AVX-512): every B hard_worn and soft_worn level, every R hard level, S pcb and S sim. All of them, and only they,
  have health computed as a float power (decay ** k, tau ** (n / c)); every start, goal and least time matches.
- numpy's vectorised float power (SIMD code chosen at run time by CPU features) differs from the C library's pow in
  the last bit on 4,714 of 100,000 test values here (largest difference 1.1e-16); rounded to 9 decimals, none
  differ. The fingerprint hashes raw float bytes, so it depends on the CPU and numpy build.

Fix
- `tasksets._sha_rounded` (floats rounded to 9 decimals) and a second fingerprint `chip_sha256_r9` for every task
  set in the manifest, written by `experiments/exp51_portable_fingerprints.py --write`; `tasksets.load` accepts a
  set when either fingerprint matches. The task files and the exact fingerprints are unchanged.
- The whole test suite now passes here: 139 passed, 4 skipped (before: 6 failed).
- To confirm on the laptop: `python -m pytest tests/test_tasksets.py` should still pass there (the exact
  fingerprints match on the machine that froze them; the rounded ones should match everywhere).

Files: `medaroute/tasksets.py` (regenerate_chips, _sha_rounded), `benchmark/tasks/v1.0/manifest.json`,
`experiments/exp51_portable_fingerprints.py`, `results/portable_fingerprints/SUMMARY.md`.

## Protocol as documented in the script

`experiments/exp51_portable_fingerprints.py`:

```text
Experiment 51: chip fingerprints that hold on every machine.

Six frozen task sets (B hard_worn_b0.30 / 0.50, R hard_b0.15, S pcb / sim, and the CLI test on B) fail
their chip-fingerprint check on a Linux machine with numpy 2.5 while every start, goal and least time
matches. Those chips are the ones whose health is a float power (decay ** k, tau ** (n / c)): numpy's
float power calls the platform's C library, whose last bit can differ between builds, and the fingerprint
hashes raw float bytes. This script regenerates every task set's chips, reports which exact fingerprints
match on this machine, and adds to the manifest a second fingerprint of the chips rounded to 9 decimals
(`chip_sha256_r9`), which `tasksets.load` accepts when the exact one differs. The exact fingerprints and
the task files are unchanged.

    python experiments/exp51_portable_fingerprints.py [--write]
```

## How to reproduce

Install the dependencies first ([reproduce guide](../reproduce.md)). Commands, from the repository root:

```bash
python experiments/exp51_portable_fingerprints.py [--write]
```

Every script prints its options with `--help`. Options of the main script(s):

**`exp51_portable_fingerprints.py`**

_No command-line options (settings are fixed in the script)._
