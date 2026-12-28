"""
Experiment 101: does ours win in every headline setting, not just on average? For the six boards of Exp 100, the
paired gain of ours over each other router in each headline setting separately, with a 95 % paired bootstrap CI
(5,000 resamples): counts of settings where ours is clearly ahead, level (CI covers 0) or clearly behind.

    python experiments/exp101_per_setting.py
"""
import os
import sys
from collections import Counter

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp100_holm as e100                                        # noqa: E402

OUT = e100.OUT


def main():
    md = ["# Experiment 101: ours against each router, setting by setting (headline settings, one die)", "",
          "| board | other router | settings | ours ahead | level | ours behind | worst setting (pts) |",
          "|---|---|---|---|---|---|---|"]
    tot = Counter()
    for board, slack, ours in e100.BOARDS:
        data = scoring.load(os.path.join(e100.SRC, f"{board}_long.csv"))
        tiers = scoring.tiers_from_results(data, slack)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        for other in data[S[0]]:
            if other == ours:
                continue
            c, worst = Counter(), (np.inf, "")
            for s in S:
                a = scoring.on_time(data[s][ours], slack).astype(float)
                b = scoring.on_time(data[s][other], slack).astype(float)
                pt, lo, hi = scoring.bootstrap_diff([(a, b)], n_boot=5000)
                c["ahead" if lo > 0 else "behind" if hi < 0 else "level"] += 1
                worst = min(worst, (pt, s))
            tot.update(c)
            md.append(f"| {board} | {other} | {len(S)} | {c['ahead']} | {c['level']} | {c['behind']} | "
                      f"{100 * worst[0]:+.1f} ({worst[1]}) |")
    md += ["", f"All boards: {sum(tot.values())} setting comparisons, ours ahead in {tot['ahead']}, level in "
               f"{tot['level']}, behind in {tot['behind']}."]
    open(os.path.join(OUT, "SUMMARY_per_setting.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
