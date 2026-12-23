"""
Experiment 30 - Track R (reshaping under blockage, Exp 9) through the benchmark runner.

All 17 frozen R settings (soft b = 0.1-0.9, hard b = 0.02-0.20) x 300 tasks x Exp 9's four
routers, one run per task with the eventual budget; compared with Exp 9's stored counts
(results/reshaping/reshaping_results_{soft,hard}.csv) and scored with the v1.0 rule.

  python experiments/exp30_r_runner.py [--workers 14]
Outputs: results/runner_r/
"""
import argparse
import contextlib
import csv
import io
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from medaroute import runner, scoring  # noqa: E402

RES = os.path.join(ROOT, "results")
OUT = os.path.join(RES, "runner_r")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=14)
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    path = os.path.join(OUT, "R_results.csv")
    runner.run("R", out=path, workers=a.workers)
    data = scoring.load(path)
    lines, n, same = [], 0, 0
    for mode in ("soft", "hard"):
        for r in csv.DictReader(open(os.path.join(RES, "reshaping", f"reshaping_results_{mode}.csv"))):
            s = f"{mode}_b{float(r['blockage']):.2f}"
            d = dict(data[s][r["method"]])
            d["T"] = d["T"].clip(min=1)                        # unreachable tasks: Exp 9 used L = 1
            on = int(scoring.on_time(d, 1.5, "<=").sum()); ev = int(scoring.eventual(d).sum())
            eq = on == int(r["success_deadline"]) and ev == int(r["success_no_deadline"])
            n += 1; same += eq
            lines.append(f"{s:12s} {r['method']:28s} on-time {on:3d} (stored {r['success_deadline']:>3s}) "
                         f"eventual {ev:3d} (stored {r['success_no_deadline']:>3s}) {'OK' if eq else 'DIFF'}")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        scoring.main([path, "--ref", "Health-aware A*", "--slack", "1.5", "--out", os.path.join(OUT, "R_scored")])
    txt = "\n".join([f"# Experiment 30: track R through the runner", "",
                     f"{same} of {n} setting x router rows equal Exp 9 (on-time with '<=', eventual)", ""]
                    + ["    " + x for x in lines] + ["", "## Scored (v1.0 rule, 1.5x, reference health-aware A*)",
                                                     "", "```", buf.getvalue().rstrip(), "```"]) + "\n"
    open(os.path.join(OUT, "R_scored_table.txt"), "w").write(buf.getvalue())
    open(os.path.join(OUT, "SUMMARY.md"), "w", newline="\n").write(txt)
    print(txt)
    print(f"done in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
