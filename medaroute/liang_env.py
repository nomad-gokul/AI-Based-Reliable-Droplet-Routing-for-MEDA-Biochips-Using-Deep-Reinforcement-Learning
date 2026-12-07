"""
The published MEDA multi-droplet benchmark of Liang et al. (ICML 2021), used unchanged.

Liang, Zhou, Chan, Ho, Chakrabarty, Lee, "Parallel Droplet Control in MEDA Biochips
using Multi-Agent Reinforcement Learning", ICML 2021, released their simulator at
github.com/tcliang-tw/meda-env (Apache-2.0). This module downloads their meda.py
(pinned commit) on first use and imports it as it is. Only three things are adapted
so that the 2021 file runs today, none of which changes the simulation:
  * `gym` is mapped to `gymnasium` and PettingZoo's ParallelEnv to a plain base class
    when those packages are missing (only the class names are used);
  * their `random.seed(datetime.now())` (rejected by Python >= 3.11) receives an
    integer seed instead, which also makes runs reproducible.

Their simulator (meda.py):
  * chip w x l microelectrodes (30 x 60 in the paper), droplets 7 x 7 electrodes;
  * 8 actions: N/E/S/W move 3 electrodes, diagonals move 2 + 2;
  * a move succeeds with probability = mean health of the electrodes under the droplet;
  * health = tau^floor(n/50), tau ~ U[0.6, 1) per degradable electrode, n = actuations
    (a fraction `per_degrade` of the electrodes is degradable);
  * a droplet reaches its goal when its centre is closer than 6 to the goal centre;
  * "too close" (centres closer than 1.5 x (r_i + r_j) = 9) is the contamination
    event the MARL agents are trained to avoid (reward -0.8);
  * an episode lasts at most w + l steps.

Their agents observe only droplet / goal / other-droplet images, not electrode health.
"""
from __future__ import annotations

import importlib.util
import math
import os
import random
import sys
import types
import urllib.request

import numpy as np

COMMIT = "e0ba12a5ae85ea98d5a4dee9d21bb9c51510a675"
URL = f"https://raw.githubusercontent.com/tcliang-tw/meda-env/{COMMIT}/meda_env/meda.py"
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "liang_meda_env")

# their action set: (dy, dx) per action index (Action.N, E, S, W, NE, SE, SW, NW)
MOVES = [(-3, 0), (0, 3), (3, 0), (0, -3), (-2, 2), (2, 2), (2, -2), (-2, -2)]
R = 3            # droplet radius (7 x 7)
GOAL_DIST = 2 * R
SAFE = 1.5 * (2 * R)


def _stub_modules():
    try:
        import gym  # noqa: F401
    except ImportError:
        import gymnasium
        sys.modules["gym"] = gymnasium
    try:
        from pettingzoo.utils.env import ParallelEnv  # noqa: F401
    except Exception:
        pz = types.ModuleType("pettingzoo")
        pz_utils = types.ModuleType("pettingzoo.utils")
        pz_env = types.ModuleType("pettingzoo.utils.env")

        class ParallelEnv:
            pass
        pz_env.ParallelEnv = ParallelEnv
        pz.utils = pz_utils
        pz_utils.env = pz_env
        sys.modules.update({"pettingzoo": pz, "pettingzoo.utils": pz_utils,
                            "pettingzoo.utils.env": pz_env})


_MOD = None


