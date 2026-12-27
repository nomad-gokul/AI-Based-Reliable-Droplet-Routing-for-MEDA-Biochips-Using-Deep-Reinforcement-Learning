"""
Experiment 34: the published MEDA routers on the v1.0 benchmark rules.

Tracks (medabench package, the realistic droplet of Experiment 10: 12 electrodes, speed that
depends on the shape, Elfar et al.'s 2:1 shape limit):
  V-soft, V-hard, V-soft-elfar, V-hard-elfar   single droplet under blockage (Exp 10 tasks)
  A-pcr, A-invitro, A-protein                  published bioassays on a wearing chip (Exp 14)
  multi-droplet                                2 and 3 droplets (Exp 12/13 tasks = track M), for
                                               Liang et al. 2021 (multi-agent RL, rebuilt)
Routers: A*, health-aware A*, Keszocze et al. 2017, Shiro et al. 2022, Elfar et al. 2023 (deep RL,
rebuilt), health- and velocity-aware reshaping (ours).

This script turns the stored per-task results (results/benchmark/<track>/<router>.npz, written by
`python -m medabench.score`) into the benchmark's long format and scores them with the v1.0
scorer: tiers, medium + hard headline, paired bootstrap CIs over tasks (V, M) or chips (A).

    python experiments/exp34_published_routers.py
"""
import csv
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from medabench.tracks import TRACKS, make_single, make_multi          # noqa: E402
from medaroute import scoring, seq_scoring                           # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, "results", "benchmark")
OUT = os.path.join(ROOT, "results", "published_v1")
SINGLE = ["astar", "health-astar", "keszocze2017", "shiro2022", "elfar2023", "hv-reshaping", "elfar2023-time"]
MULTI = ["seq-health-astar", "seq-shiro2022", "seq-hv-reshaping", "joint-hv-reshaping", "liang2021", "liang2021-health"]
NAMES = {"astar": "A*", "health-astar": "Health-aware A*", "keszocze2017": "Keszocze 2017",
         "shiro2022": "Shiro 2022", "elfar2023": "Elfar 2023 (deep RL, rebuilt)",
         "hv-reshaping": "Health- and velocity-aware reshaping (ours)",
         "seq-health-astar": "Health-aware A* (sequential)", "seq-shiro2022": "Shiro 2022 (sequential)",
         "seq-hv-reshaping": "Sequential reshaping (ours)", "joint-hv-reshaping": "Joint planning (ours)",
         "liang2021": "Liang 2021 (multi-agent RL, rebuilt)",
         "elfar2023-time": "Elfar 2023 + time-aware reward (ours, Exp 38)",
         "liang2021-health": "Liang 2021 + health map (ours, Exp 39)"}


def least_times_single(track):
    """T of every task (least possible time with the track's shape library, health ignored)."""
    path = os.path.join(OUT, f"T_{track}.npy")
    if os.path.exists(path):
        return np.load(path)
    tr = TRACKS[track]
    T = np.zeros((len(tr.levels), tr.n), int)
    for li in range(len(tr.levels)):
        for i in range(tr.n):
            budgets = make_single(tr, li, i)[3]
            T[li, i] = round(budgets[1] / 10.0)            # budgets = (ceil 1.5 T, ceil 10 T)
            assert math.ceil(10.0 * T[li, i]) == budgets[1] and math.ceil(1.5 * T[li, i]) == budgets[0]
    np.save(path, T)
    return T


def least_times_multi(track="multi-droplet"):
    path = os.path.join(OUT, f"T_{track}.npy")
    if os.path.exists(path):
        return np.load(path)
    tr = TRACKS[track]
    T = np.zeros((len(tr.droplets), len(tr.levels), tr.n), int)
    for a, k in enumerate(tr.droplets):
        for li in range(len(tr.levels)):
            for i in range(tr.n):
                b = make_multi(tr, k, li, i)[3]
                T[a, li, i] = round(b[1] / 10.0)
                assert math.ceil(10.0 * T[a, li, i]) == b[1]
    np.save(path, T)
    return T


