"""
Experiment 7b - How much better than health-aware A* can ANY single-droplet router be?

On a chip that does not change during the task, the router that maximises the
chance of arriving before the deadline can be computed exactly by dynamic
programming over (droplet position, steps left):

  V_t(u) = max over moves a of  p(u) * V_{t-1}(u + a) + (1 - p(u)) * V_{t-1}(u)
  V_t(goal) = 1,  V_0(u) = 0 elsewhere

(a failed move leaves the droplet where it is). This is an upper bound for every
router that moves one 3x3 droplet in the 8 directions, learned ones included.
It is run on Experiment 6/7's exact tasks (12x12 chip, 300 tasks per level).

  python experiments/exp7b_optimal_bound.py
Output: results/health_ppo/optimal_bound.csv
"""
import copy, csv, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute.blockage import BlockageEnv
from medaroute.env import ACTIONS
from medaroute.routers import astar, run_router, ROUTERS

LEVELS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
N, SLACK = 300, 1.5
OUT = os.path.join(HERE, "..", "results", "health_ppo")


def deadline_optimal(env, T):
    p = np.nan_to_num(env.move_prob_map(), nan=0.0)
    H, W = p.shape
    valid = np.zeros((H, W), bool); valid[env.r:H - env.r, env.r:W - env.r] = True
    V = np.zeros((T + 1, H, W)); V[:, env.goal[0], env.goal[1]] = 1.0
    best = np.zeros((T + 1, H, W), int)
    for t in range(1, T + 1):
        P = np.pad(V[t - 1], 1, constant_values=-1)
        nb = np.stack([P[1 + dy:1 + dy + H, 1 + dx:1 + dx + W] for dy, dx in ACTIONS])
        nb[:, ~valid] = -1
        nb = np.where(nb < 0, V[t - 1][None], nb)          # a move off the chip keeps it in place
        q = p * nb + (1 - p) * V[t - 1]
        best[t], V[t] = q.argmax(0), q.max(0)
        V[t, env.goal[0], env.goal[1]] = 1.0
    return V, best


rows = []
for li, b in enumerate(LEVELS):
    cnt = {"A*": 0, "Health-aware A*": 0, "Deadline-optimal (exact)": 0}
    for seed in range(N):
        base = BlockageEnv(b, height=12, width=12, droplet_radius=1, min_task_distance=3, observe_health=False)
        base.reset(seed=100_000 * li + seed, options={"new_chip": True})        # exp6 / exp7 tasks
        T = math.ceil(SLACK * max(1, len(astar(base, base.pos, base.goal))))
        for m in ("A*", "Health-aware A*"):
            e = copy.deepcopy(base); e.max_steps = T
            cnt[m] += run_router(e, ROUTERS[m])["success"]
        e = copy.deepcopy(base); e.max_steps = T
        V, best = deadline_optimal(e, T)
        while True:
            _, _, term, trunc, _ = e.step(int(best[e.max_steps - e.steps][e.pos]))
            if term or trunc:
                break
        cnt["Deadline-optimal (exact)"] += term
    for m, c in cnt.items():
        rows.append({"blockage": b, "method": m, "success_deadline": c, "n": N})
    print(f"{b:>4.0%}  " + "  ".join(f"{m} {c}" for m, c in cnt.items()), flush=True)

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "optimal_bound.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
print("saved to", OUT)
