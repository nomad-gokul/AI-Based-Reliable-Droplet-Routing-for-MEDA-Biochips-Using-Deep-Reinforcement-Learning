"""
Experiment 219: on the boards with a wrong move model (true step success p ** 0.7 or p ** 1.5 while the routers plan
with p; Exp 178), how much better is ours when told the true model (hv-known-mean-k07 / -k15: plans with p ** k on the mean-health model)? Headline settings
from each board's five-planner results (Exp 178); ours, the oracle, and the best other planner; paired task bootstrap.

    python -m medabench.score --router hv-known-mean-k07 --track V-<soft|hard>-m07
    python -m medabench.score --router hv-known-mean-k15 --track V-<soft|hard>-m15
    python experiments/exp219_known_model_boards.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "stale_health")
FIVE = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]
OURS = e34.NAMES["hv-reshaping"]


def main():
    md = ["# Experiment 219: ours told the true move model, on the wrong-model boards (v1.0 headline)", "",
          "| board | ours | ours, told the true model | best other | oracle minus ours | ours minus best other | oracle minus best other |",
          "|---|---|---|---|---|---|---|"]
    for b in ("V-soft", "V-hard"):
        for sfx in ("m07", "m15"):
            tr, kn = f"{b}-{sfx}", f"hv-known-mean-k{sfx[1:]}"
            e34.NAMES[kn] = "Ours, told the true model"
            rows, _ = e34.single_long(tr, routers=FIVE + [kn])
            p = os.path.join(OUT, f"{tr}_known_long.csv")
            e34.write_long(p, rows)
            data = scoring.load(p)
            five = {s: {n: v for n, v in data[s].items() if n != "Ours, told the true model"} for s in data}
            tiers = scoring.tiers_from_results(five, 1.5)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in data[S[0]]}
            best = max((n for n in H if n not in (OURS, "Ours, told the true model")), key=H.get)
            cells = []
            for a, c in (("Ours, told the true model", OURS), (OURS, best), ("Ours, told the true model", best)):
                d = scoring.bootstrap_diff([(scoring.on_time(data[s][a], 1.5), scoring.on_time(data[s][c], 1.5)) for s in S],
                                           n_boot=5000)
                cells.append(f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]")
            md.append(f"| {tr} | {100 * H[OURS]:.1f} % | {100 * H['Ours, told the true model']:.1f} % | {best}: "
                      f"{100 * H[best]:.1f} % | " + " | ".join(cells) + " |")
    open(os.path.join(OUT, "SUMMARY_known_model_boards.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
