"""
Experiment 250: is ours first over chip life on every chip-life track? A sweep over every frozen chip-life track
(kind lifetime) with results for ours and at least health-aware A* and Shiro 2022: share of jobs on time over the
chip's life, the best other router among those run (A*, health-aware A*, Keszocze 2017, Shiro 2022), ours minus it
with a 95 % bootstrap over chips, and chips on which ours is ahead.

    python experiments/exp250_first_life.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import seq_scoring as ss                           # noqa: E402
from medabench.tracks import TRACKS                               # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "benchmark_scoring")
OTHERS = ["astar", "health-astar", "keszocze2017", "shiro2022"]


def main():
    md = ["# Experiment 250: ours against the best other router over chip life, every chip-life track", "",
          "| track | ours | best other | lead (95 % CI) | chips ahead |", "|---|---|---|---|---|"]
    n = first = clear = 0
    for name, tr in sorted(TRACKS.items()):
        f = lambda r: os.path.join(RES, name, f"{r}.npz")
        if tr.kind != "lifetime" or not all(os.path.exists(f(r)) for r in ("hv-reshaping", "health-astar", "shiro2022")):
            continue
        L = {r: np.load(f(r))["success"].mean(1) for r in ["hv-reshaping"] + OTHERS if os.path.exists(f(r))}
        nb = max((r for r in L if r != "hv-reshaping"), key=lambda r: L[r].mean())
        d = ss.bootstrap_chips([(L["hv-reshaping"], L[nb])])
        n += 1
        first += L["hv-reshaping"].mean() >= L[nb].mean()
        clear += d[1] > 0
        md.append(f"| {name} | {100 * L['hv-reshaping'].mean():.1f} % | {nb} {100 * L[nb].mean():.1f} % | "
                  f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | {(L['hv-reshaping'] > L[nb]).sum()}/{len(L[nb])} |")
    md += ["", f"Tracks: {n}; ours first on {first}; lead clear of zero on {clear}."]
    open(os.path.join(OUT, "SUMMARY_first_life.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