def write_long(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(scoring.FIELDS if hasattr(scoring, "FIELDS") else ["track", "setting", "task", "router", "ok", "t", "T"])
        w.writerows(rows)


def single_long(track, routers=SINGLE):
    tr = TRACKS[track]
    T = least_times_single(track)
    rows, check = [], 0
    for r in routers:
        f = os.path.join(RES, track, f"{r}.npz")
        if not os.path.exists(f):
            continue
        d = np.load(f)
        for li, b in enumerate(tr.levels):
            for i in range(tr.n):
                ok, t = int(d["delivered"][li, i]), int(d["time"][li, i])
                rows.append([track, f"b{b:.2f}", i, NAMES[r], ok, t if ok else "", int(T[li, i])])
                # the stored on-time flag must equal the v1.0 rule t <= ceil(1.5 T)
                check += int(bool(d["on_time"][li, i]) != bool(ok and t <= math.ceil(1.5 * T[li, i])))
    return rows, check


def multi_long(track="multi-droplet", routers=MULTI):
    tr = TRACKS[track]
    T = least_times_multi(track)
    rows = []
    for r in routers:
        f = os.path.join(RES, track, f"{r}.npz")
        if not os.path.exists(f):
            continue
        d = np.load(f)
        for a, k in enumerate(tr.droplets):
            for li, b in enumerate(tr.levels):
                for i in range(tr.n):
                    ok = int(d["delivered"][a, li, i]) and not int(d["merged"][a, li, i])
                    t = int(d["time"][a, li, i])
                    rows.append(["M", f"k{k}_b{b:.2f}", i, NAMES[r], int(ok), t if ok else "", int(T[a, li, i])])
    return rows


def assay_long(track, routers=SINGLE):
    rows = []
    for r in routers:
        f = os.path.join(RES, track, f"{r}.npz")
        if not os.path.exists(f):
            continue
        d = np.load(f)
        for c in range(d["success"].shape[0]):
            for j in range(d["success"].shape[1]):
                ok = int(d["success"][c, j])
                t = int(d["time"][c, j]) if ok and "time" in d.files else ""
                rows.append([track.split("-")[0], track, c, NAMES[r], j, ok, ok, t, 0])
    return rows


def fmt_board(ref_name, board, title, slack):
    lines = [f"### {title}", "", f"Deadline {slack:g}x; headline = on-time over the medium + hard tiers; "
             f"reference: {ref_name}. Brackets: 95 % paired bootstrap CI.", "",
             "| Router | headline on-time | vs ref (pts) | stress tier: eventual | time / ref |",
             "|---|---|---|---|---|"]
    for r in board:
        h = r["headline_on_time"]
        v = r["headline_on_time_vs_ref"]
        s = r["stress_eventual"]
        tr = r["time_ratio_vs_ref"]
        lines.append(f"| {r['router']} | {'-' if h is None else f'{100 * h:.1f} %'} | "
                     f"{'-' if v is None else f'{100 * v[0]:+.1f} [{100 * v[1]:+.1f}, {100 * v[2]:+.1f}]'} | "
                     f"{'-' if s is None else f'{100 * s:.1f} %'} | "
                     f"{tr[0]:.3f} [{tr[1]:.3f}, {tr[2]:.3f}] |")
    return "\n".join(lines)


def main():
    os.makedirs(OUT, exist_ok=True)
    md = ["# Experiment 34: published routers on the v1.0 rules", ""]
    for track in ["V-soft", "V-hard", "V-soft-elfar", "V-hard-elfar",
                  "blockage-soft", "blockage-hard", "blockage-soft-elfar", "blockage-hard-elfar"]:
        rows, bad = single_long(track)
        if not rows:
            continue
        p = os.path.join(OUT, f"{track}_long.csv")
        write_long(p, rows)
        data = scoring.load(p)
        ref, tiers, per, board = scoring.score(data, "Health-aware A*", 1.5)
        md.append(fmt_board(ref, board, f"Track {track}", 1.5))
        md.append("")
        md.append("Tiers: " + ", ".join(f"{s} {t}" for s, t in sorted(tiers.items())) +
                  f". Stored on-time flags that differ from the v1.0 rule: {bad}.")
        md.append("")
        with open(os.path.join(OUT, f"{track}_per_setting.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(per[0]))
            w.writeheader(); w.writerows(per)
    for mtrack, label in (("multi-droplet", "M"), ("M-2to1", "M-2to1")):
        rows = multi_long(mtrack)
        names = {r[3] for r in rows}
        if not rows or "Joint planning (ours)" not in names:
            continue
        p = os.path.join(OUT, f"{label}_long.csv")
        write_long(p, rows)
        data = scoring.load(p)
        ref, tiers, per, board = scoring.score(data, "Joint planning (ours)", 2.0)
        md.append(fmt_board(ref, board, f"Track {label} (2 and 3 droplets{', 2:1 shapes' if label != 'M' else ''}), "
                                        "medabench executor", 2.0))
        md.append("")
        md.append("Tiers: " + ", ".join(f"{s} {t}" for s, t in sorted(tiers.items())) +
                  ". A merge of two droplets fails the task.")
        md.append("")
    for track in ["A-pcr", "A-invitro", "A-protein", "L-simple", "L-elfar"]:
        rows = assay_long(track)
        if not rows:
            continue
        p = os.path.join(OUT, f"{track}_jobs.csv")
        with open(p, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["track", "setting", "chip", "router", "job", "ok", "got", "t", "reads"])
            w.writerows(rows)
        data = seq_scoring.load(p)
        ref, per, pooled = seq_scoring.score(data, "Health-aware A*")
        unit = "run" if track.startswith("A") else "job"
        what = ("the assay run again and again on one wearing chip" if track.startswith("A")
                else "1,000 back-to-back jobs between 6 sites on one wearing chip")
        md += [f"### Track {track} ({what}; {len(next(iter(data[track].values())))} chips)", "",
               f"Reference: {ref}. on-time = share of {unit}s finished within 1.5x the least time; "
               f"first failure = {unit}s before the first late {unit}; brackets: 95 % paired bootstrap over chips.", "",
               f"| Router | {unit}s on time | vs ref (pts) | {unit}s before first failure | vs ref ({unit}s) |",
               "|---|---|---|---|---|"]
        for r in pooled:
            a, b = r["on_time_vs_ref"], r["first_fail_vs_ref"]
            md.append(f"| {r['router']} | {100 * r['on_time']:.1f} % | {100 * a[0]:+.1f} [{100 * a[1]:+.1f}, {100 * a[2]:+.1f}] | "
                      f"{r['first_fail']:.1f} | {b[0]:+.1f} [{b[1]:+.1f}, {b[2]:+.1f}] |")
        md.append("")
    with open(os.path.join(OUT, "SUMMARY.md"), "w") as f:
        f.write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
