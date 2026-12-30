"""
Experiment 259: realistic chip life under the mean-health model. L-simple-real is L-simple-30x60 (Exp 183) with
Shiro et al.'s diagonal rule (frozen), the mean-health counterpart of L-elfar-real (Exp 221). Ours, health-aware A*,
Shiro 2022 and A* over 1,000 jobs per chip; share of jobs on time over each chip's life; ours minus each other router
with a 95 % bootstrap over chips.

    python -m medabench.score --router R --track L-simple-real   (R = hv-reshaping, health-astar, shiro2022, astar)
    python experiments/exp259_meanhealth_life_real.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402

OUT = os.path.join(ROOT, "results", "realistic")
ROUTERS = [("hv-reshaping", "ours"), ("health-astar", "Health-aware A*"), ("shiro2022", "Shiro 2022"), ("astar", "A*")]


def main():
    md = ["# Experiment 259: realistic chip life under the mean-health and the Elfar model", "",
          "| track | " + " | ".join(n for _, n in ROUTERS) + " | ours minus Shiro 2022 | ours minus health-aware A* | chips ahead of both |",
          "|---|" + "---|" * (len(ROUTERS) + 3)]
    for tr in ("L-simple-real", "L-elfar-real"):
        L = {r: np.load(os.path.join(ROOT, "results", "benchmark", tr, f"{r}.npz"))["success"].mean(1)
             for r, _ in ROUTERS if os.path.exists(os.path.join(ROOT, "results", "benchmark", tr, f"{r}.npz"))}
        cells = [f"{100 * L[r].mean():.1f} %" if r in L else "-" for r, _ in ROUTERS]
        ds = []
        for o in ("shiro2022", "health-astar"):
            d = ss.bootstrap_chips([(L["hv-reshaping"], L[o])])
            ds.append(f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
        ahead = int(((L["hv-reshaping"] > L["shiro2022"]) & (L["hv-reshaping"] > L["health-astar"])).sum())
        md.append(f"| {tr} | " + " | ".join(cells) + " | " + " | ".join(ds) + f" | {ahead}/{len(L['hv-reshaping'])} |")
    open(os.path.join(OUT, "SUMMARY_life_meanhealth.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
