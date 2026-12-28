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

    Every step each unfinished droplet scores its 8 moves by its cost-to-go map
    (expected steps to the goal; health-aware or not) plus a large penalty for every
    other droplet whose current or already-chosen next position the target would be
    too close to (their contamination distance). Droplets choose in order of urgency
    (largest remaining cost first). The penalty (`spacing`, in expected steps) makes the
    droplets keep apart whenever a detour exists, without ever deadlocking. Cost-to-go
    maps are recomputed when the sensed health changes (at each game in their
    simulator, which updates health between games): a few ms per game.
    """

    def __init__(self, health_aware=True, spacing=20.0):
        self.health_aware = health_aware
        self.spacing = spacing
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
        urg = [self.maps[i].V[pos[i]] if np.isfinite(self.maps[i].V[pos[i]]) else 1e9 for i in range(n)]
        order = sorted(range(n), key=lambda i: -urg[i])
        chosen = {}
        actions = [0] * n
        for i in order:
            if status[i]:
                continue
            y, x = pos[i]
            q = self.maps[i].q(y, x)
            others = [pos[j] for j in range(n) if j != i] + [chosen[j] for j in chosen]
            best, pick = np.inf, 0
            for a in range(8):
                t = _next(y, x, a, w, l)
                c = (q[a] if np.isfinite(q[a]) else 1e6) + self.spacing * sum(_close(t, o) for o in others)
                if c < best:
                    best, pick = c, a
            actions[i] = pick
            chosen[i] = _next(y, x, pick, w, l)
        return actions


def run_episode(env, task, policy, collect=None, reshape=False):
    """One episode of their step() with a stored task. policy(env, obs) -> list of actions.
    reshape=True lets the droplets change shape (enable_reshaping, actions 8 + k).

    Returns their score (sum over steps of the mean reward of the droplets, as in their
    evaluate.py), whether every droplet arrived, the steps used, and the number of steps
    on which any two droplets were too close (their contamination event).
    """
    obs = set_task(env, task)
    if reshape:
        enable_reshaping(env)
    if hasattr(policy, "reset"):
        policy.reset(env)
    score, close_steps, steps = 0.0, 0, 0
    rm = env.routing_manager
    while True:
        acts = policy.act(env) if hasattr(policy, "act") else policy(env, obs)
        if reshape:
            obs, rew, dones, _ = step_shaped(env, acts)
        else:
            obs, rew, dones, _ = env.step({a: int(x) for a, x in zip(env.agents, acts)})
        steps += 1
        score += float(np.mean(list(rew.values())))
        pos = [(d.y_center, d.x_center) for d in rm.droplets]
        if any(_close(pos[i], pos[j]) for i in range(len(pos)) for j in range(i + 1, len(pos))):
            close_steps += 1
        if all(dones.values()):
            break
    success = all(rm.getTaskStatus())
    return dict(score=score, success=int(success), clean=int(success and close_steps == 0), steps=steps,
                close_steps=close_steps, arrived=int(sum(rm.getTaskStatus())))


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


# ------------------------------------------------------------------ reshaping (Experiment 22)
# Shapes a 7 x 7 droplet (49 electrodes) may take: rectangles (height, width) whose area is
# within one electrode of 49 (an exact 49 needs 1 x 49) and aspect ratio at most 2.
SHAPES = [(7, 7), (6, 8), (8, 6), (5, 10), (10, 5)]
N_MOVES = len(MOVES)


def footprint(yc, xc, h, w, width, length):
    """(y_min, y_max, x_min, x_max) of an h x w rectangle around centre (yc, xc), shifted
    onto the chip. Their centre rule int((min + max) / 2) gives back (yc, xc) off the edges."""
    y0, x0 = yc - (h - 1) // 2, xc - (w - 1) // 2
    y0 = min(max(y0, 0), width - h)
    x0 = min(max(x0, 0), length - w)
    return y0, y0 + h - 1, x0, x0 + w - 1


def shaped_droplet_class():
    """A subclass of their Droplet that may be a rectangle. Their class only allows squares;
    everything else in their simulator (move, clamping, mean-health move probability, usage,
    distances) already works on (x_min, x_max, y_min, y_max). The radius stays 3 for every
    shape, so their arrival (centre distance < r_i + r_j) and too-close (< 1.5 (r_i + r_j))
    rules are exactly the same as for the 7 x 7 droplet."""
    mod = load()
    if hasattr(mod, "_ShapedDroplet"):
        return mod._ShapedDroplet

    class ShapedDroplet(mod.Droplet):
        def __init__(self, y_min, y_max, x_min, x_max, shape=0):
            self.y_min, self.y_max, self.x_min, self.x_max = int(y_min), int(y_max), int(x_min), int(x_max)
            self.x_center = int((self.x_min + self.x_max) / 2)
            self.y_center = int((self.y_min + self.y_max) / 2)
            self.radius = R
            self.shape = shape
            self.pending = None          # shape index of a reshape being attempted this step

        @property
        def size(self):
            return self.y_max - self.y_min + 1, self.x_max - self.x_min + 1

        def move(self, action, width, length):
            if action < N_MOVES:
                return super().move(action, width, length)
            k = action - N_MOVES          # reshape to SHAPES[k] around the same centre
            h, w = SHAPES[k]
            self.y_min, self.y_max, self.x_min, self.x_max = footprint(
                self.y_center, self.x_center, h, w, width, length)
            self.x_center = int((self.x_min + self.x_max) / 2)
            self.y_center = int((self.y_min + self.y_max) / 2)
            self.shape = k

    mod._ShapedDroplet = ShapedDroplet
    return ShapedDroplet


def enable_reshaping(env):
    """Let the droplets of their env change shape. Actions 0-7 are their moves; action 8 + k
    reshapes to SHAPES[k] keeping the centre. Their step() is used unchanged; only the
    move-success probability of a reshape is taken under the NEW footprint (mean health of
    the electrodes the droplet is moving onto), and the shape a droplet starts with is 7 x 7.
    Call after set_task(); step with step_shaped(). A droplet that arrives becomes their
    7 x 7 goal droplet (their own rule)."""
    Shaped = shaped_droplet_class()
    rm = env.routing_manager
    rm.droplets = [Shaped(d.y_min, d.y_max, d.x_min, d.x_max) for d in rm.droplets]
    if not getattr(rm, "_reshape_patched", False):
        base = rm.getMoveProb

        def get_move_prob(droplet, m_health):
            k = getattr(droplet, "pending", None)
            if k is None:
                return base(droplet, m_health)
            h, w = SHAPES[k]
            y0, y1, x0, x1 = footprint(droplet.y_center, droplet.x_center, h, w, env.width, env.length)
            return float(np.mean(m_health[y0:y1 + 1, x0:x1 + 1]))
        rm.getMoveProb = get_move_prob
        rm._reshape_patched = True
    return env


def step_shaped(env, actions):
    """Their env.step() with actions in 0 .. 8 + len(SHAPES) - 1 (one per droplet)."""
    rm = env.routing_manager
    for d, a in zip(rm.droplets, actions):
        if hasattr(d, "pending"):
            d.pending = int(a) - N_MOVES if a >= N_MOVES else None
    out = env.step({ag: int(a) for ag, a in zip(env.agents, actions)})
    for d in rm.droplets:
        if hasattr(d, "pending"):
            d.pending = None
    return out


def shape_prob_maps(health):
    """Move-success probability of every shape at every centre (y, x): mean health of the
    footprint() rectangle. Array (len(SHAPES), w, l)."""
    w, l = health.shape
    c = np.pad(health, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    out = np.zeros((len(SHAPES), w, l))
    ys, xs = np.mgrid[0:w, 0:l]
    for k, (h, ww) in enumerate(SHAPES):
        y0 = np.clip(ys - (h - 1) // 2, 0, w - h)
        x0 = np.clip(xs - (ww - 1) // 2, 0, l - ww)
        s = c[y0 + h, x0 + ww] - c[y0, x0 + ww] - c[y0 + h, x0] + c[y0, x0]
        out[k] = s / (h * ww)
    return out


# ------------------------------------------------------------------ reshaping planner (Experiment 52)
def _centre_range(n, size):
    """Centres an extent of `size` electrodes can have on a chip `n` electrodes long (their clamping)."""
    return (size - 1) // 2, n - size + (size - 1) // 2


class ShapedCostToGo:
    """Expected steps to the goal over (shape, centre) in their simulator with reshaping.

    A move keeps the shape and succeeds with the mean health of the current footprint (their
    getMoveProb); a reshape to shape j at the same centre succeeds with the mean health of the
    new footprint (enable_reshaping). Every attempt costs one step, so an action costs 1/p
    expected steps. V[k, y, x] = min over the 8 moves and the reshapes; V = 0 at the goal.
    With shapes=[0] this equals CostToGo (tests/test_liang_reshape.py)."""

    def __init__(self, health, goal, shapes=None):
        w, l = health.shape
        self.w, self.l = w, l
        ks = list(range(len(SHAPES))) if shapes is None else list(shapes)
        self.ks = ks
        P = shape_prob_maps(health)
        cost = 1.0 / np.maximum(P, 1e-3)
        ys, xs = np.mgrid[0:w, 0:l]
        K = len(SHAPES)
        valid = np.zeros((K, w, l), bool)
        self.clampc = {}
        for k in ks:
            h, ww = SHAPES[k]
            ylo, yhi = _centre_range(w, h)
            xlo, xhi = _centre_range(l, ww)
            valid[k] = (ys >= ylo) & (ys <= yhi) & (xs >= xlo) & (xs <= xhi)
            self.clampc[k] = (np.clip(ys, ylo, yhi), np.clip(xs, xlo, xhi))
        goal_mask = np.hypot(ys - goal[0], xs - goal[1]) < GOAL_DIST
        self.nxt = {}
        for k in ks:
            h, ww = SHAPES[k]
            ylo, yhi = _centre_range(w, h)
            xlo, xhi = _centre_range(l, ww)
            self.nxt[k] = [(np.clip(ys + dy, ylo, yhi), np.clip(xs + dx, xlo, xhi)) for dy, dx in MOVES]
        V = np.full((K, w, l), np.inf)
        for k in ks:
            V[k][goal_mask & valid[k]] = 0.0
        for _ in range(6 * (w + l)):
            newV = np.full_like(V, np.inf)
            for k in ks:
                mv = np.min([V[k][ny, nx] for ny, nx in self.nxt[k]], axis=0) + cost[k]
                rs = [cost[j] + V[j][self.clampc[j]] for j in ks if j != k]
                best = np.minimum(mv, np.min(rs, axis=0)) if rs else mv
                best = np.where(goal_mask, 0.0, best)
                best[~valid[k]] = np.inf
                newV[k] = best
            if np.allclose(np.nan_to_num(newV, posinf=1e9), np.nan_to_num(V, posinf=1e9)):
                V = newV
                break
            V = newV
        self.V = V
        self.cost = cost

    def options(self, k, y, x):
        """(action, next centre, expected steps from here) for every move and reshape of shape k at (y, x)."""
        out = []
        for a, (ny, nx) in enumerate(self.nxt[k]):
            t = (int(ny[y, x]), int(nx[y, x]))
            out.append((a, t, self.cost[k][y, x] + self.V[k][t]))
        for j in self.ks:
            if j != k:
                cy, cx = self.clampc[j]
                t = (int(cy[y, x]), int(cx[y, x]))
                out.append((N_MOVES + j, t, self.cost[j][y, x] + self.V[j][t]))
        return out


class ShapedPlannerAgent(PlannerAgent):
    """PlannerAgent over (shape, centre): the same urgency order and spacing penalty, with
    the four reshapes as extra actions. Use with run_episode(..., reshape=True)."""

    def __init__(self, spacing=20.0, shapes=None):
        super().__init__(health_aware=True, spacing=spacing)
        self.shapes = shapes

    def reset(self, env):
        rm = env.routing_manager
        self.maps = [ShapedCostToGo(env.m_health, (d.y_center, d.x_center), self.shapes)
                     for d in rm.destinations]

    def act(self, env):
        rm = env.routing_manager
        pos = [(d.y_center, d.x_center) for d in rm.droplets]
        shp = [getattr(d, "shape", 0) for d in rm.droplets]
        status = rm.getTaskStatus()
        n = len(pos)
        urg = []
        for i in range(n):
            v = self.maps[i].V[shp[i]][pos[i]]
            urg.append(v if np.isfinite(v) else 1e9)
        order = sorted(range(n), key=lambda i: -urg[i])
        chosen, actions = {}, [0] * n
        for i in order:
            if status[i]:
                continue
            others = [pos[j] for j in range(n) if j != i] + [chosen[j] for j in chosen]
            best, pick, tgt = np.inf, 0, pos[i]
            here = self.maps[i].V[shp[i]][pos[i]]
            for a, t, c in self.maps[i].options(shp[i], *pos[i]):
                # A reshape keeps the centre, so near another droplet it would look like a cheap way
                # to wait and two droplets would swap shapes forever (Experiment 52 pilot). Take a
                # reshape only when it lies on a best path from here.
                if a >= N_MOVES and not (np.isfinite(c) and c <= here + 1e-9):
                    continue
                c = (c if np.isfinite(c) else 1e6) + self.spacing * sum(_close(t, o) for o in others)
                if c < best:
                    best, pick, tgt = c, a, t
            actions[i] = pick
            chosen[i] = tgt
        return actions


# ------------------------------------------------------------------ windowed space-time planner (Experiment 74)
def _cost_to_go_masked(health, goal, blocked):
    """CostToGo with centres too close to resting droplets removed (blocked: bool map of centres)."""
    c = CostToGo.__new__(CostToGo)
    w, l = health.shape
    c.w, c.l = w, l
    p = move_prob_map(health)
    cost = 1.0 / np.maximum(p, 1e-3)
    ys, xs = np.mgrid[0:w, 0:l]
    valid = (ys >= R) & (ys <= w - 1 - R) & (xs >= R) & (xs <= l - 1 - R) & ~blocked
    goal_mask = np.hypot(ys - goal[0], xs - goal[1]) < GOAL_DIST
    V = np.full((w, l), np.inf)
    V[goal_mask & valid] = 0.0
    nxt = []
    for a in range(8):
        dy, dx = MOVES[a]
        nxt.append((np.clip(ys + dy, R, w - 1 - R), np.clip(xs + dx, R, l - 1 - R)))
    c.nxt = nxt
    for _ in range(4 * (w + l)):
        best = np.min([V[ny, nx] for ny, nx in nxt], axis=0)
        newV = np.where(goal_mask & valid, 0.0, cost + best)
        newV[~valid] = np.inf
        if np.allclose(np.nan_to_num(newV, posinf=1e9), np.nan_to_num(V, posinf=1e9)):
            V = newV
            break
        V = newV
    c.V = V
    return c


class WindowedPlanner:
    """Windowed prioritised planning in space and time for Liang et al.'s simulator.

    Every step, the unfinished droplets plan in a fixed priority order (longest expected route first, set at the
    start of the game) with a space-time A* over the next `window` steps: actions are their 8 moves or waiting,
    a move costs 1 / p (their success probability), and a state may not be within their contamination distance of a
    higher-priority droplet's planned position at that step, nor of a droplet resting at its goal; beyond the window
    the cost-to-go (recomputed with resting droplets as obstacles whenever one arrives) estimates the rest. Their game
    has no wait action, so a droplet that must give way steps aside and back, which the space-time search plans.
    Each droplet then takes the first action of its plan. Re-planning every step absorbs failed moves."""

    def __init__(self, window=8, wait_cost=1.0, health_aware=True):
        self.window, self.wait_cost, self.health_aware = window, wait_cost, health_aware

    def reset(self, env):
        rm = env.routing_manager
        self.goals = [(d.y_center, d.x_center) for d in rm.destinations]
        h = env.m_health if self.health_aware else np.ones_like(env.m_health)   # health-blind: Exp 77
        self.maps = [CostToGo(h, g, True) for g in self.goals]
        self.p = move_prob_map(h)
        pos = [(d.y_center, d.x_center) for d in rm.droplets]
        self.order = sorted(range(len(pos)), key=lambda i: -(self.maps[i].V[pos[i]] if np.isfinite(self.maps[i].V[pos[i]]) else 1e9))
        self.done_seen = set()
        self.health = h

    def _refresh(self, status, pos):
        done = {i for i, s in enumerate(status) if s}
        if done == self.done_seen:
            return
        self.done_seen = done
        w, l = self.health.shape
        ys, xs = np.mgrid[0:w, 0:l]
        for i in range(len(self.goals)):
            if i in done:
                continue
            blocked = np.zeros((w, l), bool)
            for j in done:
                blocked |= np.hypot(ys - pos[j][0], xs - pos[j][1]) < SAFE
            blocked &= ~(np.hypot(ys - self.goals[i][0], xs - self.goals[i][1]) < GOAL_DIST)
            self.maps[i] = _cost_to_go_masked(self.health, self.goals[i], blocked)

    def act(self, env):
        import heapq
        rm = env.routing_manager
        w, l = env.width, env.length
        pos = [(d.y_center, d.x_center) for d in rm.droplets]
        status = rm.getTaskStatus()
        self._refresh(status, pos)
        n = len(pos)
        resting = [pos[j] for j in range(n) if status[j]]
        reserved = {}                              # t -> list of centres planned by higher-priority droplets
        actions = [0] * n
        for i in self.order:
            if status[i]:
                continue
            V = self.maps[i].V
            start = pos[i]
            others_now = [pos[j] for j in range(n) if j != i and not status[j]]
            def free(c, t):
                # a failed move leaves a droplet where it is, so at the next step keep clear of where the others are now
                if t == 1 and any(_close(c, o) for o in others_now):
                    return False
                return not any(_close(c, o) for o in resting) and not any(_close(c, o) for o in reserved.get(t, []))
            def h(c):
                v = V[c]
                return v if np.isfinite(v) else 1e4
            open_ = [(h(start), 0.0, 0, start, None)]
            best_g, parent, goal_node = {(start, 0): 0.0}, {}, None
            tie = 0
            while open_:
                f, g, t, c, _ = heapq.heappop(open_)
                if t == self.window or V[c] == 0.0:
                    goal_node = (c, t)
                    break
                options = [(a, _next(c[0], c[1], a, w, l)) for a in range(8)]   # their game has no wait action
                for a, c2 in options:
                    if not free(c2, t + 1) and c2 != start:
                        continue
                    step = self.wait_cost if a < 0 else 1.0 / max(self.p[c], 1e-3)
                    g2 = g + step
                    key = (c2, t + 1)
                    if g2 < best_g.get(key, np.inf):
                        best_g[key] = g2
                        parent[key] = ((c, t), a)
                        tie += 1
                        heapq.heappush(open_, (g2 + h(c2), g2, t + 1, c2, tie))
            # follow the plan back to its first action and record the planned positions
            path, node = [], goal_node
            while node is not None and node in parent:
                prev, a = parent[node]
                path.append((node, a))
                node = prev
            path.reverse()
            if path:
                a0 = path[0][1]
                actions[i] = a0 if a0 >= 0 else 0
                if a0 < 0:                        # waiting: their step has no wait; move into the current wall-clamped
                    actions[i] = _wait_action(pos[i], w, l)
                for (c2, t2), _ in path:
                    reserved.setdefault(t2, []).append(c2)
            else:
                actions[i] = _wait_action(pos[i], w, l)
                for t2 in range(1, self.window + 1):
                    reserved.setdefault(t2, []).append(pos[i])
        return actions


def _wait_action(c, w, l):
    """Their simulator has no 'stay' action; a move into the chip edge leaves the droplet in place where one
    exists. Otherwise the least harmful move is returned (the caller's plan accepted that position)."""
    for a in range(8):
        if _next(c[0], c[1], a, w, l) == c:
            return a
    return 0
