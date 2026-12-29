"""
Experiment 124: the frozen Elfar-model boards V-soft-elfar and V-hard-elfar with 3 dice per task (`--die 0/1/2`),
headline levels from the v1.0 tiers of the stored one-die board (Exp 34); paired task bootstrap against health-aware
A*.

    python -m medabench.score --router R --track T --die d   (d = 1, 2)
    python experiments/exp124_elfar_boards_dice.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp34_published_routers as e34                             # noqa: E402
import exp123_routable_dice as e123                               # noqa: E402

OUT = os.path.join(ROOT, "results", "five_dice_board")


def main():
    md = ["# Experiment 124: Elfar-model boards with 3 dice per task (v1.0 headline levels)", "",
          "| track | router | on time | vs health-aware A* |", "|---|---|---|---|"]
    for track in ("V-soft-elfar", "V-hard-elfar"):
        tiers = scoring.tiers_from_results(scoring.load(os.path.join(e34.OUT, f"{track}_long.csv")), 1.5)
        tr = e34.TRACKS[track]
        L = [li for li, b in enumerate(tr.levels) if tiers[f"b{b:.2f}"] in scoring.HEADLINE_TIERS]
        T = e34.least_times_single(track)
        X = {r: e123.on_time(track, r, T)[L] for r in e123.ROUTERS}
        for r in e123.ROUTERS:
            d = scoring.bootstrap_diff([(X[r][k].mean(1), X["health-astar"][k].mean(1)) for k in range(len(L))],
                                       n_boot=5000)
            md.append(f"| {track} | {r} | {100 * X[r].mean():.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, "
                      f"{100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_elfar_3dice.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
