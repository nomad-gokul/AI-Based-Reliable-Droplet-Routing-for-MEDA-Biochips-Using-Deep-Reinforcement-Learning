"""
Experiment 222: several droplets with every realism option. M-hard-r-real: M-hard-r-elfar-30x60 (frontier model,
routable tasks only, walls 2-8 %, 2 and 3 droplets; 30 x 60, 50 tasks per setting) with h + w diagonals and walls in
2 x 2 clusters. Mean on time over all settings at the 2 x deadline, against joint planning, 95 % paired CI, next to
M-hard-r-elfar-30x60 (Exp 189).

    python -m medabench.score --router R --track M-hard-r-real   (for every router below)
    python experiments/exp222_multi_real.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

ROUTERS = ["seq-health-astar", "seq-shiro2022", "seq-hv-reshaping", "joint-hv-reshaping"]
e34.NAMES.update({"joint-on-time-fast": "Joint-on-time, CBS limit 5"})
OUT = os.path.join(ROOT, "results", "m_hard")
REF = "Joint planning (ours)"
SETS = [("M-hard-r-elfar-30x60", "30 x 60, Elfar model"), ("M-hard-r-real", "+ h + w diagonals, 2 x 2 walls")]


def main():
    res = {}
    for tr, _ in SETS:
        rows = e34.multi_long(tr, routers=ROUTERS)
        p = os.path.join(OUT, f"{tr}_real_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        S = sorted(data)
        for n in data[S[0]]:
            d = scoring.bootstrap_diff([(scoring.on_time(data[s][n], 2.0), scoring.on_time(data[s][REF], 2.0))
                                        for s in S], n_boot=5000)
            h = sum(scoring.on_time(data[s][n], 2.0).mean() for s in S) / len(S)
            res.setdefault(n, {})[tr] = (h, d)
    md = ["# Experiment 222: several droplets with every realism option (M-hard-r-real, 2 x deadline, mean over settings)", "",
          "| router | " + " | ".join(lab for _, lab in SETS) + " |", "|---|" + "---|" * len(SETS)]
    for n in sorted(res, key=lambda n: -res[n]["M-hard-r-elfar-30x60"][0]):
        md.append(f"| {n} | " + " | ".join(
            f"{100 * res[n][t][0]:.1f} %" + ("" if n == REF else
                                            f" ({100 * res[n][t][1][0]:+.1f} [{100 * res[n][t][1][1]:+.1f}, {100 * res[n][t][1][2]:+.1f}])")
            for t, _ in SETS) + " |")
    md += ["", "Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks."]
    open(os.path.join(OUT, "SUMMARY_multi_real.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
