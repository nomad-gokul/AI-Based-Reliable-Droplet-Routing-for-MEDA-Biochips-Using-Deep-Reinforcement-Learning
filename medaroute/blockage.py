"""
Blocked-electrode chips (the supervisor's health definition) and the
observation / reward options used to train health-aware PPO agents.

BlockageEnv is the same chip model as experiments/exp6_blockage_sweep.py
("soft" mode): every electrode is good (health 1) or blocked (health 0), and a
move succeeds with probability = share of good electrodes under the droplet.

HealthPPOEnv adds, for the learned routers:
  obs="none"  droplet, goal                       (PPO without health)
  obs="map"   droplet, goal, blockage/health map  (PPO with health, as in exp6)
  obs="rich"  ... plus the move-success map and the health-aware cost-to-go map
  obs="rich_time"  ... plus a plane with the steps left before the deadline
  obs="ego"   the same information in an 11x11 window centred on the droplet,
              with the cost-to-go relative to the droplet's own
  shaping=k   potential-based reward shaping with the health-aware cost-to-go,
              so every move is rewarded by how much expected routing time it saves
"""
from __future__ import annotations

import heapq
import numpy as np
from gymnasium import spaces

from .env import ACTIONS, MEDARoutingEnv

P_FLOOR = 1e-3        # same floor as health-aware A*
COST_CAP = 1000.0     # 1 / P_FLOOR
EGO_R = 5             # droplet-centred window is (2 * EGO_R + 1) wide
TIME_NORM = 40.0      # time-left channel saturates at 40 steps
SHAPE_CAP = 50.0      # potential is clipped so one hopeless cell cannot dominate the reward


class BlockageEnv(MEDARoutingEnv):
    """Binary chip: each electrode is blocked with probability `blockage`
    (a float, or a (lo, hi) range sampled per chip for training)."""

    def __init__(self, blockage, **kw):
        kw.update(frac_degradable=0.0, pre_age_max=0)
        super().__init__(**kw)
        self.blockage = blockage

    def new_chip(self):
        rng = self.np_random
        b = self.blockage if np.isscalar(self.blockage) else rng.uniform(*self.blockage)
        super().new_chip()
        self.blocked = rng.random((self.H, self.W)) < b
        self.health = np.where(self.blocked, 0.0, self.health)
        self._chip_id = getattr(self, "_chip_id", 0) + 1

    def _obs(self):
        obs = super()._obs()
        obs[2] = self.blocked
        return obs


def cost_to_go(env: MEDARoutingEnv):
    """Expected actuation cycles from every droplet centre to env.goal when
    leaving centre u costs 1 / p(u) (exactly health-aware A*'s cost).
    Backward Dijkstra from the goal. Invalid centres are inf."""
    pmap = env.move_prob_map()
    leave = 1.0 / np.maximum(np.nan_to_num(pmap, nan=0.0), P_FLOOR)
    C = np.full((env.H, env.W), np.inf)
    C[env.goal] = 0.0
    heap = [(0.0, env.goal)]
    while heap:
        c, v = heapq.heappop(heap)
        if c > C[v]:
            continue
        for dy, dx in ACTIONS:
            u = (v[0] - dy, v[1] - dx)          # u --(dy,dx)--> v
            if not env.valid(u):
                continue
            nc = c + leave[u]
            if nc < C[u]:
                C[u] = nc
                heapq.heappush(heap, (nc, u))
    return C, pmap


