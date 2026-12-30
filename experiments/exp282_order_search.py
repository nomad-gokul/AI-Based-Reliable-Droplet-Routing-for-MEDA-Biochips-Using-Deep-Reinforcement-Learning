"""
Experiment 282: does the order search matter? joint-prioritised-st-1order plans in space and time with one droplet
order only (longest task first); if that order fails it routes the droplets sequentially. Against joint-prioritised-st
(every order) on the realistic tracks with 2 to 6 droplets, M-hard and M-k4; mean on time at the 2 x deadline per
droplet count; one order minus every order, 95 % paired CI over tasks.

    python -m medabench.score --router joint-prioritised-st-1order --track T
    python experiments/exp282_order_search.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "m_hard")
TRACKS = ["M-hard-r-real", "M-hard-r-real-k4", "M-hard-r-real-k56", "M-hard", "M-k4"]
R = ["joint-prioritised-st", "joint-prioritised-st-1order", "seq-hv-reshaping"]
e34.NAMES.update({"joint-prioritised-st": "prioritised in space and time", "joint-prioritised-st-1order": "one order"})


def main():
    md = ["# Experiment 282: the order search in prioritised planning (2 x deadline, mean over settings per droplet count)", "",
          "| track | droplets | every order | one order | difference (95 % CI) | sequential reshaping |",
          "|---|---|---|---|---|---|"]
    for tr in TRACKS:
        rows = e34.multi_long(tr, routers=R)
        p = os.path.join(OUT, f"{tr}_orders_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        a, b = e34.NAMES["joint-prioritised-st"], e34.NAMES["joint-prioritised-st-1order"]
        for k in sorted({x.split("_")[0] for x in data}):
            S = sorted(x for x in data if x.startswith(k + "_"))
            H = {n: 100 * sum(scoring.on_time(data[x][n], 2.0).mean() for x in S) / len(S) for n in data[S[0]]}
            d = scoring.bootstrap_diff([(scoring.on_time(data[x][b], 2.0), scoring.on_time(data[x][a], 2.0)) for x in S], n_boot=5000)
            md.append(f"| {tr} | {k[1:]} | {H[a]:.1f} % | {H[b]:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | "
                      f"{H['Sequential reshaping (ours)']:.1f} % |")
            print(md[-1], flush=True)
    open(os.path.join(OUT, "SUMMARY_order_search.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
