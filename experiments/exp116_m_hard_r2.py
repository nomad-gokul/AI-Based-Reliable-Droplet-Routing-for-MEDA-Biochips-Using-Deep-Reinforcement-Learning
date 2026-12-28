"""
Experiment 116: track M-hard-r2: M-hard-r with walls at 10 and 12 % (a task where some droplet's goal
cannot be reached is redrawn; routable M-hard tasks are kept unchanged). v1.0 multi-droplet scoring (2 x deadline,
tiers from the best router, headline = medium + hard), against joint planning.

    python -m medabench.score --router R --track M-hard-r2   (for every router below)
    python experiments/exp116_m_hard_r2.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

ROUTERS = ["seq-health-astar", "seq-shiro2022", "seq-hv-reshaping", "joint-fixed-shape", "joint-hv-nodes-5",
           "joint-hv-reshaping", "joint-on-time-fast"]
e34.NAMES.update({"joint-fixed-shape": "Joint planning, fixed shape (ablation)",
                  "joint-hv-nodes-5": "Joint planning, CBS limit 5",
                  "joint-on-time-fast": "Joint-on-time, CBS limit 5"})
OUT = os.path.join(ROOT, "results", "m_hard")


def main():
    rows = e34.multi_long("M-hard-r2", routers=ROUTERS)
    p = os.path.join(OUT, "M-hard-r2_long.csv")
    e34.write_long(p, rows)
    data = scoring.load(p)
    ref, tiers, per, board = scoring.score(data, "Joint planning (ours)", 2.0)
    md = [e34.fmt_board(ref, board, "Track M-hard-r2", 2.0), "",
          "Tiers: " + ", ".join(f"{s} {t}" for s, t in sorted(tiers.items()))]
    S = sorted(data)
    names = list(data[S[0]])
    md += ["", "On time per setting :",
           "", "| setting | " + " | ".join(names) + " |", "|---|" + "---|" * len(names)]
    for s in S:
        md.append(f"| {s} | " + " | ".join(f"{100 * scoring.on_time(data[s][n], 2.0).mean():.1f}" for n in names) + " |")
    md += ["", "Mean over all settings, against joint planning (95 % paired CI):", ""]
    for n in names:
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][n], 2.0), scoring.on_time(data[s][ref], 2.0)) for s in S],
                                   n_boot=5000)
        h = sum(scoring.on_time(data[s][n], 2.0).mean() for s in S) / len(S)
        md.append(f"- {n}: {100 * h:.1f} %, {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
    open(os.path.join(OUT, "SUMMARY_M-hard-r2.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
