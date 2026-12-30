"""
Experiment 271 (scores): does the 5-node CBS limit, which bounds the joint planning time on the realistic board
(Exp 271 timing), cost on-time deliveries? joint-hv-nodes-5 against joint-hv-reshaping (limit 120) and the sequential
routers on M-hard-r-real and M-hard-r-real-mh; mean on time over all settings at the 2 x deadline, 95 % paired CI.

    python -m medabench.score --router joint-hv-nodes-5 --track M-hard-r-real[-mh]
    python experiments/exp271_joint_n5_scores.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

ROUTERS = ["seq-health-astar", "seq-shiro2022", "seq-hv-reshaping", "joint-hv-reshaping", "joint-hv-nodes-5"]
e34.NAMES.update({"joint-hv-nodes-5": "Joint planning, CBS limit 5"})
OUT = os.path.join(ROOT, "results", "m_hard")
REF = "Joint planning (ours)"
SETS = [("M-hard-r-real-mh", "mean-health model"), ("M-hard-r-real", "Elfar model (Exp 222)")]


def main():
    res = {}
    for tr, _ in SETS:
        rows = e34.multi_long(tr, routers=ROUTERS)
        p = os.path.join(OUT, f"{tr}_n5_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        S = sorted(data)
        for n in data[S[0]]:
            d = scoring.bootstrap_diff([(scoring.on_time(data[s][n], 2.0), scoring.on_time(data[s][REF], 2.0))
                                        for s in S], n_boot=5000)
            h = sum(scoring.on_time(data[s][n], 2.0).mean() for s in S) / len(S)
            res.setdefault(n, {})[tr] = (h, d)
    md = ["# Experiment 271: joint planning with a 5-node CBS limit on the realistic board (2 x deadline, mean over settings)", "",
          "| router | " + " | ".join(lab for _, lab in SETS) + " |", "|---|" + "---|" * len(SETS)]
    for n in sorted(res, key=lambda n: -res[n]["M-hard-r-real-mh"][0]):
        md.append(f"| {n} | " + " | ".join(
            f"{100 * res[n][t][0]:.1f} %" + ("" if n == REF else
                                            f" ({100 * res[n][t][1][0]:+.1f} [{100 * res[n][t][1][1]:+.1f}, {100 * res[n][t][1][2]:+.1f}])")
            for t, _ in SETS) + " |")
    md += ["", "Brackets: minus joint planning (ours), 95 % paired bootstrap CI over tasks."]
    open(os.path.join(OUT, "SUMMARY_multi_real_n5.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
