"""
Experiment 217: is there room above ours when faults are clustered? The deadline-aware DP (the on-time optimum for a
fixed chip, Exp 56) scored with the benchmark's dice on V-soft and V-soft-elfar with scattered faults and 2 x 2 / 4 x 4
clusters; headline settings from each set's five-planner results (Exps 210, 212). Reports the optimum, ours and
health-aware A*, ours' share of the optimum and of the headroom above health-aware A*.

    python -m medabench.score --router deadline-dp --track V-soft-c2|V-soft-c4|V-soft-elfar-c4
    python experiments/exp217_optimum_clusters.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "clusters")
FIVE = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]
e34.NAMES.setdefault("deadline-dp", "Deadline-aware DP (optimum)")
OPT, OURS, HA = e34.NAMES["deadline-dp"], e34.NAMES["hv-reshaping"], e34.NAMES["health-astar"]


def main():
    md = ["# Experiment 217: the on-time optimum with clustered faults (v1.0 dice, headline settings)", "",
          "| board | faults | optimum | ours | health-aware A* | ours / optimum | ours' share of the headroom over health-aware A* |",
          "|---|---|---|---|---|---|---|"]
    for tr, lab in (("V-soft", "scattered"), ("V-soft-c2", "2 x 2"), ("V-soft-c4", "4 x 4"),
                    ("V-soft-elfar", "scattered"), ("V-soft-elfar-c4", "4 x 4")):
        rows, _ = e34.single_long(tr, routers=FIVE)
        p = os.path.join(OUT, f"{tr}_opt5_long.csv")
        e34.write_long(p, rows)
        tiers = scoring.tiers_from_results(scoring.load(p), 1.5)
        rows, _ = e34.single_long(tr, routers=["deadline-dp", "hv-reshaping", "health-astar"])
        p = os.path.join(OUT, f"{tr}_opt_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in (OPT, OURS, HA)}
        base = tr.split("-c")[0]
        md.append(f"| {base} | {lab} | {100 * H[OPT]:.1f} % | {100 * H[OURS]:.1f} % | {100 * H[HA]:.1f} % | "
                  f"{100 * H[OURS] / H[OPT]:.0f} % | {100 * (H[OURS] - H[HA]) / (H[OPT] - H[HA]):.0f} % |")
    open(os.path.join(OUT, "SUMMARY_optimum.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
