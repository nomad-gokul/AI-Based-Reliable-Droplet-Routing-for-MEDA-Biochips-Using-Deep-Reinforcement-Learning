"""
Experiment 52 - a health-aware reshaping planner in Liang et al.'s simulator (backlog S2 / A2).

Experiment 22 found little local headroom for reshaping in Liang et al.'s simulator (+0.01 to +0.03
move-success probability at the same centre). This measures the path-level gain: ShapedPlannerAgent
plans over (shape, centre) with the four equal-area reshapes as extra actions, against the
Experiment 21 health-aware planner, on the same chips (same seed, so the same degradable electrodes)
and the same task list, 2,000 games in a row per chip so the chips wear as the router uses them.
Each method wears its own copy of the chip.

  python experiments/exp52_liang_reshape_planner.py --agents 2 --degrade 0.5 1.0
Outputs: results/liang_reshape_planner/games_<n>.csv (per game) and SUMMARY.md
"""
import argparse, csv, os, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from medaroute import liang_env as le

OUT = os.path.join(ROOT, "results", "liang_reshape_planner")
W, L = 30, 60
METHODS = ("planner", "reshape")


def job(arg):
    n, deg, chip, games, method = arg
    t0 = time.time()
    env = le.make_env(W, L, n, deg, seed=chip)
    tasks = le.task_list(env, games, chip)
    pol = le.ShapedPlannerAgent() if method == "reshape" else le.PlannerAgent(health_aware=True)
    rows = []
    for g, t in enumerate(tasks):
        r = le.run_episode(env, t, pol, reshape=(method == "reshape"))
        rows.append(dict(agents=n, degrade=deg, chip=chip, game=g, method=method, success=r["success"],
                         clean=r["clean"], steps=r["steps"], arrived=r["arrived"], score=round(r["score"], 3)))
    print(f"{method} n={n} degrade {deg} chip {chip}: {np.mean([r['success'] for r in rows]) * 100:.1f}% "
          f"in {time.time() - t0:.0f}s", flush=True)
    return rows


def summarise(rows, games):
    q = games // 4
    md = ["| droplets | degrade | games | planner all arrived | reshaping planner | gain (pts, 95 % CI over chips) | steps planner / reshaping |",
          "|---|---|---|---|---|---|---|"]
    for n in sorted({r["agents"] for r in rows}):
        for d in sorted({r["degrade"] for r in rows}):
            for qq in range(4):
                chips = sorted({r["chip"] for r in rows if r["agents"] == n and r["degrade"] == d})
                acc = {m: [] for m in METHODS}
                st = {m: [] for m in METHODS}
                for c in chips:
                    for m in METHODS:
                        sel = [r for r in rows if r["agents"] == n and r["degrade"] == d and r["chip"] == c
                               and r["method"] == m and qq * q <= r["game"] < (qq + 1) * q]
                        acc[m].append(np.mean([r["success"] for r in sel]) * 100)
                        st[m].append(np.mean([r["steps"] for r in sel if r["success"]] or [np.nan]))
                diff = np.array(acc["reshape"]) - np.array(acc["planner"])
                ci = 2.776 * diff.std(ddof=1) / np.sqrt(len(diff)) if len(diff) > 1 else 0.0
                md.append(f"| {n} | {d} | {qq * q + 1}-{(qq + 1) * q} | {np.mean(acc['planner']):.1f} % | "
                          f"{np.mean(acc['reshape']):.1f} % | {diff.mean():+.1f} +- {ci:.1f} | "
                          f"{np.nanmean(st['planner']):.1f} / {np.nanmean(st['reshape']):.1f} |")
    return md


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--agents", type=int, nargs="+", default=[2])
    p.add_argument("--degrade", type=float, nargs="+", default=[0.5, 1.0])
    p.add_argument("--chips", type=int, nargs="+", default=[0, 1, 2, 3, 4])
    p.add_argument("--games", type=int, default=2000)
    p.add_argument("--procs", type=int, default=4)
    args = p.parse_args()
    os.makedirs(OUT, exist_ok=True)
    jobs = [(n, d, c, args.games, m) for n in args.agents for d in args.degrade for c in args.chips for m in METHODS]
    t0 = time.time()
    with Pool(min(args.procs, len(jobs))) as pool:
        rows = [r for out in pool.map(job, jobs) for r in out]
    for n in args.agents:
        sel = [r for r in rows if r["agents"] == n]
        with open(os.path.join(OUT, f"games_{n}.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, list(sel[0].keys()))
            w.writeheader(); w.writerows(sel)
    md = ["# Experiment 52: reshaping planner in Liang et al.'s simulator", ""] + summarise(rows, args.games)
    open(os.path.join(OUT, f"SUMMARY_{'_'.join(map(str, args.agents))}.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))
    print(f"total {time.time() - t0:.0f}s")
