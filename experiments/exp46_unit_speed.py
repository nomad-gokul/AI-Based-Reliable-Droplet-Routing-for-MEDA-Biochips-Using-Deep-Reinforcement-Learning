"""
Experiment 46: does the reshaping gain depend on the shape-dependent speed model?

Shiro et al.'s speed model (a horizontal move of a w x h droplet takes w time steps, a vertical one h)
is an assumption of the realistic-droplet tracks. Here the same tasks are run with unit speed (every
move and reshape takes one time step; deadlines recomputed): V-soft-unit, V-hard-unit,
V-hard-elfar-unit. With unit speed the time cost equals the step count, so Shiro 2022 = Keszocze 2017
and our router = health + shape; the question is what is left of the reshaping gain. Scored with each
track's own tiers (v1.0 protocol); compared with the shape-dependent-speed tracks of Exp 34.

    python experiments/exp46_unit_speed.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "unit_speed")
ROUTERS = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 46: unit speed against shape-dependent speed", "",
          "| track | router | headline, shape-dependent speed | vs health-aware A* | headline, unit speed | vs health-aware A* |",
          "|---|---|---|---|---|---|"]
    for base in ["V-soft", "V-hard", "V-hard-elfar"]:
        B = {}
        for track in (base, base + "-unit"):
            rows, _ = e34.single_long(track, routers=ROUTERS)
            p = os.path.join(OUT, f"{track}_long.csv")
            e34.write_long(p, rows)
            _, _, _, board = scoring.score(scoring.load(p), "Health-aware A*", 1.5, n_boot=5000)
            B[track] = {r["router"]: r for r in board}
        for r in ROUTERS:
            n = e34.NAMES[r]
            a, b = B[base][n], B[base + "-unit"][n]
            fmt = lambda x: f"{100 * x['headline_on_time']:.1f} %"
            ci = lambda x: (f"{100 * x['headline_on_time_vs_ref'][0]:+.1f} [{100 * x['headline_on_time_vs_ref'][1]:+.1f}, "
                            f"{100 * x['headline_on_time_vs_ref'][2]:+.1f}]")
            md.append(f"| {base} | {n} | {fmt(a)} | {ci(a)} | {fmt(b)} | {ci(b)} |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