def load():
    """Download (once) and import Liang et al.'s meda.py unchanged."""
    global _MOD
    if _MOD is not None:
        return _MOD
    os.makedirs(DATA, exist_ok=True)
    path = os.path.join(DATA, "meda.py")
    if not os.path.exists(path):
        print(f"Downloading Liang et al.'s simulator from {URL}")
        urllib.request.urlretrieve(URL, path)
    _stub_modules()
    spec = importlib.util.spec_from_file_location("liang_meda", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _MOD = mod
    return mod


def make_env(w=30, l=60, n_agents=2, per_degrade=0.0, seed=0):
    """Their MEDAEnv with a reproducible seed (chip degradation map + tasks)."""
    mod = load()
    mod.datetime = types.SimpleNamespace(now=lambda: seed)   # their random.seed(datetime.now())
    random.seed(seed)
    np.random.seed(seed)
    env = mod.MEDAEnv(w, l, n_agents, b_degrade=per_degrade > 0, per_degrade=per_degrade)
    return env


def task_list(env, n, seed):
    """n task sets drawn with their own generator, stored so every method gets the same."""
    state = random.getstate()
    random.seed(10_000 + seed)
    rm = env.routing_manager
    tasks = []
    for _ in range(n):
        rm.refresh()
        tasks.append(([(d.y_center, d.x_center) for d in rm.droplets],
                      [(d.y_center, d.x_center) for d in rm.destinations]))
    random.setstate(state)
    return tasks


def set_task(env, task):
    """Their reset(), but with a stored task instead of a fresh random one."""
    mod = load()
    rm = env.routing_manager
    starts, goals = task
    mk = lambda c: mod.Droplet(c[1] - R, c[1] + R, c[0] - R, c[0] + R)
    rm.starts = [mk(c) for c in starts]
    rm.droplets = [mk(c) for c in starts]
    rm.destinations = [mk(c) for c in goals]
    rm.distances = [a.getDistance(b) for a, b in zip(rm.droplets, rm.destinations)]
    env.rewards = {i: 0. for i in env.agents}
    env.dones = {i: False for i in env.agents}
    env.step_count = 0
    env.updateHealth()                         # as in their reset()
    return env.getObs()


# ------------------------------------------------------------------ planners
def _next(y, x, a, w, l):
    dy, dx = MOVES[a]
    return min(max(y + dy, R), w - 1 - R), min(max(x + dx, R), l - 1 - R)


def move_prob_map(health):
    """Their move success probability for every droplet centre: mean health of 7 x 7."""
    w, l = health.shape
    c = np.cumsum(np.cumsum(np.pad(health, ((1, 0), (1, 0))), 0), 1)
    k = 2 * R + 1
    s = c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]
    p = np.zeros((w, l))
    p[R:w - R, R:l - R] = s / (k * k)
    return p


class CostToGo:
    """Expected number of steps to the goal from every droplet centre.

    A move from centre s succeeds with probability p(s) (their model), so each attempt
    costs 1/p(s) expected steps; V(s) = 1/p(s) + min_a V(next(s, a)), V = 0 at the goal.
    health_aware=False uses p = 1 everywhere (shortest path in steps).
    """

    def __init__(self, health, goal, health_aware=True):
        w, l = health.shape
        self.w, self.l = w, l
        p = move_prob_map(health) if health_aware else np.ones((w, l))
        cost = 1.0 / np.maximum(p, 1e-3)
        ys, xs = np.mgrid[0:w, 0:l]
        valid = (ys >= R) & (ys <= w - 1 - R) & (xs >= R) & (xs <= l - 1 - R)
        goal_mask = np.hypot(ys - goal[0], xs - goal[1]) < GOAL_DIST
        V = np.full((w, l), np.inf)
        V[goal_mask & valid] = 0.0
        nxt = []
        for a in range(8):
            dy, dx = MOVES[a]
            ny = np.clip(ys + dy, R, w - 1 - R)
            nx = np.clip(xs + dx, R, l - 1 - R)
            nxt.append((ny, nx))
        self.nxt = nxt
        for _ in range(4 * (w + l)):
            best = np.min([V[ny, nx] for ny, nx in nxt], axis=0)
            newV = np.where(goal_mask, 0.0, cost + best)
            newV[~valid] = np.inf
            if np.allclose(np.nan_to_num(newV, posinf=1e9), np.nan_to_num(V, posinf=1e9)):
                V = newV
                break
            V = newV
        self.V = V

    def q(self, y, x):
        return [self.V[ny[y, x], nx[y, x]] for ny, nx in self.nxt]


def _close(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1]) < SAFE


