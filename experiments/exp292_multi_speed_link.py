"""
Experiment 292: several droplets with a weaker shape-speed link. M-hard-r-real-o6 is M-hard-r-real (Exp 222)
with 6 extra time steps on every move and reshape (Exp 291) and two, four and six droplets, 20 tasks per level, frozen. The planner in space and time over droplet orders
(joint-prioritised-st, Exp 280) against the sequential routers; mean on time over the settings of each droplet count at
the 2 x deadline, 95 % paired CI.

    python -m medabench.score --router R --track M-hard-r-real-o6
        (R = seq-hv-reshaping, seq-shiro2022, seq-health-astar, joint-prioritised-st)
    python experiments/exp292_multi_speed_link.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

ROUTERS = ["seq-health-astar", "seq-shiro2022", "seq-hv-reshaping", "joint-prioritised-st-rot"]
e34.NAMES.update({"joint-prioritised-st-rot": "Planning in time (ours)"})
OUT = os.path.join(ROOT, "results", "m_hard")
REF = "Planning in time (ours)"
SETS = [("M-hard-r-real-k56", "5 and 6 droplets")]


def main():
    tr = "M-hard-r-real-o6"
    rows = e34.multi_long(tr, routers=ROUTERS)
    p = os.path.join(OUT, f"{tr}_long.csv")
    e34.write_long(p, rows)
    data = scoring.load(p)
    ks = sorted({s.split("_")[0] for s in data})
    md = ["# Experiment 292: several droplets with a weaker shape-speed link (2 x deadline, mean over settings)", "",
          "| router | " + " | ".join(f"{k[1:]} droplets" for k in ks) + " |", "|---|" + "---|" * len(ks)]
    names = list(data[next(iter(data))])
    cells = {n: [] for n in names}
    for k in ks:
        S = sorted(s for s in data if s.startswith(k + "_"))
        for n in names:
            h = sum(scoring.on_time(data[s][n], 2.0).mean() for s in S) / len(S)
            if n == REF:
                cells[n].append(f"{100 * h:.1f} %")
                continue
            d = scoring.bootstrap_diff([(scoring.on_time(data[s][n], 2.0), scoring.on_time(data[s][REF], 2.0)) for s in S],
                                       n_boot=5000)
            cells[n].append(f"{100 * h:.1f} % ({100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}])")
    for n in sorted(names, key=lambda n: n != REF):
        md.append(f"| {n} | " + " | ".join(cells[n]) + " |")
    md += ["", "Brackets: minus planning in time (ours), 95 % paired bootstrap CI over tasks."]
    open(os.path.join(OUT, "SUMMARY_multi_real_o6.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
