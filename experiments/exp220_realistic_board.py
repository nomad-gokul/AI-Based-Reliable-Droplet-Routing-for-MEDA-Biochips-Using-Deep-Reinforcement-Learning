"""
Experiment 220: every realism option at once. V-soft-elfar-real and V-hard-elfar-real: the fabricated chip's 30 x 60
shape, Elfar et al.'s frontier move model and 3-bit sensor, Shiro et al.'s diagonal rule (h + w steps) and dead
electrodes in aligned 2 x 2 clusters (Elfar et al.'s fault model). Five planners, v1.0 scoring with each board's own
tiers; next to the 30 x 30 frozen board and the 30 x 60 board with one option at a time.

    python -m medabench.score --router R --track V-<soft|hard>-elfar-real   (R = hv-reshaping, health-astar, shiro2022, astar, keszocze2017)
    python -m medabench.score --router R --track L-elfar-real   (R = hv-reshaping, health-astar, shiro2022; Exp 221)
    python experiments/exp220_realistic_board.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                    # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "realistic")
ROUTERS = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]
OURS = e34.NAMES["hv-reshaping"]


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 220: the most realistic board (30 x 60, Elfar move model, Shiro diagonal rule, 2 x 2 faults)", "",
          "| board | settings | " + " | ".join(e34.NAMES[r] for r in ROUTERS[::-1]) + " | lead of ours (95 % CI) |",
          "|---|---|" + "---|" * len(ROUTERS) + "---|"]
    for b in ("V-soft-elfar", "V-hard-elfar"):
        for tr in (b, f"{b}-30x60", f"{b}-ds", f"{b}-c2", f"{b}-30x60-c2", f"{b}-real"):
            rows, _ = e34.single_long(tr, routers=ROUTERS)
            p = os.path.join(OUT, f"{tr}_long.csv")
            e34.write_long(p, rows)
            data = scoring.load(p)
            tiers = scoring.tiers_from_results(data, 1.5)
            S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
            H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in data[S[0]]}
            best = max((n for n in H if n != OURS), key=H.get)
            d = scoring.bootstrap_diff([(scoring.on_time(data[s][OURS], 1.5), scoring.on_time(data[s][best], 1.5))
                                        for s in S], n_boot=5000)
            md.append(f"| {tr} | {len(S)} | " + " | ".join(f"{100 * H[e34.NAMES[r]]:.1f} %" for r in ROUTERS[::-1]) +
                      f" | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] vs {best} |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))
    import numpy as np
    from medaroute import seq_scoring as ss
    lm = ["", "Over a chip's life (10 chips x 1,000 jobs, per-job success; Exp 221):", "",
          "| track | ours | health-aware A* | Shiro 2022 | ours minus the better of the two (95 % CI, chips ahead) |",
          "|---|---|---|---|---|"]
    for tr in ("L-elfar", "L-elfar-30x60", "L-elfar-ds", "L-elfar-real"):
        L = {r: np.load(os.path.join(ROOT, "results", "benchmark", tr, f"{r}.npz"))["success"].mean(1)
             for r in ("hv-reshaping", "health-astar", "shiro2022")}
        o = max(("health-astar", "shiro2022"), key=lambda r: L[r].mean())
        d = ss.bootstrap_chips([(L["hv-reshaping"], L[o])])
        lm.append(f"| {tr} | " + " | ".join(f"{100 * L[r].mean():.1f} %" for r in ("hv-reshaping", "health-astar", "shiro2022"))
                  + f" | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}], {(L['hv-reshaping'] > L[o]).sum()}/10 |")
    md += lm
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(lm))
    import exp205_per_setting_30x60 as e205
    e205.OUT = OUT
    e205.main([(f"{b}-real", os.path.join(OUT, f"{b}-real_long.csv")) for b in ("V-soft-elfar", "V-hard-elfar")],
              "SUMMARY_per_setting.md", "220: ours against each other planner on every single setting (realistic boards)")


if __name__ == "__main__":
    main()
