"""
Experiment 298: the real speed rule is not known (Exps 291-297), so a planner will use an assumed one. hv-reshaping-
v1speed and shiro2022-v1speed plan with Shiro et al.'s v1.0 rule (no extra steps, reshape at 1 x) on chips whose
real rule adds 2 or 6 steps per move (-o2, -o6, weaker link) or takes 1 off (-s1, stronger link); the executor charges
each step's real duration. Identical to hv-reshaping on the v1.0 board (checked). Headline on time on each board's own
tiers at 1.5 x for -o2 and -o6 (as Exp 291), and on the v1.0 settings at 2 x for -s1 (as Exp 297). Ours with the wrong
rule against ours with the right one and against the best published router (each with the real rule), 95 % CI.

    python -m medabench.score --router R --track V-<soft|hard>-elfar-real-<o2|o6|s1>   (R = hv-reshaping-v1speed, shiro2022-v1speed)
    python experiments/exp298_wrong_speed_model.py
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                     # noqa: E402
import exp34_published_routers as e34                             # noqa: E402

OUT = os.path.join(ROOT, "results", "realistic")
FIVE = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]
WRONG = ["hv-reshaping-v1speed", "shiro2022-v1speed"]
e34.NAMES.update({"hv-reshaping-v1speed": "ours, v1.0 speed rule", "shiro2022-v1speed": "Shiro 2022, v1.0 speed rule"})
OURS, OW = e34.NAMES["hv-reshaping"], e34.NAMES["hv-reshaping-v1speed"]
PUB = [e34.NAMES[r] for r in ("astar", "health-astar", "keszocze2017", "shiro2022")]


def ci(data, S, f, a, b):
    d = scoring.bootstrap_diff([(scoring.on_time(data[s][a], f), scoring.on_time(data[s][b], f)) for s in S], n_boot=5000)
    return f"{100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}]"


def main():
    md = ["# Experiment 298: planning with the wrong speed rule (headline on time)", "",
          "| board | real rule | deadline | ours, right rule | ours, v1.0 rule | wrong minus right | best published | wrong-rule ours minus it | Shiro 2022, v1.0 rule |",
          "|---|---|---|---|---|---|---|---|---|"]
    for b in ("soft", "hard"):
        base = scoring.load(os.path.join(OUT, f"V-{b}-elfar-real_long.csv"))
        bt = scoring.tiers_from_results(base, 1.5)
        for sfx, lab, f in (("-o2", "+2 steps", 1.5), ("-o6", "+6 steps", 1.5), ("-s1", "-1 step", 2.0)):
            tr = f"V-{b}-elfar-real{sfx}"
            rows, _ = e34.single_long(tr, routers=FIVE + WRONG)
            p = os.path.join(OUT, f"{tr}_wrong_long.csv")
            e34.write_long(p, rows)
            data = scoring.load(p)
            if sfx == "-s1":
                S = [s for s in sorted(base) if bt[s] in scoring.HEADLINE_TIERS]
            else:
                five = scoring.load(os.path.join(OUT, f"{tr}_long.csv"))
                t = scoring.tiers_from_results(five, 1.5)
                S = [s for s in sorted(five) if t[s] in scoring.HEADLINE_TIERS]
            H = {n: sum(scoring.on_time(data[s][n], f).mean() for s in S) / len(S) for n in data[S[0]]}
            nb = max(PUB, key=H.get)
            sw = e34.NAMES["shiro2022-v1speed"]
            md.append(f"| {b} | {lab} | {f:g} x | {100 * H[OURS]:.1f} % | {100 * H[OW]:.1f} % | {ci(data, S, f, OW, OURS)} | "
                      f"{nb} {100 * H[nb]:.1f} % | {ci(data, S, f, OW, nb)} | {100 * H[sw]:.1f} % |")
    open(os.path.join(OUT, "SUMMARY_wrong_speed_model.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
