"""
Experiment 66: the bioassay track scored as chip life, with 20 chips.

A-pcr-c20 (30 runs), A-invitro-c20 and A-protein-c20 (10 runs each), and A-invitro-3x-c20 / A-protein-3x-c20
(3 x deadline, 20 runs): the v1.0 assays and deadline (1.5 x the ideal time, or 3 x) on 20 chips instead of 5, the schedule cut near the longest chip life of Exp 47. Metric: runs
before the first late run per chip; paired bootstrap over chips of our router against health-aware A*.
Chips 0-4 are the frozen A chips, so their numbers must equal the v1.0 board's.

    python experiments/exp66_assay_life.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "assay_life")
ROUTERS = [("hv-reshaping", "ours"), ("health-astar", "health-aware A*"), ("shiro2022", "Shiro 2022"), ("astar", "A*")]


def life(ok):
    return np.array([int(np.argmin(r)) if (~r).any() else len(r) for r in ok.astype(bool)])


def main():
    os.makedirs(OUT, exist_ok=True)
    rng = np.random.default_rng(0)
    md = ["# Experiment 66: bioassay track as chip life (20 chips)", "",
          "| track | " + " | ".join(n for _, n in ROUTERS) + " | ours minus health-aware A* (runs, 95 % CI over chips) | ratio | chips 0-4 equal the v1.0 board |",
          "|---|" + "---|" * (len(ROUTERS) + 3)]
    for t in ("A-pcr", "A-invitro", "A-protein", "A-invitro-3x", "A-protein-3x"):
        L = {r: life(np.load(os.path.join(RES, f"{t}-c20", f"{r}.npz"))["success"]) for r, _ in ROUTERS}
        d = L["hv-reshaping"] - L["health-astar"]
        boot = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)]
        lo, hi = np.percentile(boot, [2.5, 97.5])
        v1 = {r: life(np.load(os.path.join(RES, t, f"{r}.npz"))["success"]) for r, _ in ROUTERS}
        same = all(np.array_equal(L[r][:5], v1[r]) for r, _ in ROUTERS)
        md.append(f"| {t} | " + " | ".join(f"{L[r].mean():.1f}" for r, _ in ROUTERS) +
                  f" | {d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}] | {L['hv-reshaping'].mean() / L['health-astar'].mean():.2f} | {'yes' if same else 'no'} |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
