"""
Experiment 212: does the lead depend on how clustered the faults are? V-soft, V-hard and the two Elfar boards with
dead electrodes scattered (frozen), in 2 x 2 blocks (-c2, Exp 210) and in 4 x 4 blocks (-c4) of the same density; five
planners, v1.0 scoring with each set's own tiers. Reports ours, the best other planner and our lead over it with a
95 % paired bootstrap CI on the headline settings.

    python -m medabench.score --router R --track V-<soft|hard>[-elfar]-c4   (R = hv-reshaping, health-astar, shiro2022, astar, keszocze2017)
    python experiments/exp212_cluster_size.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "clusters")
ROUTERS = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]
OURS = e34.NAMES["hv-reshaping"]


def main():
    md = ["# Experiment 212: lead against fault cluster size (same density)", "",
          "| board | cluster | settings | ours | best other | lead (95 % CI) |", "|---|---|---|---|---|---|"]
    for base in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar"):
        for tr, lab in ((base, "1 x 1 (frozen)"), (f"{base}-c2", "2 x 2"), (f"{base}-c4", "4 x 4")):
            rows, _ = e34.single_long(tr, routers=ROUTERS)
            p = os.path.join(OUT, f"{tr}_long.csv")
            e34.write_long(p, rows)
            data = scoring.load(p)
            tiers = scoring.tiers_from_results(data, 1.5)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in data[S[0]]}
            best = max((n for n in H if n != OURS), key=H.get)
            d = scoring.bootstrap_diff([(scoring.on_time(data[s][OURS], 1.5), scoring.on_time(data[s][best], 1.5))
                                        for s in S], n_boot=5000)
            md.append(f"| {base} | {lab} | {len(S)} | {100 * H[OURS]:.1f} % | {best}: {100 * H[best]:.1f} % | "
                      f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_size.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))
    import exp205_per_setting_30x60 as e205                      # the per-setting check of Exp 205 on the -c4 boards
    e205.OUT = OUT
    e205.main([(f"{b}-c4", os.path.join(OUT, f"{b}-c4_long.csv")) for b in ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar")],
              "SUMMARY_per_setting_c4.md", "212: ours against each other planner on every single setting (4 x 4 fault clusters)")


if __name__ == "__main__":
    main()
