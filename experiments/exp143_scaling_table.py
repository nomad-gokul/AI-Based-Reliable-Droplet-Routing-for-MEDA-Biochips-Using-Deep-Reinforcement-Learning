"""
Experiment 143: one table of how the leads scale with chip size, from stored results only.
  * single droplet, V-soft and V-hard at 20, 30, 45, 60, 90 (Exps 45, 127): headline on-time lead of ours over the
    next best router (v1.0, each set's own tiers), and ours' share of the exact optimum where computed (Exps 56, 137);
  * chip life L-simple / L-elfar at 30 and 60 (Exp 128): per-job success, ours minus health-aware A*;
  * bioassays at 24 and 48 with 20 chips (Exps 66, 138): chip life in runs, ours minus health-aware A*;
  * several droplets, walled, routable, 6-8 % walls, at 30 and 60 (Exps 115, 141): joint minus sequential reshaping.

    python experiments/exp143_scaling_table.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
CS = os.path.join(ROOT, "results", "chip_size")
OURS = "Health- and velocity-aware reshaping (ours)"


def single(track, path):
    data = scoring.load(path)
    _, tiers, _, board = scoring.score(data, "Health-aware A*", 1.5, n_boot=2000)
    B = {r["router"]: r["headline_on_time"] for r in board}
    nb = max((n for n in B if n != OURS), key=lambda n: B[n])
    S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
    d = scoring.bootstrap_diff([(scoring.on_time(data[s][OURS], 1.5), scoring.on_time(data[s][nb], 1.5)) for s in S],
                               n_boot=5000)
    return d, nb


def chips_diff(a, b, rng):
    d = a - b
    bs = [d[rng.integers(0, len(d), len(d))].mean() for _ in range(5000)]
    return d.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def life(ok):
    return np.array([int(np.argmin(r)) if (~r).any() else len(r) for r in ok.astype(bool)], float)


def main():
    rng = np.random.default_rng(0)
    md = ["# Experiment 143: how the leads scale with chip size", "",
          "| setting | chip side | lead [95 % CI] | against | share of the optimum |", "|---|---|---|---|---|"]
    opt = {"V-soft": 98, "V-hard": 99}                                  # Exp 56, 30 x 30
    for base in ("V-soft", "V-hard"):
        for n in (20, 30, 45, 60, 90):
            tr = base if n == 30 else f"{base}-s{n}"
            path = os.path.join(CS, f"{tr}_long.csv")
            (pt, lo, hi), nb = single(tr, path)
            share = ""
            if n == 30:
                share = f"{opt[base]} %"
            elif os.path.exists(os.path.join(CS, f"{tr}_exact.npy")):
                sec = open(os.path.join(CS, "SUMMARY_optimum.md")).read().split(f"## {tr} ")[1]
                row = next(ln for ln in sec.splitlines() if ln.startswith("| " + OURS))
                share = row.strip(" |").split(" | ")[3]
            md.append(f"| {base}, single droplet (points) | {n} | {100 * pt:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}] | {nb} | {share} |")
    for base in ("L-simple", "L-elfar"):
        for n, tr in ((30, base), (60, base + "-s60")):
            a = np.load(os.path.join(RES, tr, "hv-reshaping.npz"))["success"].mean(1)
            b = np.load(os.path.join(RES, tr, "health-astar.npz"))["success"].mean(1)
            pt, lo, hi = chips_diff(a, b, rng)
            md.append(f"| {base}, chip life, per-job success (points) | {n} | {100 * pt:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}] | Health-aware A* | |")
    for base in ("A-pcr", "A-invitro", "A-protein"):
        for n, tr in ((24, base + "-c20"), (48, base + "-s48-c20")):
            a = life(np.load(os.path.join(RES, tr, "hv-reshaping.npz"))["success"])
            b = life(np.load(os.path.join(RES, tr, "health-astar.npz"))["success"])
            pt, lo, hi = chips_diff(a, b, rng)
            md.append(f"| {base}, bioassay chip life (runs) | {n} | {pt:+.1f} [{lo:+.1f}, {hi:+.1f}] | Health-aware A* | |")
    for n, tr in ((30, "M-hard-r"), (60, "M-hard-r-s60")):
        p = os.path.join(ROOT, "results", "m_hard", f"{tr}_long.csv")
        data = scoring.load(p)
        S = [s for s in sorted(data) if s.endswith(("b0.06", "b0.08"))]
        pt, lo, hi = scoring.bootstrap_diff([(scoring.on_time(data[s]["Joint planning (ours)"], 2.0),
                                              scoring.on_time(data[s]["Sequential reshaping (ours)"], 2.0)) for s in S],
                                            n_boot=5000)
        md.append(f"| several droplets, walls 6-8 %, routable (points) | {n} | {100 * pt:+.1f} [{100 * lo:+.1f}, {100 * hi:+.1f}] | Sequential reshaping | |")
    open(os.path.join(ROOT, "results", "chip_size", "SUMMARY_scaling.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
