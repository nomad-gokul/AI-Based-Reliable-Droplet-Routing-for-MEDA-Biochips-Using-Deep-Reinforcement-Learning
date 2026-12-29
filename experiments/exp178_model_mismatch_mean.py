"""
Experiment 178: a wrong move model under the mean-health model. V-soft and V-hard with the true step success
p ** 0.7 or p ** 1.5 (-m07, -m15; every router still plans with p), the five planners, v1.0 scoring with each set's
own tiers, against the frozen boards; and chip life on L-simple-m07/-m15 (ours, health-aware A*, Shiro 2022).

    python -m medabench.score --router R --track V-<soft|hard>-<m07|m15>
        (R = hv-reshaping, health-astar, shiro2022, astar, keszocze2017)
    python -m medabench.score --router R --track L-simple-<m07|m15>   (R = hv-reshaping, health-astar, shiro2022)
    python experiments/exp178_model_mismatch_mean.py
"""
import itertools
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
from medaroute import seq_scoring as ss                          # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "stale_health")
ROUTERS = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]


def kendall(a, b):
    pos = {n: i for i, n in enumerate(b)}
    c = d = 0
    for x, y in itertools.combinations(a, 2):
        s = pos[x] < pos[y]
        c += s
        d += not s
    return (c - d) / (c + d)


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 178: a wrong move model, mean-health model (true step success p ** 0.7 / p / p ** 1.5)", ""]
    for base in ["V-soft", "V-hard"]:
        sets = [f"{base}-m07", base, f"{base}-m15"]
        heads, orders, leads = {}, [], []
        for track in sets:
            rows, _ = e34.single_long(track, routers=ROUTERS)
            p = os.path.join(OUT, f"{track}_mm_long.csv")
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
        md += [f"## {base}", "", "| router | p ** 0.7 | p (frozen) | p ** 1.5 |", "|---|---|---|---|"]
        for n in orders[1]:
            md.append(f"| {n} | " + " | ".join(f"{100 * v:.1f} %" for v in heads[n]) + " |")
        md += ["", "Kendall tau against the frozen board: " + ", ".join(f"{kendall(orders[1], o):.2f}" for o in (orders[0], orders[2])),
               "Lead of our router over the next best: " + "; ".join(
                   f"{name}: {100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}] vs {sec}"
                   for name, (sec, v) in zip(["p ** 0.7", "p", "p ** 1.5"], leads)), ""]
    md += ["## Chip life (L-simple, 10 chips x 1,000 jobs, per-job success)", "",
           "| true step success | ours | health-aware A* | Shiro 2022 | ours minus health-aware A* (95 % CI, chips ahead) |",
           "|---|---|---|---|---|"]
    for t, lab in (("L-simple-m07", "p ** 0.7"), ("L-simple", "p"), ("L-simple-m15", "p ** 1.5")):
        S = {r: np.load(os.path.join(ROOT, "results", "benchmark", t, f"{r}.npz"))["success"].mean(1)
             for r in ("hv-reshaping", "health-astar", "shiro2022")}
        d = ss.bootstrap_chips([(S["hv-reshaping"], S["health-astar"])])
        md.append(f"| {lab} | {100 * S['hv-reshaping'].mean():.1f} % | {100 * S['health-astar'].mean():.1f} % | "
                  f"{100 * S['shiro2022'].mean():.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}], "
                  f"{(S['hv-reshaping'] > S['health-astar']).sum()}/10 |")
    open(os.path.join(OUT, "SUMMARY_model_mismatch_mean.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
