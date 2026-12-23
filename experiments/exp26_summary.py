"""Summarise Experiment 26 (aspect ratio 2 vs 3).  python experiments/exp26_summary.py
Writes results/aspect_ratio/SUMMARY.md and summary.csv."""
import csv
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
OUT = os.path.join(RES, "aspect_ratio")
FIX, SHIRO, RESH, ANT = ("Health-aware A* (fixed shape)", "Velocity-aware routing [Shiro 2022]",
                         "Health- and velocity-aware reshaping", "+ wear anticipation (new)")
METHODS = [FIX, SHIRO, RESH, ANT]
SETTINGS = ["r3_dl3", "r2_dl3", "r2_dl2"]
KEYS = ["success", "tasks_before_first_failure", "success_last_500", "dead_electrodes"]


def boot(d, n=10_000, seed=0):
    d = np.asarray(d, float)
    m = d[np.random.default_rng(seed).integers(0, len(d), (n, len(d)))].mean(1)
    return d.mean(), *np.percentile(m, [2.5, 97.5])


def f(x, k=100, dg=1):
    return f"{k * x[0]:+.{dg}f} [{k * x[1]:+.{dg}f}, {k * x[2]:+.{dg}f}]"


rows = [json.loads(l) for l in open(os.path.join(OUT, "runs.jsonl"))]
R = {(r["model"], r["setting"], r["method"], r["chip"]): r for r in rows}
chips = sorted({r["chip"] for r in rows})
L = ["# Experiment 26: reshaping under Elfar's 2:1 aspect-ratio limit", "",
     "Exp 11 lifetime set-up, chips " + ", ".join(map(str, chips)) + ", 1,000 jobs each. Settings: r3_dl3 = "
     "max ratio 3 (Exp 11), r2_dl3 = max ratio 2 with the same deadlines, r2_dl2 = max ratio 2 with "
     "deadlines from ratio-2 droplets. On-time in %, 95 % CI over chips (bootstrap, 10,000).", ""]
out = []
for model in ("simple", "elfar"):
    L += [f"## {model} wear", "", "| router | setting | on-time | jobs to 1st fail | last 500 | dead |",
          "|---|---|---|---|---|---|"]
    for m in METHODS:
        for s in SETTINGS:
            v = [R[(model, s, m, c)] for c in chips if (model, s, m, c) in R]
            if not v:
                continue
            a = {k: np.mean([x[k] for x in v]) for k in KEYS}
            out.append({"model": model, "setting": s, "method": m, "chips": len(v), **a})
            L.append(f"| {m} | {s} | {100 * a['success']:.1f} | {a['tasks_before_first_failure']:.0f} | "
                     f"{100 * a['success_last_500']:.1f} | {a['dead_electrodes']:.0f} |")
    L += ["", "Paired differences (pts, 95 % CI over chips):", ""]

    def pair(s1, m1, s2, m2):
        cs = [c for c in chips if (model, s1, m1, c) in R and (model, s2, m2, c) in R]
        return boot([R[(model, s1, m1, c)]["success"] - R[(model, s2, m2, c)]["success"] for c in cs]), len(cs)

    for s in SETTINGS:
        x, n = pair(s, RESH, s, FIX)
        L.append(f"- reshaping gain (health- and velocity-aware reshaping - fixed-shape health-aware A*), {s}: "
                 f"{f(x)} ({n} chips)")
    for m in METHODS:
        x, n = pair("r2_dl3", m, "r3_dl3", m)
        L.append(f"- {m}: ratio 2 - ratio 3, same deadlines: {f(x)}")
    for m in METHODS:
        x, n = pair("r2_dl2", m, "r2_dl3", m)
        L.append(f"- {m}: deadline from ratio 2 - from ratio 3 (both ratio 2): {f(x)}")
    L.append("")

# reproduction of the stored Exp 11 rows by r3_dl3
L += ["## r3_dl3 against the stored Exp 11 results", ""]
for model, folder in (("simple", "lifetime_wear"), ("elfar", "lifetime_wear_elfar")):
    same, diff = 0, []
    for c in chips:
        p = os.path.join(RES, folder, f"chip{c}.csv")
        if not os.path.exists(p):
            continue
        for st in csv.DictReader(open(p)):
            r = R.get((model, "r3_dl3", st["method"], c))
            if r is None:
                continue
            if abs(float(st["success"]) - r["success"]) < 1e-9 and \
                    int(st["tasks_before_first_failure"]) == r["tasks_before_first_failure"]:
                same += 1
            else:
                diff.append(f"chip {c} {st['method']}: {float(st['success']):.3f} -> {r['success']:.3f}")
    L.append(f"- {model}: {same} of {same + len(diff)} chip x router rows identical; differ: "
             + ("; ".join(diff) if diff else "none"))
txt = "\n".join(L) + "\n"
open(os.path.join(OUT, "SUMMARY.md"), "w", newline="\n").write(txt)
with open(os.path.join(OUT, "summary.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, out[0].keys()); w.writeheader(); w.writerows(out)
print(txt)
