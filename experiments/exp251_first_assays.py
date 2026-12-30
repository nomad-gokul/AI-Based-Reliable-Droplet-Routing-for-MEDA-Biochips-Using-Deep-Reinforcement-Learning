"""
Experiment 251: is ours first on every bioassay track? A sweep over every frozen bioassay track with results for ours
and health-aware A*: chip life in runs before the first late run, the best other router run there (A*, health-aware
A*, Keszocze 2017, Shiro 2022), ours minus it with a 95 % bootstrap over chips, chips on which ours is ahead or level.

    python experiments/exp251_first_assays.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench.tracks import TRACKS                               # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "benchmark_scoring")
OTHERS = ["astar", "health-astar", "keszocze2017", "shiro2022"]


def life(ok):
    return np.array([int(np.argmin(r)) if (~r).any() else len(r) for r in ok.astype(bool)], float)


def main():
    rng = np.random.default_rng(0)
    md = ["# Experiment 251: ours against the best other router on every bioassay track (runs before the first late run)", "",
          "| track | ours | best other | lead (95 % CI over chips) | chips ahead / level / behind |", "|---|---|---|---|---|"]
    n = first = clear = 0
    for name, tr in sorted(TRACKS.items()):
        f = lambda r: os.path.join(RES, name, f"{r}.npz")
        if tr.kind != "bioassay" or not all(os.path.exists(f(r)) for r in ("hv-reshaping", "health-astar")):
            continue
        L = {r: life(np.load(f(r))["success"]) for r in ["hv-reshaping"] + OTHERS if os.path.exists(f(r))}
        nb = max((r for r in L if r != "hv-reshaping"), key=lambda r: L[r].mean())
        d = L["hv-reshaping"] - L[nb]
        lo, hi = np.percentile([d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)], [2.5, 97.5])
        n += 1
        first += d.mean() >= 0
        clear += lo > 0
        md.append(f"| {name} | {L['hv-reshaping'].mean():.1f} | {nb} {L[nb].mean():.1f} | {d.mean():+.1f} [{lo:+.1f}, {hi:+.1f}] | "
                  f"{(d > 0).sum()} / {(d == 0).sum()} / {(d < 0).sum()} |")
    md += ["", f"Tracks: {n}; ours first or level on {first}; lead clear of zero on {clear}."]
    open(os.path.join(OUT, "SUMMARY_first_assays.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
