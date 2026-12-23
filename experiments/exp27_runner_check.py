"""
Experiment 27 - The benchmark runner reproduces the stored results (backlog Q2 / R3, first part).

Runs medaroute.runner on every frozen task set of track B (27 settings x 300 tasks, A* and
health-aware A*, Exp 6) and track M (16 settings x 200 tasks, the four Exp 24 routers), then
compares with what the experiments stored:
  B: on-time (1.5x) and eventual success per setting and router against
     results/blockage_sweep/blockage_results_{soft_30, soft_30_worn, hard_30_worn}.csv
  M: ok and t of every task and router against results/multi_deadline/per_task.csv (Exp 24)
and scores both tracks with the v1.0 rule (t <= ceil(s T)).

  python experiments/exp27_runner_check.py [--workers 14]
Outputs: results/runner_check/ (long results files, comparison tables, scored leaderboards)
"""
import argparse
import contextlib
import csv
import io
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from medaroute import runner, scoring  # noqa: E402

RES = os.path.join(ROOT, "results")
OUT = os.path.join(RES, "runner_check")
B_CSV = {"soft": "soft_30", "soft_worn": "soft_30_worn", "hard_worn": "hard_30_worn"}


def check_B(path):
    data = scoring.load(path)
    lines, bad, n = [], 0, 0
    for sub, name in B_CSV.items():
        stored = list(csv.DictReader(open(os.path.join(RES, "blockage_sweep", f"blockage_results_{name}.csv"))))
        for r in stored:
            if r["method"] not in ("A*", "Health-aware A*"):
                continue
            s = f"{sub}_b{float(r['blockage']):.2f}"
            d = data[s][r["method"]]
            for rule in ("<=", "<"):
                on = scoring.on_time(d, 1.5, rule).mean()
                if rule == "<=":
                    ev = scoring.eventual(d).mean()
                    same = abs(on - float(r["success_deadline"])) < 1e-12 and abs(ev - float(r["success_no_deadline"])) < 1e-12
                    bad += not same; n += 1
                    lines.append(f"{s:16s} {r['method']:16s} on-time {on:.4f} (stored {float(r['success_deadline']):.4f}) "
                                 f"eventual {ev:.4f} (stored {float(r['success_no_deadline']):.4f}) {'OK' if same else 'DIFF'}")
                else:
                    lines[-1] += f"   [with '<': {on:.4f}]"
    return n, bad, lines


def check_M(path):
    data = scoring.load(path)
    stored = list(csv.DictReader(open(os.path.join(RES, "multi_deadline", "per_task.csv"))))
    routers = list(runner.m_routers())
    n = bad = 0
    lines = []
    for r in stored:
        s = f"k{r['droplets']}_b{float(r['blockage']):.2f}"
        i = int(r["task"])
        for m in routers:
            d = data[s][m]
            j = d["task"].tolist().index(i)
            same = int(d["ok"][j]) == int(r[m + "|ok"]) and int(d["t"][j]) == int(r[m + "|t"]) and int(d["T"][j]) == int(r["T"])
            n += 1; bad += not same
            if not same and len(lines) < 30:
                lines.append(f"{s} task {i} {m}: ok/t {int(d['ok'][j])}/{int(d['t'][j])} stored {r[m + '|ok']}/{r[m + '|t']}")
    return n, bad, lines


def score(path, ref, slack, name):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        scoring.main([path, "--ref", ref, "--slack", str(slack), "--out", os.path.join(OUT, name)])
    txt = buf.getvalue()
    open(os.path.join(OUT, name + "_table.txt"), "w").write(txt)
    return txt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=14)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    pb, pm = os.path.join(OUT, "B_results.csv"), os.path.join(OUT, "M_results.csv")
    runner.run("B", out=pb, workers=a.workers)
    print(f"track B run: {time.time() - t0:.0f} s", flush=True)
    t1 = time.time()
    runner.run("M", out=pm, workers=a.workers)
    print(f"track M run: {time.time() - t1:.0f} s", flush=True)
    nb, bb, lb = check_B(pb)
    nm, bm, lm = check_M(pm)
    rep = [f"# Experiment 27: runner vs stored results", "",
           f"Track B vs Exp 6: {nb - bb} of {nb} setting x router rows identical (on-time with '<=' and eventual)", ""]
    rep += ["    " + x for x in lb]
    rep += ["", f"Track M vs Exp 24: {nm - bm} of {nm} task x router results identical (ok, t, T)", ""]
    rep += ["    " + x for x in lm]
    rep += ["", "## Track B scored (v1.0 rule, 1.5x, reference health-aware A*)", "", "```",
            score(pb, "Health-aware A*", 1.5, "B_scored"), "```", "",
            "## Track M scored (v1.0 rule, 2x, reference joint planning)", "", "```",
            score(pm, "Joint planning", 2.0, "M_scored"), "```"]
    txt = "\n".join(rep) + "\n"
    open(os.path.join(OUT, "SUMMARY.md"), "w", newline="\n").write(txt)
    print(txt)
    print(f"done in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
