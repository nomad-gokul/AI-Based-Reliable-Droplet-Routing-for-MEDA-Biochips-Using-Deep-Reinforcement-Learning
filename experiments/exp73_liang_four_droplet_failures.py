"""
Experiment 73: why the Experiment 21 planner fails with 4 droplets in Liang et al.'s simulator (backlog S4).

Liang et al.'s 30 x 60 chip, degrade 0.5, chips 0-4, first 400 games each (fresh-ish chips), the health-aware
PlannerAgent. For every game where some droplet did not arrive, each unfinished droplet's failure is classed by
its trajectory:
  * goal blocked: at the end its goal centre is too close (their contamination distance) to another droplet that
    is resting at its own goal, so the planner's spacing penalty keeps it out;
  * stuck: in the last 30 steps it visited at most 3 distinct centres, split by why: its 7 x 7 footprint has move
    probability under 0.3 (worn electrodes), another unfinished droplet is within twice the contamination distance
    (facing another droplet), a droplet that has arrived rests within that distance on its way (behind a droplet
    at its goal), or none of these (alone);
  * slow: still moving (more than 3 centres in the last 30 steps) when the step limit came.

    python experiments/exp73_liang_four_droplet_failures.py
"""
import math
import os
import sys
from collections import Counter
from multiprocessing import Pool

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from medaroute import liang_env as le                            # noqa: E402

OUT = os.path.join(ROOT, "results", "liang_four_droplets")
GAMES = 400


class Tracer:
    def __init__(self):
        self.p = le.PlannerAgent()

    def reset(self, env):
        self.p.reset(env)
        self.hist = []

    def act(self, env):
        self.hist.append([(d.y_center, d.x_center) for d in env.routing_manager.droplets])
        return self.p.act(env)


def job(arg):
    n, chip = arg
    env = le.make_env(30, 60, n, 0.5, seed=chip)
    tasks = le.task_list(env, GAMES, chip)
    tr = Tracer()
    cnt, games_failed = Counter(), 0
    for t in tasks:
        r = le.run_episode(env, t, tr)
        if r["success"]:
            continue
        games_failed += 1
        rm = env.routing_manager
        status = rm.getTaskStatus()
        pos = [(d.y_center, d.x_center) for d in rm.droplets]
        goals = [(d.y_center, d.x_center) for d in rm.destinations]
        for i in range(n):
            if status[i]:
                continue
            blocked = any(status[j] and math.hypot(goals[i][0] - pos[j][0], goals[i][1] - pos[j][1]) < le.SAFE
                          for j in range(n) if j != i)
            last = {h[i] for h in tr.hist[-30:]}
            pmove = le.move_prob_map(env.m_health)[pos[i]]
            near = any(not status[j] and math.hypot(pos[i][0] - pos[j][0], pos[i][1] - pos[j][1]) < 2 * le.SAFE
                       for j in range(n) if j != i)
            if blocked:
                cnt["goal blocked"] += 1
            elif len(last) > 3:
                cnt["slow"] += 1
            elif pmove < 0.3:
                cnt["stuck on worn electrodes"] += 1
            elif near:
                cnt["stuck facing another droplet"] += 1
            elif any(status[j] and math.hypot(pos[i][0] - pos[j][0], pos[i][1] - pos[j][1]) < 2 * le.SAFE
                     for j in range(n) if j != i):
                cnt["stuck behind a droplet resting at its goal"] += 1
            else:
                cnt["stuck, alone"] += 1
    return n, chip, games_failed, cnt


def main():
    os.makedirs(OUT, exist_ok=True)
    with Pool(4) as pool:
        res = pool.map(job, [(n, c) for n in (2, 3, 4) for c in range(5)])
    md = ["# Experiment 73: failure causes of the Exp 21 planner in Liang et al.'s simulator (degrade 0.5, 5 chips x 400 games)", "",
          "| droplets | games failed | unfinished droplets | goal blocked | stuck facing another droplet | stuck behind a droplet at its goal | stuck on worn electrodes | stuck, alone | slow |",
          "|---|---|---|---|---|---|---|---|---|"]
    for n in (2, 3, 4):
        f = sum(r[2] for r in res if r[0] == n)
        c = sum((r[3] for r in res if r[0] == n), Counter())
        tot = sum(c.values()) or 1
        md.append(f"| {n} | {f} of {5 * GAMES} ({100 * f / (5 * GAMES):.1f} %) | {tot} | " + " | ".join(
            f"{100 * c[k] / tot:.0f} %" for k in ("goal blocked", "stuck facing another droplet", "stuck behind a droplet resting at its goal", "stuck on worn electrodes",
                                                  "stuck, alone", "slow")) + " |")
    open(os.path.join(OUT, "SUMMARY.md"), "w").write("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
