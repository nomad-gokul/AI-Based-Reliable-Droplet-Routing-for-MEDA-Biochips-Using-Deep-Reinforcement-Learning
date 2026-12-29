"""
Experiment 169: Holm correction for the "ours beats X" claims added after Exp 139: the Elfar-model boards on 60 x 60
(Exp 140; ours against the four published planners), several droplets on the 60 x 60 walled chip (Exp 141; joint
planning against the three sequential routers, all settings), the multi-droplet chip-life replays (Exps 167-168;
joint against both sequential routers), the self-calibrating health-aware A* (Exp 157; ours + calibration against
calibrated health-aware A* on four sensors), and the self-calibrating joint planner against the plain one with a
low-reading sensor (Exp 171). Exp 100's one-sided shifted bootstrap, 20,000 resamples.

    python experiments/exp169_holm_late.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring                                      # noqa: E402
import exp100_holm as e100                                         # noqa: E402

RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "holm")
OURS = "Health- and velocity-aware reshaping (ours)"


def main():
    rng = np.random.default_rng(0)
    claims = []
    for tr in ("V-soft-elfar-s60", "V-hard-elfar-s60"):
        data = scoring.load(os.path.join(ROOT, "results", "chip_size", f"{tr}_long.csv"))
        tiers = scoring.tiers_from_results(data, 1.5)
        S = [s for s in sorted(data) if tiers[s] in scoring.HEADLINE_TIERS]
        for o in sorted({r for s in S for r in data[s]} - {OURS}):
            claims.append((tr, o, "pts", *e100.pvalue([(scoring.on_time(data[s][OURS], 1.5), scoring.on_time(data[s][o], 1.5)) for s in S], rng)))
    data = scoring.load(os.path.join(ROOT, "results", "m_hard", "M-hard-r-s60_long.csv"))
    for o in ("Sequential reshaping (ours)", "Shiro 2022 (sequential)", "Health-aware A* (sequential)"):
        claims.append(("M-hard-r-s60", o, "pts", *e100.pvalue([(scoring.on_time(data[s]["Joint planning (ours)"], 2.0),
                                                              scoring.on_time(data[s][o], 2.0)) for s in sorted(data)], rng)))
    for k, path in ((2, "multi_life/success.npz"), (3, "multi_life/k3/success.npz")):
        d = np.load(os.path.join(ROOT, "results", path))
        J = d["joint_on_time_fast"].mean(1)
        for o in ("seq_hv_reshaping", "seq_health_astar"):
            claims.append((f"chip life, {k} droplets", o.replace("_", "-"), "pts", *e100.pvalue([(J, d[o].mean(1))], rng)))
    d = np.load(os.path.join(ROOT, "results", "multi_life", "L-elfar-bm25", "calibrated", "success.npz"))
    claims.append(("chip life, 2 droplets, sensor 0.25 low", "joint without calibration (Exp 171)", "pts",
                   *e100.pvalue([(d["joint_on_time_fast_calibrated"].mean(1), d["joint_on_time_fast"].mean(1))], rng)))
    for t in ("L-elfar", "L-elfar-bm25", "L-elfar-x05", "L-elfar-b1"):
        a, b = (np.load(os.path.join(RES, t, r + ".npz"))["success"].mean(1) for r in ("hv-calibrated-chip", "health-astar-calibrated-chip"))
        claims.append((t, "health-aware A* + calibration", "pts", *e100.pvalue([(a, b)], rng)))
    m = len(claims)
    order = np.argsort([c[4] for c in claims])
    adj, run = np.zeros(m), 0.0
    for k, i in enumerate(order):
        run = max(run, min(1.0, (m - k) * claims[i][4]))
        adj[i] = run
    md = [f"# Experiment 169: Holm over {m} claims added after Exp 139", "",
          "| setting | ours against | lead | p | Holm p | holds at 0.05 |", "|---|---|---|---|---|---|"]
    for (tr, o, u, pt, p), q in zip(claims, adj):
        md.append(f"| {tr} | {o} | {100 * pt:+.1f} {u} | {p:.5f} | {q:.5f} | {'yes' if q < 0.05 else 'no'} |")
    md += ["", f"{int((adj < 0.05).sum())} of {m} hold after Holm at 0.05."]
    open(os.path.join(OUT, "SUMMARY_late.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
