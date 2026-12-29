"""
Experiment 203: is the 30 x 60 leaderboard a property of the routers or of its frozen task set? One fresh task set
per board (same generator, seed offset 1 million) for V-soft-30x60, V-hard-30x60, V-soft-elfar-30x60 and
V-hard-elfar-30x60, the five planners, v1.0 scoring with tiers from each set's own results (as Exp 41). Reports
each router's headline on both sets, Kendall's tau between the two orders, and our lead over the next best router.

    python -m medabench.score --router R --track V-<soft|hard>[-elfar]-30x60-alt1
        (R = hv-reshaping, health-astar, shiro2022, astar, keszocze2017)
    python experiments/exp203_fresh_30x60.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402
from exp41_fresh_task_sets import kendall                        # noqa: E402

OUT = os.path.join(ROOT, "results", "fresh_task_sets")
ROUTERS = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]


def main():
    md = ["# Experiment 203: fresh task sets on the 30 x 60 chip", ""]
    for base in ("V-soft-30x60", "V-hard-30x60", "V-soft-elfar-30x60", "V-hard-elfar-30x60"):
        heads, orders, leads = {}, [], []
        for track in (base, f"{base}-alt1"):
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
        md += [f"## {base}", "", "| router | frozen | fresh |", "|---|---|---|"]
        for n in orders[0]:
            md.append(f"| {n} | " + " | ".join(f"{100 * v:.1f} %" for v in heads[n]) + " |")
        md += ["", f"Kendall tau frozen vs fresh: {kendall(orders[0], orders[1]):.2f}",
               "Lead of our router over the next best: " + "; ".join(
                   f"{name}: {100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}] vs {sec}"
                   for name, (sec, v) in zip(["frozen", "fresh"], leads)), ""]
    open(os.path.join(OUT, "SUMMARY_30x60.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
