"""
Experiment 102: the chip-life tracks L-simple and L-elfar, ours against every other router, chip by chip: mean
on-time gain over chips with a 95 % CI (chips resampled), a one-sided bootstrap p (20,000 resamples), Holm-corrected
over the 10 comparisons, and the number of chips on which ours is ahead.

    python experiments/exp102_sequence_tests.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

SRC = os.path.join(ROOT, "results", "published_v1")
OUT = os.path.join(ROOT, "results", "holm")
OURS = "Health- and velocity-aware reshaping (ours)"
B = 20_000


def main():
    rng = np.random.default_rng(0)
    rows = []
    for f in ("L-simple", "L-elfar"):
        data = ss.load(os.path.join(SRC, f"{f}_jobs.csv"))
        (s,) = data
        for other in sorted(data[s]):
            if other == OURS:
                continue
            cs = ss.paired_chips(data, s, OURS, other)
            a = np.array([data[s][OURS][c]["ok"].mean() for c in cs])
            b = np.array([data[s][other][c]["ok"].mean() for c in cs])
            d = a - b
            boot = d[rng.integers(0, len(d), (B, len(d)))].mean(1)
            lo, hi = np.percentile(boot, [2.5, 97.5])
            p = (np.sum(boot - d.mean() >= d.mean()) + 1) / (B + 1)
            rows.append([f, other, d.mean(), lo, hi, p, int((d > 0).sum()), len(d)])
    m = len(rows)
    order = np.argsort([r[5] for r in rows])
    adj, run = np.zeros(m), 0.0
    for rank, j in enumerate(order):
        run = max(run, min(1.0, (m - rank) * rows[j][5]))
        adj[j] = run
    md = ["# Experiment 102: chip-life tracks, ours against every router (per chip)", "",
          "| track | other router | gain (pts, 95 % CI) | p | Holm p | chips ours ahead |", "|---|---|---|---|---|---|"]
    for (f, o, g, lo, hi, p, w, n), a in zip(rows, adj):
        md.append(f"| {f} | {o} | {100 * g:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}] | {p:.2g} | {a:.2g} | {w} of {n} |")
    open(os.path.join(OUT, "SUMMARY_sequence.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
