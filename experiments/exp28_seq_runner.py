"""
Experiment 28 - Sequence tracks D and S through the benchmark runner (backlog Q2b, R3 part 2).

Part 1, reproduction (legacy library: max aspect ratio 3, deadline T_r3):
  D  h0.05_c1 / h0.05_c2, chips 0-9, 5 controllers, first 400 jobs  vs  Exp 25 per-job files
     (results/hidden_defects_jobs/h0.05_c{1,2}_f5e-5/)
  S  pcb, chips 0-9, every stored policy, first 600 jobs  vs  Exp 17 base (results/sensing/base/)
     sim, chips 0-9, every stored policy, 600 jobs        vs  Exp 17 sim_params
  compared job by job (ok, got, t, cumulative reads).
Part 2, benchmark v1.0 (Elfar's 2:1 library for routers and deadline, T_r2):
  D  2 settings x 10 chips x 5 controllers x the first 400 jobs (Exp 18's length)
  S  2 settings x 10 chips (0-9; the spec's 20 later) x 8 policies x the first 600 jobs (Exp 17's)
  (a first try with the full 1,000-job lists took ~25 min per chip run: after the chip's usable life
  of ~250 jobs every job runs up to its 10 T budget on a worn-out chip.)
Every chip run is cached in results/runner_seq/cache/ (laptop only), so the script can be restarted.
Part 1 checks only the (chip, policy) pairs that were stored (full_step: 3 chips).
  scored with medaroute.seq_scoring (bootstrap over chips).

  python experiments/exp28_seq_runner.py [--workers 14] [--part 1 2]
Outputs: results/runner_seq/
"""
import argparse
import contextlib
import glob
import io
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from medaroute import runner, seq_scoring as sq  # noqa: E402

RES = os.path.join(ROOT, "results")
OUT = os.path.join(RES, "runner_seq")
D_POL = ["oracle", "elfar", "counts", "blacklist", "ours"]
S_POL = ["oracle", "blind", "counts", "none", "full_job", "periodic", "ours", "route_all"]


def stored_runs(folder):
    out = {}
    for f in sorted(glob.glob(os.path.join(folder, "chip*_*.npz"))):
        b = os.path.basename(f)[:-4]
        out[(int(b[4:6]), b[7:])] = f
    return out


def log(msg):
    print(msg, flush=True)


CACHE = os.path.join(OUT, "cache")


def part1(workers):
    lines, tot, same = [], 0, 0
    checks = [("D", "h0.05_c1", os.path.join(RES, "hidden_defects_jobs", "h0.05_c1_f5e-5"), 400),
              ("D", "h0.05_c2", os.path.join(RES, "hidden_defects_jobs", "h0.05_c2_f5e-5"), 400),
              ("S", "pcb", os.path.join(RES, "sensing", "base"), 600),
              ("S", "sim", os.path.join(RES, "sensing", "sim_params"), 600)]
    for track, setting, folder, n in checks:
        st = {k: v for k, v in stored_runs(folder).items() if k[0] < 10}
        t0 = time.time()
        res, groups = [], {}
        for p in sorted({p for _, p in st}):                 # policies with the same stored chips run together
            groups.setdefault(tuple(sorted(c for c, q in st if q == p)), []).append(p)
        for cs, pols in groups.items():
            res += runner.run_sequence(track, [setting], pols, chips=list(cs), n_jobs=n, max_aspect=3.0,
                                       workers=workers, cache=CACHE)
        ok_runs = 0
        bad = []
        for (tr, s, p, c, _, _), r in res:
            if (c, p) not in st:
                continue
            z = np.load(st[(c, p)])
            m = len(z["met"])
            eq = (np.array_equal(r["ok"][:m], z["met"]) and np.array_equal(r["got"][:m], z["got"])
                  and np.allclose(r["t"][:m], z["time"]) and np.array_equal(np.cumsum(r["reads"])[:m], z["reads"]))
            tot += 1; same += eq; ok_runs += eq
            if not eq:
                first = int(np.argmax(r["ok"][:m] != z["met"])) if not np.array_equal(r["ok"][:m], z["met"]) else -1
                bad.append(f"chip {c} {p} (first differing job {first})")
        n_st = len(st)
        lines.append(f"{track} {setting}: {ok_runs} of {n_st} stored chip runs identical job by job "
                     f"({time.time() - t0:.0f} s)" + ("; differ: " + ", ".join(bad) if bad else ""))
        print(lines[-1], flush=True)
    return [f"Part 1: {same} of {tot} chip runs identical"] + lines


def part2(workers):
    lines = []
    for track, settings, pols, ref in (("D", ["h0.05_c1", "h0.05_c2"], D_POL, "counts"),
                                       ("S", ["pcb", "sim"], S_POL, "ours")):
        t0 = time.time()
        jobs, end = os.path.join(OUT, f"{track}_v1_jobs.csv"), os.path.join(OUT, f"{track}_v1_end.csv")
        chips = None if track == "D" else list(range(10))
        runner.run_sequence(track, settings, pols, chips=chips, n_jobs=400 if track == "D" else 600, max_aspect=2.0,
                            out=jobs, end=end, workers=workers, cache=CACHE, log=log)
        lines.append(f"{track} v1.0 run: {time.time() - t0:.0f} s")
        print(lines[-1], flush=True)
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
            print(buf.getvalue(), flush=True)
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=14)
    ap.add_argument("--part", type=int, nargs="+", default=[1, 2])
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    rep = ["# Experiment 28: sequence tracks D and S through the runner", ""]
    if 1 in a.part:
        rep += part1(a.workers) + [""]
    if 2 in a.part:
        rep += ["## Part 2: benchmark v1.0 (2:1 shapes, deadline T_r2)", ""] + part2(a.workers)
    open(os.path.join(OUT, f"SUMMARY_part{''.join(map(str, a.part))}.md"), "w", newline="\n").write("\n".join(rep) + "\n")
    print(f"done in {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
