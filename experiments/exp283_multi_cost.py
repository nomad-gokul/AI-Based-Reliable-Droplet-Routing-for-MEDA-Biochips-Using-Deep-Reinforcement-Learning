"""
Experiment 283: does the multi-droplet planner need our step cost? The same planner (prioritised planning in space and
time over droplet orders, with the dependency graph; joint-prioritised-st) with Shiro et al.'s least-time cost and with
min expected cycles, reshaping allowed, on the realistic tracks with 2 to 6 droplets. Mean on time at the 2 x deadline
per droplet count; each minus ours (expected time), 95 % paired CI over tasks. A task with no joint plan falls back to
sequential reshaping with our cost in every variant.

    python -m medabench.score --router joint-prioritised-st-C --track T   (C = time, health)
    python experiments/exp283_multi_cost.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "m_hard")
TRACKS = ["M-hard-r-real", "M-hard-r-real-k4", "M-hard-r-real-k56"]
R = ["joint-prioritised-st", "joint-prioritised-st-time", "joint-prioritised-st-health", "seq-hv-reshaping"]
e34.NAMES.update({"joint-prioritised-st": "prioritised in space and time", "joint-prioritised-st-time": "least time", "joint-prioritised-st-health": "min expected cycles"})


def main():
    md = ["# Experiment 283: the step cost inside the multi-droplet planner (2 x deadline, mean over settings per droplet count)", "",
          "| track | droplets | ours (expected time) | least time | minus ours | min expected cycles | minus ours |",
          "|---|---|---|---|---|---|---|"]
    for tr in TRACKS:
        rows = e34.multi_long(tr, routers=R)
        p = os.path.join(OUT, f"{tr}_cost_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        a = e34.NAMES["joint-prioritised-st"]
        for k in sorted({x.split("_")[0] for x in data}):
            S = sorted(x for x in data if x.startswith(k + "_"))
            H = {n: 100 * sum(scoring.on_time(data[x][n], 2.0).mean() for x in S) / len(S) for n in data[S[0]]}
            cells = []
            for r in ("joint-prioritised-st-time", "joint-prioritised-st-health"):
                b = e34.NAMES[r]
                d = scoring.bootstrap_diff([(scoring.on_time(data[x][b], 2.0), scoring.on_time(data[x][a], 2.0)) for x in S], n_boot=5000)
                cells.append(f"{H[b]:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
            md.append(f"| {tr} | {k[1:]} | {H[a]:.1f} % | " + " | ".join(cells) + " |")
            print(md[-1], flush=True)
    open(os.path.join(OUT, "SUMMARY_multi_cost.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
