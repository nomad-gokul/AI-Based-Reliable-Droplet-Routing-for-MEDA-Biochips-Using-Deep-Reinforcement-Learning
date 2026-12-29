"""
Experiment 192: anchored reshapes. In the benchmark's move model a reshape may move each edge of the droplet by one
electrode, so it can also shift the droplet (Exp 191 shows how far that goes when reshapes are cheap). Here a reshape
must keep the droplet's centre within half a cell (-ra: same tasks, least times recomputed): V-soft, V-hard and the
two Elfar boards with the five planners, and chip life on L-simple-ra and L-elfar-ra.

    python -m medabench.score --router R --track V-<soft|hard>[-elfar]-ra   (R = hv-reshaping, health-astar, shiro2022, astar, keszocze2017)
    python -m medabench.score --router R --track L-<simple|elfar>-ra        (R = hv-reshaping, health-astar, shiro2022)
    python experiments/exp192_reshape_anchor.py
"""
import itertools
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "chip_size")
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
    md = ["# Experiment 192: anchored reshapes (a reshape keeps the centre within half a cell)", ""]
    for base in ["V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar"]:
        sets = [base, f"{base}-ra"]
        heads, orders, leads = {}, [], []
        for track in sets:
            rows, _ = e34.single_long(track, routers=ROUTERS)
            p = os.path.join(OUT, f"{track}_ra_long.csv")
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
        md += [f"## {base}", "", "| router | free reshapes (frozen) | anchored reshapes |", "|---|---|---|"]
        for n in orders[0]:
            md.append(f"| {n} | " + " | ".join(f"{100 * v:.1f} %" for v in heads[n]) + " |")
        md += ["", "Kendall tau against the frozen board: " + f"{kendall(orders[0], orders[1]):.2f}",
               "Lead of our router over the next best: " + "; ".join(
                   f"{name}: {100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}] vs {sec}"
                   for name, (sec, v) in zip(["free", "anchored"], leads)), ""]
    from medaroute import seq_scoring as ss
    md += ["## Chip life (10 chips x 1,000 jobs, per-job success)", "",
           "| track | ours | health-aware A* | Shiro 2022 | ours minus health-aware A* (95 % CI, chips ahead) |",
           "|---|---|---|---|---|"]
    for t in ("L-simple", "L-simple-ra", "L-elfar", "L-elfar-ra"):
        S = {r: np.load(os.path.join(ROOT, "results", "benchmark", t, f"{r}.npz"))["success"].mean(1)
             for r in ("hv-reshaping", "health-astar", "shiro2022")}
        d = ss.bootstrap_chips([(S["hv-reshaping"], S["health-astar"])])
        md.append(f"| {t} | {100 * S['hv-reshaping'].mean():.1f} % | {100 * S['health-astar'].mean():.1f} % | "
                  f"{100 * S['shiro2022'].mean():.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}], "
                  f"{(S['hv-reshaping'] > S['health-astar']).sum()}/10 |")
    open(os.path.join(OUT, "SUMMARY_reshape_anchor.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
