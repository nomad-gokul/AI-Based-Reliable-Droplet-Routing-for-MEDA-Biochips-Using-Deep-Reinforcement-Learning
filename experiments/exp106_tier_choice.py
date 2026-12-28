"""
Experiment 106: do the headline gains depend on how the headline settings are chosen? v1.0 picks medium and hard
settings by the best router's on-time rate, which includes ours. Here the gains of ours over every router on the six
boards of Exp 100 with three other choices: tiers by health-aware A* alone (a router we did not write), every
setting with any on-time task, and every setting.

    python experiments/exp106_tier_choice.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp100_holm as e100                                        # noqa: E402

NEUTRAL = {"V": "Health-aware A*", "M": "Health-aware A* (sequential)"}


def tier(x):
    return "easy" if x >= 0.85 else "medium" if x >= 0.40 else "hard" if x >= 0.10 else "low"


def main():
    md = ["# Experiment 106: headline gains under other choices of headline settings", "",
          "Smallest and largest gain of ours over the other routers of each board (pts); lower 95 % CI bound of the "
          "smallest gain in brackets.", "",
          "| board | v1.0 tiers | tiers by health-aware A* | all settings with an on-time task | all settings |",
          "|---|---|---|---|---|"]
    for board, slack, ours in e100.BOARDS:
        data = scoring.load(os.path.join(e100.SRC, f"{board}_long.csv"))
        neutral = NEUTRAL["M" if board.startswith("M") else "V"]
        v1 = scoring.tiers_from_results(data, slack)
        choices = [
            [s for s in sorted(data) if v1[s] in scoring.HEADLINE_TIERS],
            [s for s in sorted(data) if tier(scoring.on_time(data[s][neutral], slack).mean()) in scoring.HEADLINE_TIERS],
            [s for s in sorted(data) if max(scoring.on_time(d, slack).mean() for d in data[s].values()) > 0],
            sorted(data)]
        cells = []
        for S in choices:
            gains = []
            for other in data[S[0]]:
                if other == ours:
                    continue
                g = scoring.bootstrap_diff([(scoring.on_time(data[s][ours], slack), scoring.on_time(data[s][other], slack))
                                            for s in S], n_boot=3000)
                gains.append(g)
            lo = min(gains, key=lambda g: g[0])
            hi = max(g[0] for g in gains)
            cells.append(f"{len(S)} settings: {100 * lo[0]:+.1f} [{100 * lo[1]:+.1f}] to {100 * hi:+.1f}")
        md.append(f"| {board} | " + " | ".join(cells) + " |")
    open(os.path.join(e100.OUT, "SUMMARY_tiers.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
