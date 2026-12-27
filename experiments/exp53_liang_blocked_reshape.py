"""
Experiment 53 - reshaping in Liang et al.'s simulator on chips with blocked patches (backlog S2, second part).

Experiment 52 measured the reshaping planner on Liang et al.'s own wear model (each electrode degrades at
its own random rate), where every shape covers about the same random electrodes. Here the chip instead has
patches of nearly dead electrodes (health 0.05), as on the benchmark's B tracks: random rectangles 2-6
electrodes on a side, placed until a fraction b of the chip is covered, no further wear. Same 30 x 60 chip,
2 droplets, their move and arrival rules; 500 tasks per chip, 5 chips per b; the Experiment 21 health-aware
planner against ShapedPlannerAgent on the same chips, tasks and (as far as the shared dice allow) dice.

  python experiments/exp53_liang_blocked_reshape.py
Outputs: results/liang_reshape_planner/blocked_games.csv, SUMMARY_blocked.md
"""
import csv, os, random, sys, time
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from medaroute import liang_env as le

OUT = os.path.join(ROOT, "results", "liang_reshape_planner")
W, L, N = 30, 60, 2
BLOCKED = (0.05, 0.10, 0.20, 0.30)
CHIPS, GAMES = 5, 500
DEAD = 0.05


def patches(b, rng):
    h = np.ones((W, L))
    while (h < 1).mean() < b:
        ph, pw = rng.integers(2, 7, 2)
        y, x = rng.integers(0, W - ph + 1), rng.integers(0, L - pw + 1)
        h[y:y + ph, x:x + pw] = DEAD
    return h


def usable(task, h):
    """Skip tasks whose start or goal 7 x 7 footprint is mostly dead (no router could move it)."""
    p = le.move_prob_map(h)
    return all(p[c] > 0.5 for c in task[0] + task[1])


def job(arg):
    b, chip, method = arg
    t0 = time.time()
    env = le.make_env(W, L, N, 0.0, seed=chip)
    h = patches(b, np.random.default_rng(1000 * chip + int(100 * b)))
    tasks = [t for t in le.task_list(env, 4 * GAMES, chip) if usable(t, h)][:GAMES]
    pol = le.ShapedPlannerAgent() if method == "reshape" else le.PlannerAgent(health_aware=True)
    random.seed(77 + chip)
    rows = []
    for g, t in enumerate(tasks):
        env.m_health = h.copy()
        r = le.run_episode(env, t, pol, reshape=(method == "reshape"))
        rows.append(dict(blocked=b, chip=chip, game=g, method=method, success=r["success"], clean=r["clean"],
                         steps=r["steps"], arrived=r["arrived"]))
    print(f"{method} b={b} chip {chip}: {np.mean([r['success'] for r in rows]) * 100:.1f}% ({len(rows)} tasks) "
          f"in {time.time() - t0:.0f}s", flush=True)
    return rows


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    jobs = [(b, c, m) for b in BLOCKED for c in range(CHIPS) for m in ("planner", "reshape")]
    with Pool(4) as pool:
        rows = [r for out in pool.map(job, jobs) for r in out]
    with open(os.path.join(OUT, "blocked_games.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    md = ["# Experiment 53: reshaping planner, Liang et al.'s simulator, chips with blocked patches", "",
          "| blocked | planner all arrived | reshaping planner | gain (pts, 95 % CI over chips) | clean (no too-close step) planner / reshaping |",
          "|---|---|---|---|---|"]
    for b in BLOCKED:
        acc = {m: [np.mean([r["success"] for r in rows if r["blocked"] == b and r["chip"] == c and r["method"] == m]) * 100
                   for c in range(CHIPS)] for m in ("planner", "reshape")}
        cl = {m: np.mean([r["clean"] for r in rows if r["blocked"] == b and r["method"] == m]) * 100 for m in acc}
        d = np.array(acc["reshape"]) - np.array(acc["planner"])
        ci = 2.776 * d.std(ddof=1) / np.sqrt(len(d))
        md.append(f"| {b:.2f} | {np.mean(acc['planner']):.1f} % | {np.mean(acc['reshape']):.1f} % | {d.mean():+.1f} +- {ci:.1f} | "
                  f"{cl['planner']:.1f} / {cl['reshape']:.1f} % |")
    open(os.path.join(OUT, "SUMMARY_blocked.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))
