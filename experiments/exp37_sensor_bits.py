"""
Experiment 37: how precise must the health sensor be?

Elfar et al.'s frontier move model with the router seeing health through a b-bit sensor
(health rounded down to a multiple of 1 / 2^b; b = 0 means exact health), b = 1, 2, 3 (v1.0) and
exact, on chips with graded health: V-hard-elfar (worn chips with walls, 2:1 shapes) and the
lifetime track L-elfar (1,000 jobs per chip). Routers: health-aware A*, health + time with a fixed
shape, our reshaping router, and the rebuilt Elfar 2023 policy. Single-task tracks use the frozen
tiers of V-hard-elfar (Exp 34); lifetime tracks are scored per chip.

    python experiments/exp37_sensor_bits.py
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
from medaroute import scoring, seq_scoring                       # noqa: E402
import exp34_published_routers as e34                            # noqa: E402

OUT = os.path.join(ROOT, "results", "sensor_bits")
ROUTERS = ["health-astar", "abl-health-time", "hv-reshaping", "elfar2023"]
e34.NAMES.update({"abl-health-time": "health + time, fixed shape"})
BITS = [("b1", "1 bit"), ("b2", "2 bits"), ("", "3 bits (v1.0)"), ("exact", "exact")]


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 37: health-sensor precision", ""]
    ref = scoring.load(os.path.join(e34.OUT, "V-hard-elfar_long.csv"))
    tiers = scoring.tiers_from_results(ref, 1.5)
    S = [s for s in sorted(ref) if tiers[s] in scoring.HEADLINE_TIERS]
    md += ["## V-hard-elfar: headline on-time (medium + hard settings of Exp 34)", "",
           "| router | " + " | ".join(b[1] for b in BITS) + " |", "|---|" + "---|" * len(BITS)]
    table = {}
    for sfx, _ in BITS:
        track = "V-hard-elfar" + (f"-{sfx}" if sfx else "")
        rows, _ = e34.single_long(track, routers=ROUTERS)
        p = os.path.join(OUT, f"{track}_long.csv")
        e34.write_long(p, rows)
        data = scoring.load(p)
        for r in ROUTERS:
            n = e34.NAMES[r]
            table.setdefault(n, []).append(float(np.mean([scoring.on_time(data[s][n], 1.5).mean() for s in S])))
        hv, ha = e34.NAMES["hv-reshaping"], e34.NAMES["health-astar"]
        d = scoring.bootstrap_diff([(scoring.on_time(data[s][hv], 1.5), scoring.on_time(data[s][ha], 1.5)) for s in S],
                                   n_boot=5000)
        table.setdefault("lead of ours over health-aware A* (pts)", []).append(d)
    for n, vals in table.items():
        if n.startswith("lead"):
            md.append(f"| {n} | " + " | ".join(f"{100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}]" for v in vals) + " |")
        else:
            md.append(f"| {n} | " + " | ".join(f"{100 * v:.1f} %" for v in vals) + " |")
    md += ["", "## L-elfar: on-time jobs and jobs before the first late job (10 chips, 1,000 jobs)", "",
           "| router | " + " | ".join(b[1] for b in BITS) + " |", "|---|" + "---|" * len(BITS)]
    lt = {}
    for sfx, _ in BITS:
        track = "L-elfar" + (f"-{sfx}" if sfx else "")
        rows = e34.assay_long(track, routers=ROUTERS)
        p = os.path.join(OUT, f"{track}_jobs.csv")
        import csv
        with open(p, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["track", "setting", "chip", "router", "job", "ok", "got", "t", "reads"])
            w.writerows(rows)
        data = seq_scoring.load(p)
        _, per, pooled = seq_scoring.score(data, "Health-aware A*", n_boot=2000)
        for r in pooled:
            lt.setdefault(r["router"], []).append((r["on_time"], r["first_fail"]))
            if r["router"] == e34.NAMES["hv-reshaping"]:
                lt.setdefault("lead of ours over health-aware A* (on-time pts, 95 % CI over chips)", []).append(r["on_time_vs_ref"])
    for n, vals in lt.items():
        if n.startswith("lead"):
            md.append(f"| {n} | " + " | ".join(f"{100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}]" for v in vals) + " |")
        else:
            md.append(f"| {n} | " + " | ".join(f"{100 * a:.1f} %, {b:.0f}" for a, b in vals) + " |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
