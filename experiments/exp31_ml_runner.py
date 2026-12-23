"""
Experiment 31 - Track ML (4 droplets on 30x30, 3 droplets on 40x40; the Exp 20 test tasks)
through the benchmark runner.

Part 1, reproduction: the Exp 20 test value "Joint plan (Exp 13)" (mean success over 8 test dice,
rl_multi executor, 1.5x budget) of all 600 frozen ML tasks, against
results/rl_multi/k4_s30/test_results.jsonl and k3_s40/test_results.jsonl.
Part 2, v1.0: the four Exp 24 reference routers on all 600 tasks (eventual budget 10 T), scored
with the v1.0 rule at 2x (the multi-droplet deadline), reference joint planning.

  python experiments/exp31_ml_runner.py [--workers 14]
Outputs: results/runner_ml/
"""
import argparse
import contextlib
import io
import json
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from medaroute import runner, scoring, tasksets as ts  # noqa: E402

RES = os.path.join(ROOT, "results")
OUT = os.path.join(RES, "runner_ml")
SETS = [n for t, n, _ in ts.settings() if t == "ML"]


def _base(job):
    s, j = job
    return s, j, runner.exp20_joint_baseline(s, j)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=14)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    stored = {}
    for k, size in ((4, 30), (3, 40)):
        for l in open(os.path.join(RES, "rl_multi", f"k{k}_s{size}", "test_results.jsonl")):
            r = json.loads(l)
            stored[(k, size, r["task"])] = r["Joint plan (Exp 13)"]
    jobs = [(s, j) for s in SETS for j in range(ts.manifest()["files"][f"ML/{s}"]["tasks"])]
    same, n, diff = 0, 0, []
    with Pool(a.workers) as pool:
        for s, j, v in pool.imap_unordered(_base, jobs, chunksize=2):
            d = ts.load("ML", s)
            key = (int(d["droplets"]), int(d["size"]), f"k{int(d['droplets'])}_b{float(d['blockage']):g}_s{int(d['task'][j])}.pkl")
            eq = abs(v - stored[key]) < 1e-12
            same += eq; n += 1
            if not eq:
                diff.append(f"{s} task {int(d['task'][j])}: {v:.3f} (stored {stored[key]:.3f})")
    line1 = f"Part 1: {same} of {n} tasks give Exp 20's 'Joint plan (Exp 13)' test value exactly ({time.time() - t0:.0f} s)"
    print(line1, flush=True)
    t1 = time.time()
    path = os.path.join(OUT, "ML_results.csv")
    runner.run("ML", out=path, workers=a.workers)
    line2 = f"Part 2 run: {time.time() - t1:.0f} s"
    print(line2, flush=True)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        scoring.main([path, "--ref", "Joint planning", "--slack", "2.0", "--out", os.path.join(OUT, "ML_scored")])
    open(os.path.join(OUT, "ML_scored_table.txt"), "w").write(buf.getvalue())
    txt = "\n".join(["# Experiment 31: track ML through the runner", "", line1] + ["    " + x for x in diff[:30]]
                    + ["", line2, "", "## v1.0 (2x, t <= D), reference joint planning", "", "```",
                       buf.getvalue().rstrip(), "```"]) + "\n"
    open(os.path.join(OUT, "SUMMARY.md"), "w", newline="\n").write(txt)
    print(txt)
    print(f"done in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
