"""
Experiment 32 - Which tier rule? (backlog Q2c). Analysis of stored runner results only.

The v1.0 tier of a setting comes from the BEST reference router's on-time share s* (easy >= 0.85,
medium 0.40-0.85, hard 0.10-0.40, stress < 0.10 with eventual >= 0.5, else excluded). Exp 31 showed
that this labels 5 of 6 ML settings easy although three of the four routers are at 25-67 % there.
This compares, on every per-task track (B, R, M at 2x, ML at 2x), the best-router rule with a
median-router rule (same thresholds on the median reference router), and measures how well each
setting separates routers (spread = best - worst on-time).

  python experiments/exp32_tier_rule.py
Outputs: results/tier_rule/ (per-setting CSV, SUMMARY.md)
"""
import csv
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from medaroute import scoring  # noqa: E402

RES = os.path.join(ROOT, "results")
OUT = os.path.join(RES, "tier_rule")
FILES = [("B", "runner_check/B_results.csv", 1.5), ("R", "runner_r/R_results.csv", 1.5),
         ("M", "runner_check/M_results.csv", 2.0), ("ML", "runner_ml/ML_results.csv", 2.0)]


def tier(s_on, s_ev):
    if s_on >= 0.85:
        return "easy"
    if s_on >= 0.40:
        return "medium"
    if s_on >= 0.10:
        return "hard"
    return "stress" if s_ev >= 0.5 else "excluded"


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for track, f, slack in FILES:
        data = scoring.load(os.path.join(RES, f))
        for s, routers in sorted(data.items()):
            on = {n: scoring.on_time(d, slack).mean() for n, d in routers.items()}
            ev = {n: scoring.eventual(d).mean() for n, d in routers.items()}
            v = np.array(list(on.values()))
            rows.append({"track": track, "setting": s, "routers": len(v), "best": v.max(), "median": float(np.median(v)),
                         "worst": v.min(), "spread": v.max() - v.min(),
                         "tier_best": tier(v.max(), max(ev.values())),
                         "tier_median": tier(float(np.median(v)), float(np.median(list(ev.values()))))})
    with open(os.path.join(OUT, "per_setting.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, rows[0].keys()); w.writeheader(); w.writerows(rows)
    L = ["# Experiment 32: tier rule, best router vs median router", "",
         "| track | rule | easy | medium | hard | stress | excluded | mean spread of easy settings (pts) |",
         "|---|---|---|---|---|---|---|---|"]
    for track, _, _ in FILES:
        rr = [r for r in rows if r["track"] == track]
        for rule in ("tier_best", "tier_median"):
            c = Counter(r[rule] for r in rr)
            easy = [r["spread"] for r in rr if r[rule] == "easy"]
            L.append(f"| {track} | {rule[5:]} | " + " | ".join(str(c.get(t, 0)) for t in
                     ("easy", "medium", "hard", "stress", "excluded")) +
                     f" | {100 * np.mean(easy):.1f} |" if easy else f"| {track} | {rule[5:]} | " +
                     " | ".join(str(c.get(t, 0)) for t in ("easy", "medium", "hard", "stress", "excluded")) + " | - |")
    L += ["", "Settings whose tier changes (best -> median), with best / median / worst on-time:", ""]
    for r in rows:
        if r["tier_best"] != r["tier_median"]:
            L.append(f"- {r['track']} {r['setting']}: {r['tier_best']} -> {r['tier_median']} "
                     f"({100 * r['best']:.0f} / {100 * r['median']:.0f} / {100 * r['worst']:.0f} %)")
    big = [r for r in rows if r["tier_best"] == "easy" and r["spread"] >= 0.20]
    L += ["", f"'Easy' settings (best rule) where routers still differ by >= 20 pts: {len(big)} of "
          f"{sum(r['tier_best'] == 'easy' for r in rows)}: " + ", ".join(f"{r['track']} {r['setting']} "
          f"({100 * r['spread']:.0f})" for r in big)]
    txt = "\n".join(L) + "\n"
    open(os.path.join(OUT, "SUMMARY.md"), "w", newline="\n").write(txt)
    print(txt)


if __name__ == "__main__":
    main()
