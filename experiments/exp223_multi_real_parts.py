"""
Experiment 223: which realistic option makes M-hard-r-real easier (Exp 222)? M-hard-r-elfar-30x60 with only the diagonal
rule (-ds) and with only the 2 x 2 walls (-c2), joint planning and sequential reshaping; mean on time over all
settings at the 2 x deadline, joint minus sequential with a 95 % paired CI.

    python -m medabench.score --router R --track M-hard-r-elfar-30x60-ds|-c2   (R = joint-hv-reshaping, seq-hv-reshaping)
    python experiments/exp223_multi_real_parts.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "m_hard")
R = ["seq-hv-reshaping", "joint-hv-reshaping"]
J, Q = "Joint planning (ours)", "Sequential reshaping (ours)"


def main():
    md = ["# Experiment 223: the parts of M-hard-r-real (2 x deadline, mean over settings)", "",
          "| track | joint planning | sequential reshaping | joint minus sequential |", "|---|---|---|---|"]
    for tr, lab in (("M-hard-r-elfar-30x60", "neither option"), ("M-hard-r-elfar-30x60-ds", "diagonal rule only"),
                    ("M-hard-r-elfar-30x60-c2", "2 x 2 walls only"), ("M-hard-r-real", "both")):
        rows = e34.multi_long(tr, routers=R)
        p = os.path.join(OUT, f"{tr}_parts_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        S = sorted(data)
        h = {n: sum(scoring.on_time(data[s][n], 2.0).mean() for s in S) / len(S) for n in (J, Q)}
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][J], 2.0), scoring.on_time(data[s][Q], 2.0)) for s in S],
                                   n_boot=5000)
        md.append(f"| {tr} ({lab}) | {100 * h[J]:.1f} % | {100 * h[Q]:.1f} % | "
                  f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_multi_real_parts.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
