"""
Experiment 300: learning the speed rule on the chip. hv-reshaping-speedcal starts every task from Shiro et al.'s v1.0
rule and corrects it from the time each attempt takes (the extra steps per move from a move, the reshape multiplier
from a reshape), replanning when the estimate changes; it reads only the actuator's clock, never the chip's rule.
Single-droplet tasks start from scratch (reset per task); chip life keeps the estimate across a chip's jobs. Against
ours with the right rule, ours with the v1.0 rule (Exp 298) and the best published router (with the real rule).
Headline on time on each board's own tiers at 1.5 x; chip life share of jobs on time. 95 % CI.

    python -m medabench.score --router hv-reshaping-speedcal --track T   (T = V-*-elfar-real[-o2|-o6|-s1], L-elfar-real-o6, -s1)
    python experiments/exp300_speed_rule_learnt.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring, seq_scoring as ss                  # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "realistic")
FIVE = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]
e34.NAMES.update({"hv-reshaping-v1speed": "ours, v1.0 speed rule", "hv-reshaping-speedcal": "ours, rule learnt on chip"})
OURS, OW, OL = (e34.NAMES[r] for r in ("hv-reshaping", "hv-reshaping-v1speed", "hv-reshaping-speedcal"))
PUB = [e34.NAMES[r] for r in ("astar", "health-astar", "keszocze2017", "shiro2022")]


def ci(data, S, a, b):
    d = scoring.bootstrap_diff([(scoring.on_time(data[s][a], 1.5), scoring.on_time(data[s][b], 1.5)) for s in S], n_boot=5000)
    return f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]"


def main():
    md = ["# Experiment 300: the speed rule learnt on the chip (headline on time, 1.5 x)", "",
          "| board | real rule | ours, right rule | ours, v1.0 rule | ours, learnt | learnt minus right | best published | learnt minus it |",
          "|---|---|---|---|---|---|---|---|"]
    for b in ("soft", "hard"):
        for sfx, lab in (("", "v1.0"), ("-o2", "+2 steps"), ("-o6", "+6 steps"), ("-s1", "-1 step")):
            tr = f"V-{b}-elfar-real{sfx}"
            five = scoring.load(os.path.join(OUT, f"{tr}_long.csv"))
            extra = ["hv-reshaping-speedcal"] + (["hv-reshaping-v1speed"] if sfx else [])
            rows, _ = e34.single_long(tr, routers=FIVE + extra)
            p = os.path.join(OUT, f"{tr}_learnt_long.csv")
            e34.write_long(p, rows)
            data = scoring.load(p)
            t = scoring.tiers_from_results(five, 1.5)
            S = [s for s in sorted(data) if t[s] in scoring.HEADLINE_TIERS]
            H = {n: sum(scoring.on_time(data[s][n], 1.5).mean() for s in S) / len(S) for n in data[S[0]]}
            nb = max(PUB, key=H.get)
            wrong = f"{100 * H[OW]:.1f} %" if OW in H else "(same)"
            md.append(f"| {b} | {lab} | {100 * H[OURS]:.1f} % | {wrong} | {100 * H[OL]:.1f} % | {ci(data, S, OL, OURS)} | "
                      f"{nb} {100 * H[nb]:.1f} % | {ci(data, S, OL, nb)} |")
    md += ["", "| chip life | ours, right rule | ours, learnt | learnt minus right | health-aware A* | learnt minus it |",
           "|---|---|---|---|---|---|"]
    for tr in ("L-elfar-real-o6", "L-elfar-real-s1"):
        L = {r: np.load(os.path.join(ROOT, "results", "benchmark", tr, f"{r}.npz"))["success"].mean(1)
             for r in ("hv-reshaping", "hv-reshaping-speedcal", "health-astar")}
        d1 = ss.bootstrap_chips([(L["hv-reshaping-speedcal"], L["hv-reshaping"])])
        d2 = ss.bootstrap_chips([(L["hv-reshaping-speedcal"], L["health-astar"])])
        md.append(f"| {tr} | {100 * L['hv-reshaping'].mean():.1f} % | {100 * L['hv-reshaping-speedcal'].mean():.1f} % | "
                  f"{100 * d1[0]:+.1f} [{100 * d1[1]:+.1f}, {100 * d1[2]:+.1f}] | {100 * L['health-astar'].mean():.1f} % | "
                  f"{100 * d2[0]:+.1f} [{100 * d2[1]:+.1f}, {100 * d2[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY_speed_rule_learnt.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
