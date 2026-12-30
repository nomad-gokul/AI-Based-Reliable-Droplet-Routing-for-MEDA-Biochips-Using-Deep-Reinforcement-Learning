"""
Experiment 265: why breaking ties by time helps the closest prior objective on single transports (Exp 264, 1.18 x the
least time) but hardly in the bioassays (Exp 263). Part 1: the planned duration of one PCR and one in-vitro run on a
fresh A-*-real-mh chip (chip 0) under least time, min expected cycles and its ties-by-time variant. Part 2: the mean
time of runs 1, 2, 4 and 8 over 20 chips from the stored bioassay results (Exps 262, 263, 193, 246).

    python experiments/exp265_ties_wear_off.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench.bioassay import run_assay                          # noqa: E402
from medabench.tracks import TRACKS, make_bioassay                 # noqa: E402
from medaroute.shapes import plan                                  # noqa: E402

OUT = os.path.join(ROOT, "results", "assay_life")
RES = os.path.join(ROOT, "results", "benchmark")
COST = {"time": "least time", "health": "min expected cycles", "health_tb": "min expected cycles, ties by time"}
ROUT = {"hv-reshaping": "ours", "abl-health-reshape": "min expected cycles", "abl-health-reshape-tb": "ties by time"}


def main():
    md = ["# Experiment 265: ties by time help only while the chip is fault-free", "",
          "## One run planned on a fresh chip (chip 0)", "",
          "| track | plan | run time | mean transport over least time | limit |", "|---|---|---|---|---|"]
    for t in ("A-pcr-real-mh", "A-invitro-real-mh"):
        E, rng, dag, base, ideal, limit, fp = make_bioassay(TRACKS[t], 0)
        for c, lab in COST.items():
            rec = []

            def tr(src, dst, T):
                p = plan(E.chip, src, dst, c, True)
                d = sum(x for _, x, _ in p)
                rec.append(d / T)
                return True, d
            _, tot, _ = run_assay(tr, E.chip, lambda *a: None, dag, E.chip.shapes, base)
            md.append(f"| {t} | {lab} | {tot} | {np.mean(rec):.3f} | {limit} |")
    md += ["", "## Mean run time as the chip wears (20 chips)", "",
           "| track | router | run 1 | run 2 | run 4 | run 8 | limit |", "|---|---|---|---|---|---|---|"]
    import json
    for t in ("A-pcr-real-mh", "A-invitro-real-mh", "A-pcr-30x60-ds", "A-invitro-30x60-ds"):
        lim = json.load(open(os.path.join(RES, t, "hv-reshaping.json")))["chips"][0]["limit"]
        for r, lab in ROUT.items():
            T = np.load(os.path.join(RES, t, f"{r}.npz"))["time"]
            md.append(f"| {t} | {lab} | " + " | ".join(f"{T[:, k][T[:, k] > 0].mean():.0f}" for k in (0, 1, 3, 7)) + f" | {lim} |")
    open(os.path.join(OUT, "SUMMARY_ties_wear_off.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
