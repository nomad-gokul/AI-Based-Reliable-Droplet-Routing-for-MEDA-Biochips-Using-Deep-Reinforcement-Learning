"""
A 20-line example router for track B (single droplet, blockage): step greedily towards the goal,
preferring the healthiest neighbouring footprint. Runs it next to the two reference routers on one frozen task set (v1.0 rule):

    python benchmark/examples/greedy_router.py hard_worn_b0.30
"""
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit("benchmark", 1)[0])
from medaroute import runner, scoring  # noqa: E402
from medaroute.env import ACTIONS  # noqa: E402


def greedy(env, start, goal, max_len=400):
    """planner(env, start, goal) -> list of action indices (the track B router interface)."""
    pos, path = tuple(start), []
    while pos != tuple(goal) and len(path) < max_len:
        best = None
        for a, (dy, dx) in enumerate(ACTIONS):
            nxt = (pos[0] + dy, pos[1] + dx)
            if not env.valid(nxt):
                continue
            dist = max(abs(nxt[0] - goal[0]), abs(nxt[1] - goal[1]))
            ys, xs = env._fp(nxt)
            key = (dist, -float(np.mean(env.health[ys, xs])))
            best = min(best, (key, a, nxt)) if best else (key, a, nxt)
        if best is None:
            return None
        path.append(best[1]); pos = best[2]
    return path if pos == tuple(goal) else None


if __name__ == "__main__":
    setting = sys.argv[1] if len(sys.argv) > 1 else "hard_worn_b0.30"
    rows = runner.run_B(setting, dict(runner.b_routers(), Greedy=greedy))
    for name in ("A*", "Health-aware A*", "Greedy"):
        r = [x for x in rows if x[3] == name]
        d = {"ok": np.array([x[4] for x in r]), "t": np.array([x[5] for x in r], float),
             "T": np.array([x[6] for x in r], float)}
        print(f"{setting} {name:16s} on-time {scoring.on_time(d, 1.5).mean():6.1%}  "
              f"eventual {scoring.eventual(d).mean():6.1%}")
