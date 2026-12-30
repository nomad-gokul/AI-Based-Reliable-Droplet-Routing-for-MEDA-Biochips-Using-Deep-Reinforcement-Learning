"""
Experiment 241: does the realistic chip-life lead (Exp 221) hold on ten fresh chips? L-elfar-real-alt1 is L-elfar-real
with chips 12-21, never used before (frozen). Ours, health-aware A*, Shiro 2022 and A* over 1,000 jobs per chip;
share of jobs on time over each chip's life; ours minus each other router with a 95 % bootstrap over chips.

    python -m medabench.score --router R --track L-elfar-real-alt1   (R = hv-reshaping, health-astar, shiro2022, astar)
    python experiments/exp241_fresh_chips_life.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

OUT = os.path.join(ROOT, "results", "fresh_task_sets")
ROUTERS = [("hv-reshaping", "ours"), ("health-astar", "Health-aware A*"), ("shiro2022", "Shiro 2022"), ("astar", "A*")]


def main():
    md = ["# Experiment 241: chip life on the realistic track, frozen chips 2-11 against fresh chips 12-21", "",
          "| track | " + " | ".join(n for _, n in ROUTERS) + " | ours minus Shiro 2022 | ours minus health-aware A* | chips ahead of both |",
          "|---|" + "---|" * (len(ROUTERS) + 3)]
    for tr in ("L-elfar-real", "L-elfar-real-alt1"):
        L = {r: np.load(os.path.join(ROOT, "results", "benchmark", tr, f"{r}.npz"))["success"].mean(1)
             for r, _ in ROUTERS if os.path.exists(os.path.join(ROOT, "results", "benchmark", tr, f"{r}.npz"))}
        cells = [f"{100 * L[r].mean():.1f} %" if r in L else "-" for r, _ in ROUTERS]
        ds = []
        for o in ("shiro2022", "health-astar"):
            d = ss.bootstrap_chips([(L["hv-reshaping"], L[o])])
            ds.append(f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
        ahead = int(((L["hv-reshaping"] > L["shiro2022"]) & (L["hv-reshaping"] > L["health-astar"])).sum())
        md.append(f"| {tr} | " + " | ".join(cells) + " | " + " | ".join(ds) + f" | {ahead}/{len(L['hv-reshaping'])} |")
    open(os.path.join(OUT, "SUMMARY_life_real.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
