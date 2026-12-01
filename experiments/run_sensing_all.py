"""
Runs every configuration of Experiment 15 (sensing-aware routing) in parallel,
then writes the summary and figures. Finished runs are skipped, so it can be
stopped and restarted at any time.

  python experiments/run_sensing_all.py              # everything (10 chips)
  python experiments/run_sensing_all.py --chips 3    # quick version
  python experiments/run_sensing_all.py --workers 6
"""
import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "exp15_sensing_lifetime.py")
p = argparse.ArgumentParser()
p.add_argument("--chips", type=int, default=10)
p.add_argument("--tasks", type=int, default=600)
p.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
args = p.parse_args()

CORE = ["oracle", "blind", "counts", "none", "full_job", "periodic", "ours"]
ALL = CORE + ["ours_noreshape", "ours_nooutcome", "route_all", "random"]

# (tag, extra arguments, methods, chips)
CONFIGS = [("base", [], ALL, args.chips),
           ("base", [], ["full_step"], min(3, args.chips)),           # very slow and always last
           ("sim_params", ["--params", "sim"], CORE, args.chips),
           ("defects5", ["--defects", "0.05"], CORE, args.chips),
           ("faults_high", ["--fault", "3e-4"], CORE, args.chips),
           ("mismatch_k2", ["--k", "2"], CORE, args.chips),
           ("mismatch_k05", ["--k", "0.5"], CORE, args.chips),
           ("init_health", ["--a_min", "0.8"], CORE, args.chips),
           ("init_health_defects", ["--a_min", "0.8", "--defects", "0.05"], CORE, args.chips),
           ("omega0.3", ["--omega", "0.3"], ["full_job", "periodic", "ours", "route_all"], args.chips),
           ("omega0.1", ["--omega", "0.1"], ["full_job", "periodic", "ours", "route_all"], args.chips),
           ("omega0", ["--omega", "0"], ["full_job", "periodic", "ours", "route_all"], args.chips)]
for per in (5, 10, 50, 100):
    CONFIGS.append((f"base_period{per}", ["--period", str(per)], ["periodic"], args.chips))
for eta in (0.1, 0.25, 1.0, 2.0):
    CONFIGS.append((f"base_eta{eta:g}", ["--eta", str(eta)], ["ours"], args.chips))
CONFIGS.append(("size60", ["--size", "60", "--ports", "10"], ["oracle", "counts", "none", "full_job", "ours"],
                min(3, args.chips)))

jobs = []
for tag, extra, methods, n in CONFIGS:
    for c in range(n):
        for m in methods:
            jobs.append((tag, c, m, [sys.executable, EXP, "--tag", tag, "--tasks", str(args.tasks),
                                     "--chips", str(c), "--policies", m] + extra))
jobs.sort(key=lambda j: (j[2] == "full_step", j[0] == "size60"))     # slow ones last


def done(tag, c, m):
    return os.path.exists(os.path.join(HERE, "..", "results", "sensing", tag, f"chip{c:02d}_{m}.npz"))


todo = [j for j in jobs if not done(*j[:3])]
print(f"{len(jobs)} runs in total, {len(jobs) - len(todo)} already finished, {len(todo)} to do, "
      f"{args.workers} at a time", flush=True)
t0 = time.time()
with ThreadPoolExecutor(args.workers) as ex:
    futs = {ex.submit(subprocess.run, j[3], capture_output=True, text=True): j for j in todo}
    for k, f in enumerate(as_completed(futs), 1):
        tag, c, m, _ = futs[f]
        r = f.result()
        line = (r.stdout.strip().splitlines() or [r.stderr.strip()[-300:]])[-1]
        el = time.time() - t0
        eta = el / k * (len(todo) - k)
        print(f"[{k}/{len(todo)}] {tag:20s} {line}   (about {eta / 60:.0f} min left)", flush=True)

subprocess.run([sys.executable, os.path.join(HERE, "exp15_summary.py")])
subprocess.run([sys.executable, os.path.join(HERE, "exp15_figures.py")])
print("All done. Results are in results/sensing/ (SUMMARY.md and the .png figures).")
