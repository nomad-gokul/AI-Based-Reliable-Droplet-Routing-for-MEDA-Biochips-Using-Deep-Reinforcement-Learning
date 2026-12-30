"""
Experiment 278 (scores): does the cheaper fallback (joint-hv-nodes-5-fb5k: each failed single-droplet search in the
prioritised fallback capped at 5,000 expansions) cost on-time deliveries? Against joint-hv-nodes-5 on M-hard-r-real (2, 3
droplets), M-hard-r-real-k4 and M-hard-r-real-k56 (5, 6); mean on time over the settings of each droplet count at the
2 x deadline; capped minus uncapped, 95 % paired CI over tasks.

    python -m medabench.score --router joint-hv-nodes-5-fb5k --track T   (T = the three tracks)
    python experiments/exp278_cheaper_fallback_scores.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "m_hard")
R = ["joint-hv-nodes-5", "joint-hv-nodes-5-fb5k", "seq-hv-reshaping"]
e34.NAMES.update({"joint-hv-nodes-5": "joint, CBS limit 5", "joint-hv-nodes-5-fb5k": "joint, CBS limit 5, cheap fallback"})


def main():
    md = ["# Experiment 278: a cheaper prioritised fallback (2 x deadline, mean over settings)", "",
          "| droplets | joint, CBS limit 5 | cheap fallback | cheap minus uncapped (95 % CI) | sequential reshaping |",
          "|---|---|---|---|---|"]
    for tr in ("M-hard-r-real", "M-hard-r-real-k4", "M-hard-r-real-k56"):
        rows = e34.multi_long(tr, routers=R)
        p = os.path.join(OUT, f"{tr}_fb_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        for k in sorted({x.split("_")[0] for x in data}):
            S = sorted(x for x in data if x.startswith(k + "_"))
            H = {n: 100 * sum(scoring.on_time(data[x][n], 2.0).mean() for x in S) / len(S) for n in data[S[0]]}
            a, b = e34.NAMES["joint-hv-nodes-5"], e34.NAMES["joint-hv-nodes-5-fb5k"]
            d = scoring.bootstrap_diff([(scoring.on_time(data[x][b], 2.0), scoring.on_time(data[x][a], 2.0)) for x in S], n_boot=5000)
            md.append(f"| {k[1:]} | {H[a]:.1f} % | {H[b]:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] | "
                      f"{H['Sequential reshaping (ours)']:.1f} % |")
    open(os.path.join(OUT, "SUMMARY_cheaper_fallback.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