class HealthPPOEnv(BlockageEnv):
    def __init__(self, blockage, obs="map", shaping=0.0, **kw):
        kw["observe_health"] = False
        super().__init__(blockage, **kw)
        self.obs_mode, self.shaping = obs, shaping
        if obs == "ego":
            k = 2 * EGO_R + 1
            self.observation_space = spaces.Box(-1.0, 1.0, (7, k, k), np.float32)
        else:
            n_ch = {"none": 2, "map": 3, "rich": 5, "rich_time": 6}[obs]
            self.observation_space = spaces.Box(0.0, 1.0, (n_ch, self.H, self.W), np.float32)
        self._key = None

    # cached per (chip, goal); the chip does not wear (frac_degradable = 0)
    def _features(self):
        key = (self._chip_id, self.goal)
        if self._key != key:
            C, pmap = cost_to_go(self)
            self._C = np.minimum(C, COST_CAP)
            self._pmap = np.nan_to_num(pmap, nan=0.0).astype(np.float32)
            ok = np.isfinite(C)
            ctg = np.zeros((self.H, self.W), np.float32)
            ctg[ok] = 1.0 - np.log1p(self._C[ok]) / np.log1p(COST_CAP)
            self._ctg = ctg
            self._key = key
        return self._C, self._pmap, self._ctg

    def _ego_obs(self):
        """Droplet-centred view: an 11x11 window around the droplet centre, so the
        same move looks the same anywhere on the chip, with the cost-to-go given
        relative to the droplet's own (positive = that centre is closer in time)."""
        C, pmap, _ = self._features()
        R, (y, x) = EGO_R, self.pos
        valid = np.zeros((self.H, self.W), np.float32)
        valid[self.r:self.H - self.r, self.r:self.W - self.r] = 1.0
        goal = np.zeros((self.H, self.W), np.float32)
        ys, xs = self._fp(self.goal); goal[ys, xs] = 1.0
        rel = np.clip((min(C[self.pos], SHAPE_CAP) - np.minimum(C, SHAPE_CAP)) / 10.0, -1, 1)
        rel = np.where(np.isfinite(C) & (valid > 0), rel, -1.0)
        maps = [(valid, 0.0), (goal, 0.0), (self.blocked.astype(np.float32), 1.0),
                (pmap, 0.0), (rel.astype(np.float32), -1.0)]
        out = np.empty((7, 2 * R + 1, 2 * R + 1), np.float32)
        for i, (m, pad) in enumerate(maps):
            out[i] = np.pad(m, R, constant_values=pad)[y:y + 2 * R + 1, x:x + 2 * R + 1]
        left = max(0, self.max_steps - self.steps)
        out[5] = min(1.0, left / TIME_NORM)                                    # time left
        out[6] = np.clip((left - min(C[self.pos], SHAPE_CAP)) / 20.0, -1, 1)   # spare time
        return out

    def _obs(self):
        if self.obs_mode == "ego":
            return self._ego_obs()
        full = np.zeros((3, self.H, self.W), np.float32)
        ys, xs = self._fp(self.pos); full[0, ys, xs] = 1.0      # droplet
        ys, xs = self._fp(self.goal); full[1, ys, xs] = 1.0     # goal
        full[2] = self.blocked                                   # blockage map (1 = blocked)
        if self.obs_mode == "none":
            return full[:2]
        if self.obs_mode == "map":
            return full[:3]
        _, pmap, ctg = self._features()
        planes = [full[:3], pmap[None], ctg[None]]
        if self.obs_mode == "rich_time":       # steps left before the deadline (40+ = plenty)
            left = min(1.0, max(0, self.max_steps - self.steps) / TIME_NORM)
            planes.append(np.full((1, self.H, self.W), left, np.float32))
        return np.concatenate(planes).astype(np.float32)

    def step(self, action):
        if not self.shaping:
            return super().step(action)
        C, _, _ = self._features()
        before = min(C[self.pos], SHAPE_CAP)
        obs, r, term, trunc, info = super().step(action)
        after = 0.0 if term else min(C[self.pos], SHAPE_CAP)
        # potential-based shaping, phi = -C / 10 (gamma = 0.99, as in PPO)
        r += self.shaping * (before - 0.99 * after) / 10.0
        return obs, r, term, trunc, info
"""
Binary-blockage chip (the supervisor's definition of chip health), used by Experiments 6 and 7.

  * every microelectrode is either GOOD (health 1) or BLOCKED (health 0)
  * blockage b = (# blocked electrodes) / (# all electrodes)
  * chip health = (# good electrodes) / (# all electrodes) = 1 - b

mode="soft": the droplet may sit on blocked electrodes; a move succeeds with probability =
fraction of good electrodes under it. mode="hard": a blocked electrode is a wall the droplet
may never cover. worn=True: the good electrodes are also partly worn (50 % degradable,
pre-aged 15), so their health is between 0 and 1.
"""
from __future__ import annotations

import numpy as np

from .env import MEDARoutingEnv


class BlockageEnv(MEDARoutingEnv):
    """Binary chip: each electrode is blocked with probability `blockage`
    (a float, or a (lo, hi) range sampled per chip for training)."""
    def __init__(self, blockage, mode="soft", worn=False, **kw):
        if worn:
            kw.update(frac_degradable=0.5, pre_age_max=15)
        else:
            kw.update(frac_degradable=0.0, pre_age_max=0)
        super().__init__(**kw)
        self.blockage, self.mode, self.worn = blockage, mode, worn

    def new_chip(self):
        rng = self.np_random
        b = self.blockage if np.isscalar(self.blockage) else rng.uniform(*self.blockage)
        self.blocked = np.zeros((self.H, self.W), bool)   # so valid() works inside new_chip
        super().new_chip()
        self.blocked = rng.random((self.H, self.W)) < b
        self.health = np.where(self.blocked, 0.0, self.health)
        if self.mode == "hard":
            self._free = [(y, x) for y in range(self.H) for x in range(self.W) if self.valid((y, x))]

    # hard mode: a centre is usable only if its footprint has no blocked cell
    def valid(self, pos):
        if not super().valid(pos):
            return False
        if self.mode == "hard":
            ys, xs = self._fp(pos)
            return not self.blocked[ys, xs].any()
        return True

    def sample_task(self):
        if self.mode == "soft":
            return super().sample_task()
        rng, free = self.np_random, self._free
        if len(free) < 2:
            return None, None
        for _ in range(200):
            s, g = (free[i] for i in rng.choice(len(free), 2, replace=False))
            if self._cheb(s, g) >= self.min_task_distance:
                return s, g
        s, g = (free[i] for i in rng.choice(len(free), 2, replace=False))
        return s, g

    def _obs(self):
        obs = super()._obs()
        obs[2] = self.blocked            # channel 2: blocked electrodes
        return obs
