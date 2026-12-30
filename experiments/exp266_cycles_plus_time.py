"""
Experiment 266: can the closest prior objective be rescued by adding time to its cost? Exp 265 found that a tiny time
term (ties by time) stops mattering once health varies. Here the step cost is 1 / p + lambda x duration, lambda = 0.1,
0.3, 1, 3, 10 and 30 (abl-health-lin-*), reshaping allowed, on the four realistic boards (V-*-real, V-*-elfar-real). Headline on
time (tiers from the five planners); ours (duration / p) minus each, 95 % paired CI.

    python -m medabench.score --router abl-health-lin-K --track T   (K = 01, 03, 1, 3, 10, 30; T = the four boards)
    python experiments/exp266_cycles_plus_time.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "ablation")
FIVE = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]
LIN = {"abl-health-lin-01": "0.1", "abl-health-lin-03": "0.3", "abl-health-lin-1": "1", "abl-health-lin-3": "3",
       "abl-health-lin-10": "10", "abl-health-lin-30": "30"}
e34.NAMES.update({r: f"cycles + {v} x time" for r, v in LIN.items()})
OURS = e34.NAMES["hv-reshaping"]
ADD = [e34.NAMES[r] for r in LIN]


def main():
    md = ["# Experiment 266: min expected cycles plus lambda x time against ours (headline on time)", "",
          "| board | ours | " + " | ".join(f"lambda {v}" for v in LIN.values()) + " | time only (Shiro 2022) | ours minus the best lambda |",
          "|---|---|" + "---|" * len(LIN) + "---|---|"]
    for tr in ("V-soft-real", "V-hard-real", "V-soft-elfar-real", "V-hard-elfar-real"):
        rows, _ = e34.single_long(tr, routers=FIVE + list(LIN))
        p = os.path.join(OUT, f"{tr}_lin_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        five = {s: {n: v for n, v in data[s].items() if n not in ADD} for s in data}
        tiers = scoring.tiers_from_results(five, 1.5)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        SH = e34.NAMES["shiro2022"]
        H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in [OURS] + ADD + [SH]}
        best = max(ADD, key=H.get)
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][OURS], 1.5), scoring.on_time(data[s][best], 1.5)) for s in S],
                                   n_boot=5000)
        md.append(f"| {tr} | {100 * H[OURS]:.1f} % | " + " | ".join(f"{100 * H[n]:.1f} %" for n in ADD) +
                  f" | {100 * H[SH]:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] ({best.split('+ ')[1]}) |")
    open(os.path.join(OUT, "SUMMARY_cycles_plus_time.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
