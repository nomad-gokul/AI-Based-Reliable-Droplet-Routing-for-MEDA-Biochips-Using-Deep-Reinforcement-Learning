"""
Experiment 33 - Learned routers on the benchmark (backlog R1): Exp 7's PPO agents on track B soft12.

Track B soft12 = Exp 6's 12x12 soft-blockage tasks (b = 0.1-0.9, 300 tasks each), the chip size the
PPO agents of Exp 7 were trained on. Routers: A*, health-aware A* and Exp 7's final agents (PPO
without health, PPO with the health map, health-aware PPO with A* warm start; 3 seeds each; models
read from the main checkout's results/health_ppo/models, unchanged). Compared with Exp 7's stored
results/health_ppo/runs_final.csv, then scored with the v1.0 rule.

  python experiments/exp33_ppo_board.py [--workers 9]
Outputs: results/runner_ppo/
"""
import argparse
import contextlib
import csv
import io
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from medaroute import runner, scoring, tasksets as ts  # noqa: E402

RES = os.path.join(ROOT, "results")
OUT = os.path.join(RES, "runner_ppo")
LAB = {"nohealth": "PPO (no health)", "health": "PPO (health map)", "ego_bc": "Health-aware PPO (warm start)"}


def one(s):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    import torch
    torch.set_num_threads(1)
    return runner.run_B(s) + runner.run_B_agents(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=9)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    sets = [n for t, n, _ in ts.settings() if t == "B" and n.startswith("soft12")]
    rows = []
    with Pool(a.workers) as pool:
        for r in pool.imap_unordered(one, sets):
            rows += r
            print(f"  {r[0][1]} done ({time.time() - t0:.0f} s)", flush=True)
    rows.sort(key=lambda r: (r[1], r[2], r[3]))
    path = os.path.join(OUT, "B12_results.csv")
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(runner.FIELDS); w.writerows(rows)
    data = scoring.load(path)
    n = same = 0
    lines = []
    for r in csv.DictReader(open(os.path.join(RES, "health_ppo", "runs_final.csv"))):
        s = f"soft12_b{float(r['blockage']):.2f}"
        name = r["method"] if r["variant"] in ("A*", "Health-aware A*") else f"{LAB[r['variant']]}, seed {r['seed']}"
        d = data[s][name]
        on, ev = int(scoring.on_time(d, 1.5, "<=").sum()), int(scoring.eventual(d).sum())
        eq = on == int(r["success_deadline"]) and ev == int(r["success_no_deadline"])
        n += 1; same += eq
        if not eq:
            lines.append(f"{s} {name}: on-time {on} (stored {r['success_deadline']}), eventual {ev} "
                         f"(stored {r['success_no_deadline']})")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        scoring.main([path, "--ref", "Health-aware A*", "--slack", "1.5", "--out", os.path.join(OUT, "B12_scored")])
    open(os.path.join(OUT, "B12_scored_table.txt"), "w").write(buf.getvalue())
    # seed means of the learned agents per setting (for the board)
    per = list(csv.DictReader(open(os.path.join(OUT, "B12_scored_per_setting.csv"))))
    agg = []
    for s in sorted({p["setting"] for p in per}):
        for lab in list(LAB.values()):
            v = [float(p["on_time"]) for p in per if p["setting"] == s and p["router"].startswith(lab + ",")]
            agg.append(f"{s} {lab}: mean over 3 seeds {100 * np.mean(v):.1f} % (min {100 * min(v):.1f}, max {100 * max(v):.1f})")
    txt = "\n".join(["# Experiment 33: Exp 7's PPO agents on track B soft12", "",
                     f"{same} of {n} setting x router rows equal Exp 7 (on-time with '<=', eventual)"]
                    + ["    " + x for x in lines] + ["", "## v1.0 score (1.5x, reference health-aware A*)", "", "```",
                                                     buf.getvalue().rstrip(), "```", "", "## Seed means", ""]
                    + ["- " + x for x in agg]) + "\n"
    open(os.path.join(OUT, "SUMMARY.md"), "w", newline="\n").write(txt)
    print(txt)
    print(f"done in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
