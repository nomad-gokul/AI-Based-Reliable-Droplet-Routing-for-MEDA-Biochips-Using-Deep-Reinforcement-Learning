"""
Experiment 218: how much do sensor-missed defects cost, against a router that could see them? V-soft-elfar-h03 and
V-hard-elfar-h03 (3 % of working electrodes dead but reading as before, Exp 159) against the oracle boards -h03k:
the same chips, tasks and defects, but the sensor reads the defects as dead. Headline settings of the board without
defects (Exp 159's rule); ours, health-aware A* and Shiro 2022; paired task bootstrap.

    python -m medabench.score --router R --track V-<soft|hard>-elfar-h03k   (R = hv-reshaping, health-astar, shiro2022)
    python experiments/exp218_hidden_oracle.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "stale_health")
R = ["hv-reshaping", "health-astar", "shiro2022"]
N = [e34.NAMES[r] for r in R]


def main():
    md = ["# Experiment 218: sensor-missed defects against an oracle that sees them (3 % of working electrodes)", "",
          "| board | router | no defects | defects missed | defects seen (oracle) | cost of missing them (seen minus missed) |",
          "|---|---|---|---|---|---|"]
    for base in ("V-soft-elfar", "V-hard-elfar"):
        tiers = scoring.tiers_from_results(scoring.load(os.path.join(OUT, f"{base}_long.csv")), 1.5)
        D = {}
        for tr in (base, f"{base}-h03", f"{base}-h03k"):
            rows, _ = e34.single_long(tr, routers=R)
            p = os.path.join(OUT, f"{tr}_orc_long.csv")
            e34.write_long(p, rows)
            D[tr] = scoring.load(p)
        S = [s for s in sorted(D[base]) if tiers[s] in scoring.HEADLINE_TIERS]
        for n in N:
            h = {tr: sum(scoring.on_time(D[tr][s][n], 1.5).mean() for s in S) / len(S) for tr in D}
            d = scoring.bootstrap_diff([(scoring.on_time(D[f"{base}-h03k"][s][n], 1.5),
                                         scoring.on_time(D[f"{base}-h03"][s][n], 1.5)) for s in S], n_boot=5000)
            md.append(f"| {base} | {n} | {100 * h[base]:.1f} % | {100 * h[base + '-h03']:.1f} % | "
                      f"{100 * h[base + '-h03k']:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_hidden_oracle.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
