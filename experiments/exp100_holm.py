"""
Experiment 100: family-wise error control for the v1.0 leaderboard claims. For V-soft, V-hard (slack 1.5) and M
(slack 2), and the Elfar-model boards V-soft-elfar, V-hard-elfar and the 2:1 multi-droplet board M-2to1, on the frozen boards (one die), one-sided paired stratified bootstrap p-values (20,000 resamples, tasks
resampled within each headline setting, settings weighted equally) for "our router beats router X" against every
other router on that board, Holm-corrected over all comparisons of all six boards together.

    python experiments/exp100_holm.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import scoring                                      # noqa: E402

SRC = os.path.join(ROOT, "results", "published_v1")
OUT = os.path.join(ROOT, "results", "holm")
BOARDS = [("V-soft", 1.5, "Health- and velocity-aware reshaping (ours)"),
          ("V-hard", 1.5, "Health- and velocity-aware reshaping (ours)"),
          ("M", 2.0, "Joint planning (ours)"),
          ("V-soft-elfar", 1.5, "Health- and velocity-aware reshaping (ours)"),
          ("V-hard-elfar", 1.5, "Health- and velocity-aware reshaping (ours)"),
          ("M-2to1", 2.0, "Joint planning (ours)")]
B = 20_000


def pvalue(groups, rng):
    """One-sided p for mean(a - b) > 0, stratified paired bootstrap; groups: per-setting (a, b)."""
    diffs = [a - b for a, b in groups]
    point = np.mean([d.mean() for d in diffs])
    boot = np.zeros(B)
    for d in diffs:
        idx = rng.integers(0, len(d), (B, len(d)))
        boot += d[idx].mean(1)
    boot /= len(diffs)
    # p for H0: mean difference <= 0, by the shifted bootstrap (centre the distribution at 0)
    return point, (np.sum(boot - point >= point) + 1) / (B + 1)


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(0)
    rows = []
    for board, slack, ours in BOARDS:
        data = scoring.load(os.path.join(SRC, f"{board}_long.csv"))
        tiers = scoring.tiers_from_results(data, slack)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        for other in data[S[0]]:
            if other == ours:
                continue
            g = [(scoring.on_time(data[s][ours], slack).astype(float), scoring.on_time(data[s][other], slack).astype(float))
                 for s in S]
            pt, p = pvalue(g, rng)
            rows.append([board, other, pt, p])
    m = len(rows)
    order = np.argsort([r[3] for r in rows])
    adj, run = np.zeros(m), 0.0
    for rank, j in enumerate(order):
        run = max(run, min(1.0, (m - rank) * rows[j][3]))
        adj[j] = run
    md = ["# Experiment 100: Holm-corrected one-sided tests of the leaderboard claims", "",
          f"{m} comparisons; {B:,} bootstrap resamples; p below 1/{B + 1:,} shows as that bound.", "",
          "| board | ours beats | gain (pts) | p | Holm-adjusted p |", "|---|---|---|---|---|"]
    for (board, other, pt, p), a in zip(rows, adj):
        md.append(f"| {board} | {other} | {100 * pt:+.1f} | {p:.2g} | {a:.2g} |")
    md.append("")
    md.append(f"Claims that survive at family-wise 5 %: {int((adj < 0.05).sum())} of {m}.")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
