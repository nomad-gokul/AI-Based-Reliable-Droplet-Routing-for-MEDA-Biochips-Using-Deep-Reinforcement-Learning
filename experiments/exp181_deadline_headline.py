"""
Experiment 181: Exps 132 and 144 measured the lead by deadline over every task some router meets at that deadline.
Here the same deadlines (s = 1.25, 1.5, 2, 3 times the least time T) on v1.0's own measure: tiers from each deadline's
results, headline = medium + hard tiers, lead of ours over the next best router, paired bootstrap 95 % CI. Five
planners on V-soft, V-hard (30, 60, 90) and V-soft-elfar, V-hard-elfar (30, 60).

    python experiments/exp127_large_single.py; python experiments/exp140_elfar_large.py   # first (long CSVs)
    python experiments/exp181_deadline_headline.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import scoring                                      # noqa: E402

RES = os.path.join(ROOT, "results", "chip_size")
OURS = "Health- and velocity-aware reshaping (ours)"
SLACK = (1.25, 1.5, 2.0, 3.0)
TRACKS = ["V-soft", "V-soft-s60", "V-soft-s90", "V-hard", "V-hard-s60", "V-hard-s90", "V-soft-elfar",
          "V-soft-elfar-s60", "V-hard-elfar", "V-hard-elfar-s60"]


def lead(data, s):
    tiers = scoring.tiers_from_results(data, s)
    S = [k for k in sorted(data) if tiers[k] in scoring.HEADLINE_TIERS]
    if not S:
        return None, 0
    names = list(data[S[0]])
    head = {n: sum(scoring.on_time(data[k][n], s).mean() for k in S) / len(S) for n in names}
    other = max((n for n in names if n != OURS), key=head.get)
    d = scoring.bootstrap_diff([(scoring.on_time(data[k][OURS], s), scoring.on_time(data[k][other], s)) for k in S],
                               n_boot=5000)
    return (d, other.split(" (")[0]), len(S)


def main():
    md = ["# Experiment 181: lead by deadline on v1.0's headline (tiers from each deadline's results)", "",
          "| track | " + " | ".join(f"s = {s:g}" for s in SLACK) + " |", "|---|" + "---|" * len(SLACK)]
    for tr in TRACKS:
        data = scoring.load(os.path.join(RES, f"{tr}_long.csv"))
        cells = []
        for s in SLACK:
            r, n = lead(data, s)
            cells.append("no medium or hard setting" if r is None else
                         f"{100 * r[0][0]:+.1f} [{100 * r[0][1]:+.1f}, {100 * r[0][2]:+.1f}] vs {r[1]} ({n} settings)")
        md.append(f"| {tr} | " + " | ".join(cells) + " |")
    open(os.path.join(RES, "SUMMARY_deadline_headline.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
