"""
Experiment 280: is conflict-based search needed? joint-prioritised-st is the joint planner with no CBS nodes: it goes
straight to prioritised planning in space and time over droplet orders, executed with the action dependency graph.
Against joint-hv-nodes-5 on M-hard-r-real (2, 3 droplets), M-hard-r-real-k4 and M-hard-r-real-k56 (5, 6); mean on time
over the settings of each droplet count at the 2 x deadline; minus joint-hv-nodes-5, 95 % paired CI over tasks.

    python -m medabench.score --router joint-prioritised-st --track T   (T = the three tracks)
    python experiments/exp280_prioritised_st.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "m_hard")
R = ["joint-hv-nodes-5", "joint-prioritised-st", "seq-hv-reshaping"]
e34.NAMES.update({"joint-hv-nodes-5": "joint, CBS limit 5", "joint-prioritised-st": "prioritised in space and time"})


def main():
    md = ["# Experiment 280: prioritised planning in space and time without CBS (2 x deadline, mean over settings)", "",
          "| droplets | joint, CBS limit 5 | prioritised in space and time | difference (95 % CI) | sequential reshaping |",
          "|---|---|---|---|---|"]
    for tr in ("M-hard-r-real", "M-hard-r-real-k4", "M-hard-r-real-k56"):
        rows = e34.multi_long(tr, routers=R)
        p = os.path.join(OUT, f"{tr}_pst_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        for k in sorted({x.split("_")[0] for x in data}):
            S = sorted(x for x in data if x.startswith(k + "_"))
            H = {n: 100 * sum(scoring.on_time(data[x][n], 2.0).mean() for x in S) / len(S) for n in data[S[0]]}
            a, b = e34.NAMES["joint-hv-nodes-5"], e34.NAMES["joint-prioritised-st"]
            d = scoring.bootstrap_diff([(scoring.on_time(data[x][b], 2.0), scoring.on_time(data[x][a], 2.0)) for x in S], n_boot=5000)
            md.append(f"| {k[1:]} | {H[a]:.1f} % | {H[b]:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | "
                      f"{H['Sequential reshaping (ours)']:.1f} % |")
    open(os.path.join(OUT, "SUMMARY_prioritised_st.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
