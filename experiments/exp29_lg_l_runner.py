"""
Experiment 29 - Tracks LG (Liang meda-env) and L (lifetime wear) through the benchmark runner
(backlog Q2b / R3).

Part 1, reproduction:
  LG  every Exp 21 planner game (n = 2, 3, 4 droplets x degrade 0.0, 1.0 x chips 0-4 x 3 routers
      x 2,000 games) against Exp 21's games.csv (read from the meda-liang worktree), game by game
      (clean success and steps).
Part 2, benchmark v1.0:
  LG  the new degrade 0.5 settings (n = 2, 3, 4), 5 chips x 3 routers x 2,000 games
  L   simple and elfar wear, chips 2-11, the 4 Exp 11 routers, the first 1,000 jobs (Exp 11's
      length), 2:1 shapes, deadline T_r2, eventual budget 10 T
  scored with medaroute.seq_scoring (bootstrap over chips).
Every chip run is cached in results/runner_seq/cache/ (laptop only).

  python experiments/exp29_lg_l_runner.py [--workers 14] [--part 1 2]
Outputs: results/runner_lg_l/
"""
import argparse
import contextlib
import csv
import io
import os
import sys
import time
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from medaroute import runner, seq_scoring as sq  # noqa: E402
from medaroute import lifetime_wear as lw  # noqa: E402

RES = os.path.join(ROOT, "results")
OUT = os.path.join(RES, "runner_lg_l")
CACHE = os.path.join(RES, "runner_seq", "cache")
GAMES = os.environ.get("MEDA_LIANG_GAMES", r"C:\Users\Gokul\meda-liang\results\liang_benchmark\games.csv")


def log(msg):
    print(msg, flush=True)


def part1(workers):
    stored = defaultdict(list)
    for r in csv.DictReader(open(GAMES)):
        stored[(int(r["agents"]), float(r["degrade"]), int(r["chip"]), r["method"])].append(r)
    lines, tot, same = [], 0, 0
    for n in (2, 3, 4):
        for deg in (0.0, 1.0):
            s = f"n{n}_d{deg:.1f}"
            t0 = time.time()
            res = runner.run_sequence("LG", [s], list(runner.LG_ROUTERS), workers=workers, cache=CACHE)
            ok = bad = 0
            for (_, _, p, c, _, _), r in res:
                st = sorted(stored[(n, deg, c, p)], key=lambda x: int(x["game"]))
                eq = (len(st) == len(r["ok"]) and np.array_equal(r["ok"], np.array([int(x["clean"]) for x in st], bool))
                      and np.array_equal(r["t"], np.array([int(x["steps"]) for x in st], float)))
                ok += eq; bad += not eq
            tot += ok + bad; same += ok
            lines.append(f"LG {s}: {ok} of {ok + bad} chip runs identical game by game ({time.time() - t0:.0f} s)")
            log(lines[-1])
    return [f"Part 1: {same} of {tot} chip runs (2,000 games each) identical"] + lines


def part2(workers):
    lines = []
    for track, settings, pols, ref in (("LG", ["n2_d0.5", "n3_d0.5", "n4_d0.5"], list(runner.LG_ROUTERS),
                                        "Health-aware planner"),
                                       ("L", ["simple", "elfar"], lw.METHODS, "Health- and velocity-aware reshaping")):
        t0 = time.time()
        jobs, end = os.path.join(OUT, f"{track}_v1_jobs.csv"), os.path.join(OUT, f"{track}_v1_end.csv")
        runner.run_sequence(track, settings, pols, n_jobs=1000 if track == "L" else None, max_aspect=2.0,
                            out=jobs, end=end, workers=workers, cache=CACHE, log=log)
        lines.append(f"{track} v1.0 run: {time.time() - t0:.0f} s")
        log(lines[-1])
        for s in settings + [None]:
            buf = io.StringIO()
            name = f"{track}_v1_{s or 'pooled'}"
            args = [jobs, "--ref", ref, "--end", end, "--out", os.path.join(OUT, name)]
            if s:
                args += ["--settings", s]
            with contextlib.redirect_stdout(buf):
                sq.main(args)
            open(os.path.join(OUT, name + "_table.txt"), "w").write(buf.getvalue())
            lines += [f"### {name}", "```", buf.getvalue().rstrip(), "```"]
            log(buf.getvalue())
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=14)
    ap.add_argument("--part", type=int, nargs="+", default=[1, 2])
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    rep = ["# Experiment 29: tracks LG and L through the runner", ""]
    if 1 in a.part:
        rep += part1(a.workers) + [""]
    if 2 in a.part:
        rep += ["## Part 2: benchmark v1.0", ""] + part2(a.workers)
    open(os.path.join(OUT, f"SUMMARY_part{''.join(map(str, a.part))}.md"), "w", newline="\n").write("\n".join(rep) + "\n")
    log(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
