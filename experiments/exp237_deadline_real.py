"""
Experiment 237: does the realistic boards' lead (Exp 220) hold at other deadlines? Headline on time within ceil(s T),
s = 1.25, 1.5, 2, 3, on V-soft-elfar-real and V-hard-elfar-real (frozen, Exp 220) and their fresh twins (-alt1,
Exp 230); tiers from each set's own five-planner results at that deadline; lead of ours over the next best planner
with a 95 % paired bootstrap CI over tasks. Then the per-setting check (Exp 205) at s = 1.25, 2 and 3.

    python experiments/exp220_realistic_board.py; python experiments/exp230_fresh_real.py   # first
    python experiments/exp237_deadline_real.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp205_per_setting_30x60 as e205                          # noqa: E402

OUT = os.path.join(ROOT, "results", "realistic")
OURS = "Health- and velocity-aware reshaping (ours)"
FILES = [(t, os.path.join(ROOT, "results", "realistic", f"{t}_long.csv")) for t in ("V-soft-elfar-real", "V-hard-elfar-real")] + \
        [(f"{t}-alt1", os.path.join(ROOT, "results", "fresh_task_sets", f"{t}-alt1_long.csv"))
         for t in ("V-soft-elfar-real", "V-hard-elfar-real")]


def main():
    md = ["# Experiment 237: the realistic boards' lead at other deadlines (headline settings at each deadline)", "",
          "| board | deadline | ours | next best | lead (points, 95 % CI) |", "|---|---|---|---|---|"]
    for track, path in FILES:
        data = scoring.load(path)
        for s in (1.25, 1.5, 2.0, 3.0):
            tiers = scoring.tiers_from_results(data, s)
            S = [k for k in sorted(data) if tiers[k] in scoring.HEADLINE_TIERS]
            if not S:
                md.append(f"| {track} | {s:g} T | no medium or hard settings | | |")
                continue
            H = {n: sum(scoring.on_time(data[k][n], s).mean() for k in S) / len(S) for n in data[S[0]]}
            nb = max((n for n in H if n != OURS), key=H.get)
            d = scoring.bootstrap_diff([(scoring.on_time(data[k][OURS], s), scoring.on_time(data[k][nb], s)) for k in S],
                                       n_boot=5000)
            md.append(f"| {track} | {s:g} T | {100 * H[OURS]:.1f} % | {nb} {100 * H[nb]:.1f} % | "
                      f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_deadlines.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))
    e205.OUT = OUT
    for s, tag in ((1.25, "125"), (2.0, "2"), (3.0, "3")):
        e205.main(FILES, f"SUMMARY_per_setting_slack{tag}.md", f"237: ours against each other planner on every single "
                  f"setting, deadline {s:g} T (realistic boards, frozen and fresh)", slack=s)


if __name__ == "__main__":
    main()
