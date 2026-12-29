"""
Experiment 160: a per-electrode Bayesian belief in sensor-missed defects (hv-defect-posterior) on Exp 159's tracks,
and on the defect-free boards (to check it costs nothing there).

Exp 159: defects the sensor misses. V-soft-elfar-h03 and V-hard-elfar-h03: the Elfar-model boards with 3 % of
the working electrodes dead (true health 0) but reading as before (start and goal footprints excluded). v1.0
scoring on the unbiased board's headline settings. Routers: the published planners, ours, and hv-failaware (ours
marking an electrode set dead after a run of failures that the planned probability makes unlikely).

    python -m medabench.score --router R --track V-<soft|hard>-elfar-h03
    python experiments/exp160_defect_posterior.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "stale_health")
ROUTERS = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping", "hv-failaware", "hv-defect-posterior"]
e34.NAMES["hv-defect-posterior"] = "Ours, defect posterior"
e34.NAMES["hv-failaware"] = "Ours, failure-aware"
OURS = "Health- and velocity-aware reshaping (ours)"


def main():
    md = ["# Experiment 160: a per-electrode defect belief (3 % sensor-missed defects, and none)", "",
          "| track | ours | defect posterior | health-aware A* | posterior minus ours | posterior minus health-aware A* |",
          "|---|---|---|---|---|---|"]
    for base in ("V-soft-elfar", "V-hard-elfar"):
        rows, _ = e34.single_long(base, routers=ROUTERS[:5])
        p = os.path.join(OUT, f"{base}_long.csv")
        e34.write_long(p, rows)
        tiers = scoring.tiers_from_results(scoring.load(p), 1.5)
        for tr in (base, base + "-h03"):
            rows, _ = e34.single_long(tr, routers=ROUTERS)
            p = os.path.join(OUT, f"{tr}_post_long.csv")
            e34.write_long(p, rows)
            data = scoring.load(p)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            names = data[S[0]]
            H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in names}
            cells = []
            for a, b in (("Ours, defect posterior", OURS), ("Ours, defect posterior", "Health-aware A*")):
                if a in names and b in names:
                    d = scoring.bootstrap_diff([(scoring.on_time(data[s][a], 1.5), scoring.on_time(data[s][b], 1.5)) for s in S],
                                               n_boot=5000)
                    cells.append(f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
                else:
                    cells.append("")
            md.append(f"| {tr} | " + " | ".join(f"{100 * H[n]:.1f} %" if n in H else "" for n in
                      (OURS, "Ours, defect posterior", "Health-aware A*")) + " | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_defect_posterior.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
