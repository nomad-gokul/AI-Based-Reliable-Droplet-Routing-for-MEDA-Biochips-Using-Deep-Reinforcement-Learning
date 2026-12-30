"""
Experiment 284: the multi-droplet headline uses the 2 x deadline. Does the lead hold at tighter and looser deadlines?
From the stored realistic-board results with 2 to 6 droplets (Exps 271, 273, 274; joint planning with the 5-node CBS
limit against the sequential routers): mean on time over the settings of each droplet count at 1.25, 1.5, 2 and 3 x the
least time; joint minus sequential reshaping (ours) and minus Shiro 2022, 95 % paired CI over tasks.

    python experiments/exp284_multi_deadlines.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import scoring                                     # noqa: E402

OUT = os.path.join(ROOT, "results", "m_hard")
FILES = ["M-hard-r-real_n5_long.csv", "M-hard-r-real-k4_long.csv", "M-hard-r-real-k56_long.csv"]
J, SEQ, SH = "Joint planning, CBS limit 5", "Sequential reshaping (ours)", "Shiro 2022 (sequential)"


def main():
    md = ["# Experiment 284: the multi-droplet lead at other deadlines (realistic board, mean over settings)", "",
          "| droplets | deadline | joint | sequential reshaping | joint minus it | Shiro 2022 | joint minus it |",
          "|---|---|---|---|---|---|---|"]
    for f in FILES:
        d = scoring.load(os.path.join(OUT, f))
        for k in sorted({x.split("_")[0] for x in d}):
            S = sorted(x for x in d if x.startswith(k + "_"))
            for sl in (1.25, 1.5, 2.0, 3.0):
                H = {n: 100 * sum(scoring.on_time(d[x][n], sl).mean() for x in S) / len(S) for n in (J, SEQ, SH)}
                cells = []
                for o in (SEQ, SH):
                    c = scoring.bootstrap_diff([(scoring.on_time(d[x][J], sl), scoring.on_time(d[x][o], sl)) for x in S], n_boot=5000)
                    cells.append(f"{H[o]:.1f} % | {100 * c[0]:+.1f} [{100 * c[1]:+.1f}, {100 * c[2]:+.1f}]")
                md.append(f"| {k[1:]} | {sl:g} T | {H[J]:.1f} % | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_multi_deadlines.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
