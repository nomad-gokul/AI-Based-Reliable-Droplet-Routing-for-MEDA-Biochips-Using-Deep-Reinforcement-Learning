"""
Experiment 210 (and 211 on 30 x 60): dead electrodes in aligned 2 x 2 clusters of the same density (Elfar et al., TCAD 2022 Sec. VII)
instead of scattered ones, on V-soft, V-hard, V-soft-elfar and V-hard-elfar (-c2: same starts, goals and wear;
least times recomputed), the five planners, v1.0 scoring with tiers from each set's own results. Reports
each router's headline on both sets, Kendall's tau between the two orders, and our lead over the next best router.

    python -m medabench.score --router R --track V-<soft|hard>[-elfar]-c2
        (R = hv-reshaping, health-astar, shiro2022, astar, keszocze2017; also V-<soft|hard>[-elfar]-30x60-c2)
    python experiments/exp210_clusters.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402
from exp41_fresh_task_sets import kendall                        # noqa: E402

OUT = os.path.join(ROOT, "results", "clusters")
BASES = ("V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar", "V-soft-30x60", "V-hard-30x60", "V-soft-elfar-30x60",
         "V-hard-elfar-30x60")
ROUTERS = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]


def main():
    md = ["# Experiment 210: 2 x 2 fault clusters", ""]
    for base in BASES:
        heads, orders, leads = {}, [], []
        for track in (base, f"{base}-c2"):
            rows, _ = e34.single_long(track, routers=ROUTERS)
            p = os.path.join(OUT, f"{track}_long.csv")
            e34.write_long(p, rows)
            data = scoring.load(p)
            _, tiers, _, board = scoring.score(data, "Health-aware A*", 1.5, n_boot=5000)
            B = {r["router"]: r["headline_on_time"] for r in board}
            for n, v in B.items():
                heads.setdefault(n, []).append(v)
            order = sorted(B, key=lambda n: -B[n])
            orders.append(order)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            hv = e34.NAMES["hv-reshaping"]
            second = order[1] if order[0] == hv else order[0]
            leads.append((second, scoring.bootstrap_diff(
                [(scoring.on_time(data[s][hv], 1.5), scoring.on_time(data[s][second], 1.5)) for s in S], n_boot=5000)))
        md += [f"## {base}", "", "| router | scattered (frozen) | 2 x 2 clusters |", "|---|---|---|"]
        for n in orders[0]:
            md.append(f"| {n} | " + " | ".join(f"{100 * v:.1f} %" for v in heads[n]) + " |")
        md += ["", f"Kendall tau scattered vs clustered: {kendall(orders[0], orders[1]):.2f}",
               "Lead of our router over the next best: " + "; ".join(
                   f"{name}: {100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}] vs {sec}"
                   for name, (sec, v) in zip(["scattered", "clustered"], leads)), ""]
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))
    import exp205_per_setting_30x60 as e205                      # the per-setting check of Exp 205 on the -c2 boards
    e205.OUT = OUT
    e205.main([(f"{b}-c2", os.path.join(OUT, f"{b}-c2_long.csv")) for b in BASES],
              "SUMMARY_per_setting.md", "210: ours against each other planner on every single setting (2 x 2 fault clusters)")


if __name__ == "__main__":
    main()
