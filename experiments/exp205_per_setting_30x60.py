"""
Experiment 205: is ours ever behind on a single setting, easy ones included? For every blockage level of the four
30 x 60 boards (Exp 182), the four boards with Shiro et al.'s diagonal rule (Exp 190) and the four fresh 30 x 60 task
sets (Exp 203): ours minus each other planner, on time at the v1.0 deadline, 95 % paired bootstrap CI over the tasks
of that level. Counts the (level, planner) pairs where ours is ahead, level with, or behind with the CI clear of 0.

    python experiments/exp205_per_setting_30x60.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import scoring                                      # noqa: E402

OUT = os.path.join(ROOT, "results", "gain_by_level")
OURS = "Health- and velocity-aware reshaping (ours)"
B4 = ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar")
FILES = [(f"{b}-30x60", os.path.join(ROOT, "results", "chip_size", f"{b}-30x60_rc_long.csv")) for b in B4] + \
        [(f"{b}-ds", os.path.join(ROOT, "results", "chip_size", f"{b}-ds_ds_long.csv")) for b in B4] + \
        [(f"{b}-30x60-alt1", os.path.join(ROOT, "results", "fresh_task_sets", f"{b}-30x60-alt1_long.csv")) for b in B4]


def main(files=FILES, out="SUMMARY_30x60.md",
         title="205: ours against each other planner on every single setting (30 x 60, diagonal rule, fresh sets)",
         ours=OURS, slack=1.5, others=None):
    rng = np.random.default_rng(0)
    md = [f"# Experiment {title}",
          "", "| board | settings | pairs ahead (CI > 0) | level (CI spans 0) | behind (CI < 0) | worst pair |",
          "|---|---|---|---|---|---|"]
    tot = [0, 0, 0]
    behind = []
    for name, f in files:
        data = scoring.load(f)
        tiers = scoring.tiers_from_results(data, slack)
        cnt, worst = [0, 0, 0], None
        for st in sorted(data):
            a = scoring.on_time(data[st][ours], slack).astype(float)
            for o in sorted(set(data[st]) - {ours}):
                if others is not None and o not in others:
                    continue
                b = scoring.on_time(data[st][o], slack).astype(float)
                d = a - b
                bs = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(2000)])
                lo, hi = np.percentile(bs, [2.5, 97.5])
                k = 0 if lo > 0 else 2 if hi < 0 else 1
                cnt[k] += 1
                if k == 2:
                    behind.append(f"{name} {st} ({tiers[st]}) against {o}: {100 * d.mean():+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}]")
                if worst is None or d.mean() < worst[0]:
                    worst = (d.mean(), lo, hi, st, tiers[st], o)
        tot = [x + y for x, y in zip(tot, cnt)]
        w = worst
        md.append(f"| {name} | {len(data)} | {cnt[0]} | {cnt[1]} | {cnt[2]} | {w[3]} ({w[4]}) vs {w[5]}: "
                  f"{100 * w[0]:+.1f} [{100 * w[1]:+.1f}, {100 * w[2]:+.1f}] |")
    md += ["", f"All boards: {tot[0]} pairs ahead, {tot[1]} level, {tot[2]} behind.", ""]
    md += ["Pairs where ours is behind:"] + (["- " + b for b in behind] if behind else ["- none"])
    open(os.path.join(OUT, out), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
