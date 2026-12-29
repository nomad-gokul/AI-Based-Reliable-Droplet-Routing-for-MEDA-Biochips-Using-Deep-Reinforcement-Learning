"""
Experiment 202: defects the sensor misses, on the 30 x 60 chip. V-soft-elfar-30x60-h03 and V-hard-elfar-30x60-h03: the Elfar-model 30 x 60 boards with 3 % of
the working electrodes dead (true health 0) but reading as before (start and goal footprints excluded). v1.0
scoring on the headline settings of the board without missed defects (tiers from Exp 182). Routers: the published planners, ours, and hv-failaware (ours
marking an electrode set dead after a run of failures that the planned probability makes unlikely).

    python -m medabench.score --router R --track V-<soft|hard>-elfar-30x60-h03
    python -m medabench.score --router R --track L-elfar-30x60-h03   (R = hv-reshaping, health-astar)
    python experiments/exp202_hidden_30x60.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import numpy as np                                                 # noqa: E402
from medaroute import scoring                                      # noqa: E402
from medaroute import seq_scoring as ss                           # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "stale_health")
ROUTERS = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping", "hv-failaware"]
e34.NAMES["hv-failaware"] = "Ours, failure-aware"
OURS = "Health- and velocity-aware reshaping (ours)"


def main():
    md = ["# Experiment 202: defects the sensor misses on the 30 x 60 chip (3 % of working electrodes)", "",
          "| track | ours | failure-aware | health-aware A* | Shiro 2022 | A* | ours minus health-aware A* | failure-aware minus ours |",
          "|---|---|---|---|---|---|---|---|"]
    for base in ("V-soft-elfar-30x60", "V-hard-elfar-30x60"):
        rows, _ = e34.single_long(base, routers=ROUTERS[:5])
        p = os.path.join(OUT, f"{base}_long.csv")
        e34.write_long(p, rows)
        tiers = scoring.tiers_from_results(scoring.load(p), 1.5)
        for tr in (base, base + "-h03"):
            rows, _ = e34.single_long(tr, routers=ROUTERS)
            p = os.path.join(OUT, f"{tr}_hid_long.csv")
            e34.write_long(p, rows)
            data = scoring.load(p)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            names = data[S[0]]
            H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in names}
            cells = []
            for a, b in ((OURS, "Health-aware A*"), ("Ours, failure-aware", OURS)):
                if a in names and b in names:
                    d = scoring.bootstrap_diff([(scoring.on_time(data[s][a], 1.5), scoring.on_time(data[s][b], 1.5)) for s in S],
                                               n_boot=5000)
                    cells.append(f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
                else:
                    cells.append("")
            md.append(f"| {tr} | " + " | ".join(f"{100 * H[n]:.1f} %" if n in H else "" for n in
                      (OURS, "Ours, failure-aware", "Health-aware A*", "Shiro 2022", "A*")) + " | " + " | ".join(cells) + " |")
    md += ["", "Over a chip's life (10 chips x 1,000 jobs, per-job success):", "",
           "| track | ours | health-aware A* | ours minus health-aware A* (95 % CI, chips ahead) |", "|---|---|---|---|"]
    for tr in ("L-elfar-30x60", "L-elfar-30x60-h03"):
        u, h = (np.load(os.path.join(ROOT, "results", "benchmark", tr, f"{r}.npz"))["success"].mean(1)
                for r in ("hv-reshaping", "health-astar"))
        d = ss.bootstrap_chips([(u, h)])
        md.append(f"| {tr} | {100 * u.mean():.1f} % | {100 * h.mean():.1f} % | "
                  f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}], {(u > h).sum()}/10 |")
    open(os.path.join(OUT, "SUMMARY_hidden_30x60.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