class PlannerAgent:
    """Online planner for several droplets (no learning).

    Every step: each unfinished droplet's cost-to-go map (health-aware or not) gives the
    value of its 8 moves; droplets choose in order of urgency (largest remaining cost
    first) the best move whose target keeps a safe distance from every other droplet's
    current and already-chosen next position. If no move is safe, the droplet takes the
    move that keeps it farthest from the others. The cost-to-go maps are recomputed when
    the sensed health changes (once per episode in their simulator, since health only
    changes at reset) - planning time is a few ms per episode.
    """

    def __init__(self, health_aware=True, avoid=True):
        self.health_aware = health_aware
        self.avoid = avoid
        self.maps = None

    def reset(self, env):
        rm = env.routing_manager
        h = env.m_health
        self.maps = [CostToGo(h, (d.y_center, d.x_center), self.health_aware)
                     for d in rm.destinations]

    def act(self, env):
        rm = env.routing_manager
        w, l = env.width, env.length
        pos = [(d.y_center, d.x_center) for d in rm.droplets]
        status = rm.getTaskStatus()
        n = len(pos)
        order = sorted(range(n), key=lambda i: -self.maps[i].V[pos[i]] if np.isfinite(self.maps[i].V[pos[i]]) else 0)
        chosen = {}
        actions = [0] * n
        for i in order:
            if status[i]:
                continue
            y, x = pos[i]
            q = self.maps[i].q(y, x)
            cand = sorted(range(8), key=lambda a: q[a])
            if not self.avoid:
                actions[i] = cand[0]
                chosen[i] = _next(y, x, cand[0], w, l)
                continue
            others = [pos[j] for j in range(n) if j != i] + [chosen[j] for j in chosen]
            pick = None
            for a in cand:
                t = _next(y, x, a, w, l)
                if np.isfinite(q[a]) and not any(_close(t, o) for o in others):
                    pick = a
                    break
            if pick is None:
                pick = max(range(8), key=lambda a: min(
                    [math.hypot(_next(y, x, a, w, l)[0] - o[0], _next(y, x, a, w, l)[1] - o[1])
                     for o in others] or [0]))
            actions[i] = pick
            chosen[i] = _next(y, x, pick, w, l)
        return actions


def run_episode(env, task, policy, collect=None):
    """One episode of their step() with a stored task. policy(env, obs) -> list of actions.

    Returns their score (sum over steps of the mean reward of the droplets, as in their
    evaluate.py), whether every droplet arrived, the steps used, and the number of steps
    on which any two droplets were too close (their contamination event).
    """
    obs = set_task(env, task)
    if hasattr(policy, "reset"):
        policy.reset(env)
    score, close_steps, steps = 0.0, 0, 0
    rm = env.routing_manager
    while True:
        acts = policy.act(env) if hasattr(policy, "act") else policy(env, obs)
        obs, rew, dones, _ = env.step({a: int(x) for a, x in zip(env.agents, acts)})
        steps += 1
        score += float(np.mean(list(rew.values())))
        pos = [(d.y_center, d.x_center) for d in rm.droplets]
        if any(_close(pos[i], pos[j]) for i in range(len(pos)) for j in range(i + 1, len(pos))):
            close_steps += 1
        if all(dones.values()):
            break
    success = all(rm.getTaskStatus())
    return dict(score=score, success=int(success), steps=steps, close_steps=close_steps,
                arrived=int(sum(rm.getTaskStatus())))


class StaticRouter:
    """Their baseline (BaseLineRouter in meda.py): an offline route per droplet, planned
    once with their collision-free x/y-path search and executed as it is; a failed move
    is simply tried again (it cannot reroute around degraded electrodes)."""

    def reset(self, env):
        mod = load()
        rm = env.routing_manager
        br = mod.BaseLineRouter(env.width, env.length)
        road = []
        self.paths = [br.addPath(road, d, g) for d, g in zip(rm.droplets, rm.destinations)]
        self.k = [0] * len(self.paths)
        self.last = [(d.y_center, d.x_center) for d in rm.droplets]

    def act(self, env):
        rm = env.routing_manager
        pos = [(d.y_center, d.x_center) for d in rm.droplets]
        acts = []
        for i, p in enumerate(pos):
            if p != self.last[i]:
                self.k[i] += 1
            self.last[i] = p
            path = self.paths[i]
            if self.k[i] < len(path):
                acts.append(int(path[self.k[i]]))
            else:   # their path ends within reach of the goal; keep heading there
                g = rm.destinations[i]
                dy, dx = g.y_center - p[0], g.x_center - p[1]
                acts.append(min(range(8), key=lambda a: math.hypot(dy - MOVES[a][0], dx - MOVES[a][1])))
        return acts
