"""
Experiment 72: exact on-time plan choice against the learned plan critic, on track ML (Exp 20 / 42 set-up).

Exp 42 compared the learned plan critic of Exp 20 with the joint plan on the 600 frozen ML test tasks (4 droplets on
30 x 30, 3 droplets on 40 x 40; 20-40 % blocked), 8 dice per task, deadline 1.5 T, Exp 20's executor. Here the same
tasks are rebuilt with Exp 20's own code (same seeds, same candidate plans), every candidate is run on the same 8 dice,
and the candidate with the highest exact on-time probability (medabench.multi._plan_on_time, deadline = the task's
budget) is picked. The rebuilt joint-plan column must equal Exp 42's stored one; the critic and simulation picks are
read from Exp 20's stored test results for the same tasks.

    python experiments/exp72_exact_choice_ml.py
"""
import json
import os
import sys
import tempfile
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "experiments"))
import exp20_rl_multi as e20                                      # noqa: E402
from medabench.multi import _plan_on_time                         # noqa: E402
from medaroute import scoring                                      # noqa: E402

OUT = os.path.join(ROOT, "results", "exact_choice_ml")
DICE = list(range(6_000_000, 6_000_008))
TMP = os.path.join(tempfile.gettempdir(), "ml_tasks")


def job(arg):
    k, size, b, s = arg
    e20.configure(k, size)
    tasks = os.path.join(TMP, f"k{k}_s{size}")
    os.makedirs(os.path.join(tasks, "test"), exist_ok=True)
    e20._build_one(("test", s, b, k, size, tasks))
    f = os.path.join(tasks, "test", f"k{k}_b{b}_s{s}.pkl")
    if not os.path.exists(f):
        return None
    T = e20.load(f)
    outs = np.array([[e20.episode(T, c, d, e20.planner_policy) for d in DICE] for c in range(max(1, len(T.cands)))])
    vals = [_plan_on_time(T.chip, T.S, c, T.budget) for c in T.cands] or [0.0]
    c = int(np.argmax(vals))
    return dict(task=os.path.basename(f), setting=f"k{k}_s{size}_b{b:.2f}", joint=float(outs[0].mean()),
                exact=float(outs[c].mean()), chose_cbs=int(c == 0), exact_value=float(vals[c]))


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = [(k, size, b, s) for k, size in ((4, 30), (3, 40)) for b in e20.LEVELS for s in range(100)]
    with Pool(4) as pool:
        rows = [r for r in pool.imap(job, jobs, chunksize=2) if r is not None]
    stored = {}
    for folder in ("k4_s30", "k3_s40"):
        for line in open(os.path.join(ROOT, "results", "rl_multi", folder, "test_results.jsonl")):
            r = json.loads(line)
            stored[(folder, r["task"])] = r
    names = ["Joint plan (Exp 13)", "Learned plan critic, seed 0", "Learned plan critic, seed 1", "Learned plan critic, seed 2",
             "Simulation pick (40 runs per plan)", "Best plan for these dice (bound)"]
    per = {}
    match = 0
    for r in rows:
        folder = "_".join(r["setting"].split("_")[:2])
        st = stored.get((folder, r["task"]))
        if st is None:
            continue
        match += abs(st["Joint plan (Exp 13)"] - r["joint"]) < 1e-9
        d = per.setdefault(r["setting"], {n: [] for n in names + ["Exact on-time choice (this experiment)"]})
        for n in names:
            d[n].append(st[n])
        d["Exact on-time choice (this experiment)"].append(r["exact"])
    with open(os.path.join(OUT, "rows.jsonl"), "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    S = sorted(per)
    ref = "Joint plan (Exp 13)"
    md = ["# Experiment 72: exact on-time plan choice against the learned critic (ML, 8 dice, 1.5 T)", "",
          f"Tasks: {sum(len(per[s][ref]) for s in S)}; rebuilt joint plan equals Exp 42's on {match} of {len(rows)}.", "",
          "| method | pooled on time | vs joint plan (pts, 95 % CI) |", "|---|---|---|"]
    for n in names + ["Exact on-time choice (this experiment)"]:
        h = np.mean([np.mean(per[s][n]) for s in S])
        d = scoring.bootstrap_diff([(np.array(per[s][n]), np.array(per[s][ref])) for s in S], n_boot=5000)
        md.append(f"| {n} | {100 * h:.1f} % | {100 * d[0]:+.1f} [{100 * d[1]:+.1f}, {100 * d[2]:+.1f}] |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
