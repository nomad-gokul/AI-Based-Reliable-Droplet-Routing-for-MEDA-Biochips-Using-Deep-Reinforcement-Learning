"""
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
"""
import json
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import tasksets as ts  # noqa: E402

OUT = os.path.join(ROOT, "results", "portable_fingerprints")


def main(write=False):
    os.makedirs(OUT, exist_ok=True)
    man = ts.manifest()
    rows, bad = [], []
    for key, entry in sorted(man["files"].items()):
        track, name = key.split("/")
        d = ts.load(track, name)                      # checks the file checksum
        arr = ts.regenerate_chips(track, name, d)
        exact = ts._sha(*arr) == d["chip_sha"]
        floats = any(np.issubdtype(np.asarray(a).dtype, np.floating) for a in arr)
        entry["chip_sha256_r9"] = ts._sha_rounded(*arr)
        rows.append((key, exact, floats))
        if not exact:
            bad.append(key)
    md = ["# Experiment 51: portable chip fingerprints", "",
          f"{len(rows)} task sets; exact chip fingerprint matches on this machine for {len(rows) - len(bad)}.", "",
          "Exact fingerprint differs here: " + (", ".join(bad) if bad else "none"), ""]
    if write:
        with open(os.path.join(ts.ROOT, "manifest.json"), "w") as f:
            json.dump(man, f, indent=1)
        md.append("Wrote chip_sha256_r9 for every task set into the manifest.")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main("--write" in sys.argv)
