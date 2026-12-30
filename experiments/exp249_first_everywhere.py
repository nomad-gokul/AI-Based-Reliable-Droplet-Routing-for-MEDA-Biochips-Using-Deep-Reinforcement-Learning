"""
Experiment 249: is ours first on every single-droplet track that has all five planners? A sweep over every frozen
single-droplet track with results for A*, health-aware A*, Keszocze 2017, Shiro 2022 and ours (die 0): headline on time
(tiers from the five), the best other planner, and ours minus it with a 95 % paired bootstrap CI over tasks.

    python experiments/exp249_first_everywhere.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
from medabench.tracks import TRACKS                               # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

FIVE = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]
OUT = os.path.join(ROOT, "results", "benchmark_scoring")
RES = os.path.join(ROOT, "results", "benchmark")
OURS = e34.NAMES["hv-reshaping"]


def main():
    md = ["# Experiment 249: ours against the best other planner on every single-droplet track with all five", "",
          "| track | headline settings | ours | best other | lead (95 % CI) |", "|---|---|---|---|---|"]
    n = first = clear = 0
    for name, tr in sorted(TRACKS.items()):
        if tr.kind != "single" or not all(os.path.exists(os.path.join(RES, name, f"{r}.npz")) for r in FIVE):
            continue
        rows, _ = e34.single_long(name, routers=FIVE)
        p = os.path.join("/tmp", f"{name}_five_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        tiers = scoring.tiers_from_results(data, 1.5)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        if not S:
            md.append(f"| {name} | 0 | - | - | no medium or hard setting |")
            continue
        H = {k: sum(scoring.on_time(data[s][k], 1.5).mean() for s in S) / len(S) for k in data[S[0]]}
        nb = max((k for k in H if k != OURS), key=H.get)
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][OURS], 1.5), scoring.on_time(data[s][nb], 1.5)) for s in S],
                                   n_boot=2000)
        n += 1
        first += H[OURS] >= H[nb]
        clear += d[1] > 0
        md.append(f"| {name} | {len(S)} | {100 * H[OURS]:.1f} % | {nb} {100 * H[nb]:.1f} % | "
                  f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    md += ["", f"Tracks: {n}; ours first on {first}; lead clear of zero on {clear}."]
    open(os.path.join(OUT, "SUMMARY_first_everywhere.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md[-1:]))


if __name__ == "__main__":
    main()
