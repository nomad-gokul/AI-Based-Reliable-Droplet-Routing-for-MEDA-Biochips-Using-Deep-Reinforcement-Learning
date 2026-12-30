"""
Experiment 235: why does health x speed turn positive under Shiro et al.'s diagonal rule (log 2026-12-30 (11))?
Hypothesis: a router that plans on health alone (expected attempts, durations ignored) favours diagonal steps, which
cover two cells per attempt; under v1.0's max(h, w) rule they are also fast, but under the h + w rule they are slow,
so health without speed loses more there. For the first 40 tasks of every setting on V-soft-elfar / V-hard-elfar and
their diagonal-rule twins (-ds), plans with ours (health + time), health only (abl-health-reshape) and time only
(shiro2022) and reports the share of diagonal steps and the planned move time (sum of step durations) against ours.

    python experiments/exp235_diagonal_mechanism.py
"""
import os
import sys
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medabench import get_router                                  # noqa: E402
from medabench.api import ChipView                                # noqa: E402
from medabench.tracks import TRACKS, make_single                  # noqa: E402

OUT = os.path.join(ROOT, "results", "ablation")
ROUTERS = ["hv-reshaping", "abl-health-reshape", "shiro2022"]
NAMES = {"hv-reshaping": "ours (health + time)", "abl-health-reshape": "health only", "shiro2022": "time only (Shiro 2022)"}
N = 40


def job(arg):
    track, li = arg
    tr = TRACKS[track]
    out = []
    for i in range(N):
        chip, s, g, (b, _), _, _ = make_single(tr, li, i)
        view = ChipView(chip)
        row = []
        for r in ROUTERS:
            p = get_router(r).plan(view, s, g, b)
            if not p:
                row.append((np.nan, np.nan))
                continue
            prev, diag, dur = s, 0, 0
            for st, d, _ in p:
                diag += (st[0] != prev[0]) and (st[1] != prev[1])
                dur += d
                prev = st
            row.append((diag / len(p), dur))
        out.append(row)
    return out


def main():
    md = ["# Experiment 235: diagonal steps and planned move time, max(h, w) against h + w", "",
          "| board | router | share of diagonal steps | planned move time / ours |", "|---|---|---|---|"]
    with Pool(4) as pool:
        for track in ("V-soft-elfar", "V-soft-elfar-ds", "V-hard-elfar", "V-hard-elfar-ds"):
            res = pool.map(job, [(track, li) for li in range(len(TRACKS[track].levels))])
            A = np.array([row for lev in res for row in lev], float)          # tasks x routers x 2
            ok = ~np.isnan(A[:, :, 1]).any(1)
            for k, r in enumerate(ROUTERS):
                md.append(f"| {track} | {NAMES[r]} | {100 * np.nanmean(A[ok, k, 0]):.1f} % | "
                          f"{np.mean(A[ok, k, 1] / A[ok, 0, 1]):.2f} |")
    open(os.path.join(OUT, "SUMMARY_diagonal_mechanism.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
