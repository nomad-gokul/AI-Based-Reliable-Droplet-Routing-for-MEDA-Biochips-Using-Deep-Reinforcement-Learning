"""
Experiment 234: is there room above ours on the most realistic boards (Exp 220)? The deadline-aware DP (the on-time
optimum for a fixed chip, Exp 56) scored with the benchmark's dice on V-soft-elfar-real and V-hard-elfar-real;
headline settings from each board's five-planner results (Exp 220). Reports the optimum, ours, the best other
planner, ours' share of the optimum and of the headroom above the best other planner.

    python -m medabench.score --router deadline-dp --track V-soft-elfar-real|V-hard-elfar-real
    python experiments/exp234_optimum_real.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "realistic")
FIVE = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]
e34.NAMES.setdefault("deadline-dp", "Deadline-aware DP (optimum)")
OPT, OURS = e34.NAMES["deadline-dp"], e34.NAMES["hv-reshaping"]


def main():
    md = ["# Experiment 234: the on-time optimum on the most realistic boards (v1.0 dice, headline settings)", "",
          "| board | optimum | ours | best other | ours / optimum | ours' share of the headroom over the best other |",
          "|---|---|---|---|---|---|"]
    for tr in ("V-soft-elfar-real", "V-hard-elfar-real"):
        tiers = scoring.tiers_from_results(scoring.load(os.path.join(OUT, f"{tr}_long.csv")), 1.5)
        rows, _ = e34.single_long(tr, routers=["deadline-dp"] + FIVE)
        p = os.path.join(OUT, f"{tr}_opt_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S)
             for n in [OPT] + [e34.NAMES[r] for r in FIVE]}
        oth = max((n for n in H if n not in (OPT, OURS)), key=H.get)
        md.append(f"| {tr} | {100 * H[OPT]:.1f} % | {100 * H[OURS]:.1f} % | {oth} {100 * H[oth]:.1f} % | "
                  f"{100 * H[OURS] / H[OPT]:.0f} % | {100 * (H[OURS] - H[oth]) / (H[OPT] - H[oth]):.0f} % |")
    open(os.path.join(OUT, "SUMMARY_optimum.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
