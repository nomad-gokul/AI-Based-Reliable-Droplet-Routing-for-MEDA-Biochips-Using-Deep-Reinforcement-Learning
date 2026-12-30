"""
Experiment 281: Exp 280 on the other multi-droplet tracks, where CBS solves more of the tasks (30 x 30, mean-health
and walled, the original multi-droplet track, four droplets on 30 x 30, 30 x 60, the realistic board under the
mean-health model). joint-prioritised-st (no CBS nodes) against joint-hv-reshaping (CBS limit 120); mean on time over
all settings at the 2 x deadline; prioritised minus joint, 95 % paired CI over tasks.

    python -m medabench.score --router joint-prioritised-st --track T
    python experiments/exp281_prioritised_st_all.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "m_hard")
TRACKS = ["multi-droplet", "M-hard", "M-hard-r", "M-k4", "M-hard-r-30x60", "M-hard-r-real-mh", "M-hard-r-real"]
R = ["joint-hv-reshaping", "joint-prioritised-st", "seq-hv-reshaping"]
e34.NAMES.update({"joint-prioritised-st": "prioritised in space and time"})


def main():
    md = ["# Experiment 281: prioritised planning in space and time against CBS joint planning (2 x deadline, mean over settings)", "",
          "| track | joint planning (CBS 120) | prioritised in space and time | difference (95 % CI) | sequential reshaping |",
          "|---|---|---|---|---|"]
    for tr in TRACKS:
        rows = e34.multi_long(tr, routers=R)
        p = os.path.join(OUT, f"{tr}_pst_all_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        S = sorted(data)
        a, b = e34.NAMES["joint-hv-reshaping"], e34.NAMES["joint-prioritised-st"]
        H = {n: 100 * sum(scoring.on_time(data[x][n], 2.0).mean() for x in S) / len(S) for n in data[S[0]]}
        d = scoring.bootstrap_diff([(scoring.on_time(data[x][b], 2.0), scoring.on_time(data[x][a], 2.0)) for x in S], n_boot=5000)
        md.append(f"| {tr} | {H[a]:.1f} % | {H[b]:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | "
                  f"{H['Sequential reshaping (ours)']:.1f} % |")
        print(md[-1], flush=True)
    open(os.path.join(OUT, "SUMMARY_prioritised_st_all.md"), "w").write("\n".join(md) + "\n")


if __name__ == "__main__":
    main()
