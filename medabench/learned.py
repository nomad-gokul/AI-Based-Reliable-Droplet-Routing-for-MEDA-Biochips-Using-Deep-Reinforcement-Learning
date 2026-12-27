"""Learned routers from the literature, rebuilt from their papers and retrained here.

Neither paper released code or trained models, so both are reimplemented from the
text. Every detail a paper leaves out is filled with a stated default (docs/benchmark.md,
"Learned routers"). Both are trained on their *own* paper's chip distribution, never
on the benchmark tracks, and only at the benchmark's 30 x 30 scale on CPU.

  elfar2023  Elfar, Liang, Chakrabarty, Pajic, "Adaptive droplet routing for MEDA
             biochips via deep reinforcement learning", IEEE TCAD 2023.
             Single droplet. Observes the sensed health map (masked to the chip),
             the droplet and the goal; 8 directions, each a multi-step move of up to
             the droplet's reliable distance, capped so it does not pass the goal;
             reward = progress + goal bonus + invalid-action penalty; PPO.
  liang2021  Liang, Elfar, Chakrabarty, Pajic, "Parallel droplet control in MEDA
             biochips using multi-agent reinforcement learning", ICML 2021.
             Several droplets, one shared (parameter-sharing) policy, each droplet
             acting on its own view: itself, its goal, the other droplets (no health
             map); 8 one-electrode moves; reward +1 goal, -0.05 closer, -0.1
             otherwise, -0.8 for coming too close to another droplet; PPO.

Inference never sees the true degradation: only the ChipView, like every router.
The trained weights are in medabench/models/; experiments/train_rl_baselines.py
retrains them.
"""
from __future__ import annotations

import math
import os

import numpy as np

from medaroute.shapes import ShapeChip, FrontierChip, shape_library, elfar_degradation

from .api import Router
from .multi import MultiRouter, _rects_close
from .registry import register

CANVAS = 30                                    # policies see a 30 x 30 chip (smaller chips are padded)
DIRS = [(-1, 0), (0, 1), (1, 0), (0, -1), (-1, 1), (1, 1), (1, -1), (-1, -1)]   # N E S W NE SE SW NW
MODEL_DIR = os.path.join(os.path.dirname(__file__), "models")
SHAPES = shape_library(12)
BASE = SHAPES.index((3, 4))


# ------------------------------------------------------------------ network
def make_cnn():
    """The CNN feature extractor (neither paper's layer table survives in the
    available copies, so this is a standard small stride-2 CNN)."""
    import torch
    import torch.nn as nn
    from stable_baselines3.common.torch_layers import BaseFeaturesExtractor

    class ChipCNN(BaseFeaturesExtractor):
        def __init__(self, observation_space, features_dim=256):
            super().__init__(observation_space, features_dim)
            c, h, w = observation_space.shape
            self.cnn = nn.Sequential(
                nn.Conv2d(c, 16, 3, padding=1), nn.ReLU(),
                nn.Conv2d(16, 32, 3, stride=2, padding=1), nn.ReLU(),
                nn.Conv2d(32, 64, 3, stride=2, padding=1), nn.ReLU(),
                nn.Flatten())
            with torch.no_grad():
                n = self.cnn(torch.zeros(1, c, h, w)).shape[1]
            self.linear = nn.Sequential(nn.Linear(n, features_dim), nn.ReLU())

        def forward(self, x):
            return self.linear(self.cnn(x))

    return ChipCNN


def policy_kwargs():
    return dict(features_extractor_class=make_cnn(), net_arch=dict(pi=[64], vf=[64]))


class Policy:
    """A trained policy loaded for inference (CPU, one thread, deterministic)."""

    def __init__(self, path, n_channels):
        import torch
        import gymnasium as gym
        from stable_baselines3.common.policies import ActorCriticPolicy
        if not os.path.exists(path):
            raise FileNotFoundError(f"{path} is missing; run experiments/train_rl_baselines.py")
        torch.set_num_threads(1)
        obs_space = gym.spaces.Box(0.0, 1.0, (n_channels, CANVAS, CANVAS), np.float32)
        self.net = ActorCriticPolicy(obs_space, gym.spaces.Discrete(8), lambda _: 0.0, **policy_kwargs())
        self.net.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
        self.net.set_training_mode(False)
        self._torch = torch

    def probs(self, obs):
        with self._torch.no_grad():
            x = self._torch.as_tensor(obs[None])
            return self.net.get_distribution(x).distribution.probs[0].numpy()


class _Sampler:
    """Draws moves from the policy (the stochastic policy PPO trains), with a random
    stream seeded by the task and the run, so scores do not depend on run order.
    On held-out chips of each paper's own distribution, sampling beats always taking
    the most likely move (Elfar: 97% vs 85% of episodes reach the goal; Liang: 27%
    vs 4%), because a deterministic policy can loop."""

    def reset(self, track, task_id):
        self._key, self._run = (str(track), int(task_id)), 0

    def _new_run(self):
        key = getattr(self, "_key", ("", 0))
        run = getattr(self, "_run", 0)
        self._run = run + 1
        seed = [sum(map(ord, key[0])), key[1], run]
        self.rng = np.random.default_rng(seed)

    def pick(self, p, ok):
        q = p[ok] / p[ok].sum() if p[ok].sum() > 0 else np.full(len(ok), 1 / len(ok))
        return ok[int(self.rng.choice(len(ok), p=q))]


def _paint(img, st, value=1.0, shapes=SHAPES):
    y, x, s = st
    h, w = shapes[s]
    img[max(y, 0):y + h, max(x, 0):x + w] = value


def _toward(cur, goal, d):
    """Directions ordered by Manhattan progress (used only to break ties)."""
    return abs(goal[0] - cur[0] - d[0]) + abs(goal[1] - cur[1] - d[1])


# ====================================================================== Elfar 2023
def elfar_obs(health, valid_mask, st, goal, shapes=SHAPES):
    """3 x 30 x 30: health masked to the chip's hazard bounds, droplet, goal."""
    H, W = health.shape
    obs = np.zeros((3, CANVAS, CANVAS), np.float32)
    obs[0, :H, :W] = np.where(valid_mask, health, 0.0)
    _paint(obs[1], st, shapes=shapes)
    _paint(obs[2], goal, shapes=shapes)
    return obs


def elfar_reach(st, goal, d, shapes=SHAPES):
    """Electrodes a multi-step action moves: up to the droplet's reliable distance
    (half its extent along the axis, Elfar et al.), never past the goal."""
    h, w = shapes[st[2]]
    n = []
    if d[0]:
        if (goal[0] - st[0]) * d[0] > 0:
            n.append(min(max(1, h // 2), abs(goal[0] - st[0])))
        else:
            n.append(1)
    if d[1]:
        if (goal[1] - st[1]) * d[1] > 0:
            n.append(min(max(1, w // 2), abs(goal[1] - st[1])))
        else:
            n.append(1)
    return min(n)


ELFAR_REWARD = dict(dis=0.1, ter=1.0, act=-0.2)   # alpha_dis, alpha_ter, alpha_act (paper gives no values)


class ElfarEnv:
    """Training environment on Elfar et al.'s chip distribution: Elfar degradation
    D = tau^(n/c) with tau in [0.5, 0.7], c in [500, 800], random prior use, and
    2 x 2 fault clusters on 0, 10 or 20 % of the chip; frontier-set moves on the
    true D, a 3-bit health sensor for the observation. Chips are 24 to 30 wide
    (padded to 30). k_max = 2 (W + H) actions."""

    def __init__(self, seed=0):
        import gymnasium as gym
        self.rng = np.random.default_rng(seed)
        self.observation_space = gym.spaces.Box(0.0, 1.0, (3, CANVAS, CANVAS), np.float32)
        self.action_space = gym.spaces.Discrete(8)

    def _chip(self):
        rng = self.rng
        n = int(rng.integers(24, CANVAS + 1))
        tau, c = elfar_degradation(rng, n, n)
        use = rng.uniform(0, rng.uniform(0, 1500), (n, n))
        D = tau ** (use / c)
        frac = rng.choice([0.0, 0.1, 0.2])
        k = int(round(frac * n * n / 4))
        for _ in range(k):
            y, x = rng.integers(0, n - 1, 2)
            D[y:y + 2, x:x + 2] = 0.0
        return FrontierChip(D, SHAPES, bits=3)

    def reset(self, seed=None, options=None):
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        self.chip = c = self._chip()
        h, w = SHAPES[BASE]
        while True:
            s = (*self.rng.integers(0, c.H - h + 1, 1), *self.rng.integers(0, c.W - w + 1, 1), BASE)
            g = (*self.rng.integers(0, c.H - h + 1, 1), *self.rng.integers(0, c.W - w + 1, 1), BASE)
            s, g = tuple(int(v) for v in s), tuple(int(v) for v in g)
            if max(abs(s[0] - g[0]), abs(s[1] - g[1])) >= 6:
                break
        self.st, self.goal, self.k = s, g, 0
        self.kmax = 2 * (c.H + c.W)
        self.mask = np.ones((c.H, c.W), bool)
        return elfar_obs(c.obs, self.mask, self.st, self.goal), {}

    def step(self, a):
        c, d = self.chip, DIRS[int(a)]
        self.k += 1
        r = 0.0
        nxt = (self.st[0] + d[0], self.st[1] + d[1], self.st[2])
        if not c.valid(nxt):
            r += ELFAR_REWARD["act"]
        else:
            before = abs(self.goal[0] - self.st[0]) + abs(self.goal[1] - self.st[1])
            for _ in range(elfar_reach(self.st, self.goal, d)):
                nxt = (self.st[0] + d[0], self.st[1] + d[1], self.st[2])
                if not c.valid(nxt) or self.rng.random() >= c.step_prob(self.st, nxt):
                    break
                self.st = nxt
            after = abs(self.goal[0] - self.st[0]) + abs(self.goal[1] - self.st[1])
            r += ELFAR_REWARD["dis"] * (before - after)
        done = self.st == self.goal
        if done:
            r += ELFAR_REWARD["ter"]
        trunc = (not done) and self.k >= self.kmax
        return elfar_obs(c.obs, self.mask, self.st, self.goal), r, done, trunc, {"is_success": done}


def _valid_mask(chip):
    """Electrodes a droplet may use: not a wall (hard blockage)."""
    return ~chip.walls if chip.walls is not None else np.ones((chip.H, chip.W), bool)


@register
class Elfar2023(_Sampler, Router):
    name = "elfar2023"
    citation = "Elfar et al., Adaptive droplet routing for MEDA biochips via deep RL, IEEE TCAD 2023 (retrained here)"
    uses_health, reshapes = True, False
    learned = True
    model_file = "elfar2023.pt"
    _policy = None

    @classmethod
    def policy(cls):
        if cls._policy is None:
            cls._policy = Policy(os.path.join(MODEL_DIR, cls.model_file), 3)
        return cls._policy

    def route(self, chip, start, goal, act):
        pol = self.policy()
        self._new_run()
        health, mask = chip.health, _valid_mask(chip)
        shapes = list(chip.shapes)
        if shapes[start[2]] != (3, 4) or goal[2] != start[2] or max(chip.H, chip.W) > CANVAS:
            raise ValueError("elfar2023 routes the 3x4 droplet on chips up to 30 x 30")
        while act.state != goal:
            st = act.state
            p = pol.probs(elfar_obs(health, mask, st, goal, shapes))
            ok = [a for a, d in enumerate(DIRS) if chip.valid((st[0] + d[0], st[1] + d[1], st[2]))]
            if not ok:
                return
            d = DIRS[self.pick(p, ok)]               # a legal direction drawn from the policy
            for _ in range(elfar_reach(st, goal, d, shapes)):
                v = (act.state[0] + d[0], act.state[1] + d[1], st[2])
                if not chip.valid(v):
                    break
                r = act.attempt(v)
                if r is None:
                    return
                if not r:
                    break                            # a failed electrode move ends the action


# ====================================================================== Elfar 2023, time-aware reward (Experiment 38)
TIME_PENALTY = 0.01   # reward per time step of electrode moves, failed attempts included (chosen, not tuned)


class ElfarTimeEnv(ElfarEnv):
    """ElfarEnv with one change to the reward: every electrode move the action attempts costs
    TIME_PENALTY x its duration (shape-dependent speed: a horizontal move of the 3x4 droplet takes
    4 time steps, a vertical one 3, a diagonal one 4; a failed attempt costs its full duration).
    Same chips, observation, action space and episode limit, so only the objective differs."""

    def reset(self, seed=None, options=None):
        self.t = 0
        return super().reset(seed, options)

    def step(self, a):
        c, d = self.chip, DIRS[int(a)]
        self.k += 1
        r = 0.0
        nxt = (self.st[0] + d[0], self.st[1] + d[1], self.st[2])
        if not c.valid(nxt):
            r += ELFAR_REWARD["act"]
        else:
            h, w = SHAPES[self.st[2]]
            dur = w if d[0] == 0 else h if d[1] == 0 else max(h, w)
            before = abs(self.goal[0] - self.st[0]) + abs(self.goal[1] - self.st[1])
            for _ in range(elfar_reach(self.st, self.goal, d)):
                nxt = (self.st[0] + d[0], self.st[1] + d[1], self.st[2])
                if not c.valid(nxt):
                    break
                self.t += dur
                r -= TIME_PENALTY * dur
                if self.rng.random() >= c.step_prob(self.st, nxt):
                    break
                self.st = nxt
            after = abs(self.goal[0] - self.st[0]) + abs(self.goal[1] - self.st[1])
            r += ELFAR_REWARD["dis"] * (before - after)
        done = self.st == self.goal
        if done:
            r += ELFAR_REWARD["ter"]
        trunc = (not done) and self.k >= self.kmax
        return elfar_obs(c.obs, self.mask, self.st, self.goal), r, done, trunc, {"is_success": done, "time": self.t}


@register
class Elfar2023Time(Elfar2023):
    """Not a published router: Elfar 2023's network, observation and actions, trained with a reward
    that counts time steps instead of only distance (Experiment 38)."""
    name = "elfar2023-time"
    citation = "ablation of Elfar et al. (TCAD 2023): time-aware reward, retrained here"
    model_file = "elfar2023-time.pt"
    _policy = None


# ====================================================================== Liang 2021
def liang_obs(H, W, k, pos, goals, i, shapes=SHAPES):
    """3 x 30 x 30: this droplet, its goal, the other droplets (where they are and
    where they are moving into). Outside the chip is marked occupied.
    pos[j] lists droplet j's states: where it is, then where it is moving into."""
    obs = np.zeros((3, CANVAS, CANVAS), np.float32)
    _paint(obs[0], pos[i][0], shapes=shapes)
    _paint(obs[1], goals[i], shapes=shapes)
    obs[2, H:, :] = 1.0
    obs[2, :, W:] = 1.0
    for j in range(k):
        if j != i:
            for st in pos[j]:
                _paint(obs[2], st, shapes=shapes)
    return obs


class LiangEnv:
    """Training environment on Liang et al.'s chip distribution: every electrode has
    a decay factor tau in [0.6, 1) and health tau^floor(n/50) after n actuations
    (random prior use); a move succeeds with the mean health under the droplet.
    2 or 3 droplets on a 30 x 30 chip. The shared policy acts for one droplet at a
    time in turn, with that droplet's own view and reward (parameter sharing).
    A move that would come within one electrode of another droplet is refused and
    costs -0.8. An episode ends when every droplet is home or after 2 (W + H)
    moves per droplet. Prior use is drawn up to `max_use` actuations per electrode:
    Liang et al.'s chips start healthy and wear during training, so the default
    keeps them mostly healthy (at most 6 decay steps)."""

    max_use = 300

    def __init__(self, seed=0):
        import gymnasium as gym
        self.rng = np.random.default_rng(seed)
        self.observation_space = gym.spaces.Box(0.0, 1.0, (3, CANVAS, CANVAS), np.float32)
        self.action_space = gym.spaces.Discrete(8)

    def reset(self, seed=None, options=None):
        from medaroute.multi import sample_task
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        rng, n = self.rng, CANVAS
        tau = rng.uniform(0.6, 1.0, (n, n))
        use = rng.integers(0, int(rng.integers(1, self.max_use + 1)), (n, n))
        self.chip = ShapeChip(tau ** (use // 50), SHAPES)
        self.k = int(rng.integers(2, 4))
        S, G = sample_task(rng, self.k, n, self.chip, BASE)
        self.pos, self.goals = list(S), list(G)
        self.turn, self.moves, self.i = 0, 0, 0
        self.kmax = 2 * (n + n) * self.k
        return self._obs(), {}

    def _obs(self):
        return liang_obs(self.chip.H, self.chip.W, self.k, [[p] for p in self.pos], self.goals, self.i)

    def _next(self):
        for _ in range(self.k):
            self.i = (self.i + 1) % self.k
            if self.pos[self.i] != self.goals[self.i]:
                return

    def step(self, a):
        c, i, d = self.chip, self.i, DIRS[int(a)]
        self.moves += 1
        u, g = self.pos[i], self.goals[i]
        v = (u[0] + d[0], u[1] + d[1], u[2])
        if not c.valid(v):
            r = -0.1
        elif any(_rects_close(SHAPES, v, self.pos[j]) for j in range(self.k) if j != i):
            r = -0.8
        else:
            before = math.hypot(u[0] - g[0], u[1] - g[1])
            if self.rng.random() < c.step_prob(u, v):
                self.pos[i] = v
            r = -0.05 if math.hypot(self.pos[i][0] - g[0], self.pos[i][1] - g[1]) < before else -0.1
        if self.pos[i] == g:
            r = 1.0
        done = self.pos == self.goals
        trunc = (not done) and self.moves >= self.kmax
        if not done:
            self._next()
        return self._obs(), r, done, trunc, {"is_success": done}


@register
class Liang2021(_Sampler, MultiRouter):
    name = "liang2021"
    citation = "Liang et al., Parallel droplet control in MEDA biochips using multi-agent RL, ICML 2021 (retrained here)"
    uses_health, reshapes = False, False
    learned = True
    _policy = None

    model_file, n_channels = "liang2021.pt", 3

    @classmethod
    def policy(cls):
        if cls._policy is None:
            cls._policy = Policy(os.path.join(MODEL_DIR, cls.model_file), cls.n_channels)
        return cls._policy

    def _obs(self, chip, k, others, i):
        return liang_obs(chip.H, chip.W, k, others, self.goals, i, self.shapes)

    def begin(self, chip, starts, goals, budget):
        self.shapes = list(chip.shapes)
        if any(self.shapes[s[2]] != (3, 4) for s in starts) or max(chip.H, chip.W) > CANVAS:
            raise ValueError("liang2021 routes 3x4 droplets on chips up to 30 x 30")
        self.goals = list(goals)
        self.pol = self.policy()
        self._new_run()

    def step(self, chip, act, t):
        k = act.k
        for i in range(k):
            if act.busy(i) or act.pos[i] == self.goals[i]:
                continue
            others = [[act.pos[j]] + ([act.target(j)] if act.busy(j) else []) for j in range(k)]
            p = self.pol.probs(self._obs(chip, k, others, i))
            u = act.pos[i]
            ok = [a for a, d in enumerate(DIRS) if chip.valid((u[0] + d[0], u[1] + d[1], u[2]))]
            if not ok:
                continue
            a = self.pick(p, ok)                     # a legal move drawn from the policy
            v = (u[0] + DIRS[a][0], u[1] + DIRS[a][1], u[2])
            if act.safe(i, v):                       # a move that would merge droplets waits instead
                act.start(i, v)


# ====================================================================== Liang 2021 with a health map (Experiment 39)
def health_channel(health):
    """1 x 30 x 30: the health the router sees, 0 outside the chip."""
    H, W = health.shape
    ch = np.zeros((1, CANVAS, CANVAS), np.float32)
    ch[0, :H, :W] = health
    return ch


class LiangHealthEnv(LiangEnv):
    """LiangEnv plus two changes, so that a health map can be learned and is worth reading: the policy
    sees a fourth channel with the electrode health, and half the chips also have blocked electrodes
    (health 0) on a random 10-50 % of the array. Not Liang et al.'s setting: an extension we test."""

    def __init__(self, seed=0):
        import gymnasium as gym
        super().__init__(seed)
        self.observation_space = gym.spaces.Box(0.0, 1.0, (4, CANVAS, CANVAS), np.float32)

    def reset(self, seed=None, options=None):
        from medaroute.multi import sample_task
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        rng, n = self.rng, CANVAS
        tau = rng.uniform(0.6, 1.0, (n, n))
        use = rng.integers(0, int(rng.integers(1, self.max_use + 1)), (n, n))
        h = tau ** (use // 50)
        if rng.random() < 0.5:
            h = np.where(rng.random((n, n)) < rng.uniform(0.1, 0.5), 0.0, h)
        self.chip = ShapeChip(h, SHAPES)
        self.k = int(rng.integers(2, 4))
        S, G = sample_task(rng, self.k, n, self.chip, BASE)
        self.pos, self.goals = list(S), list(G)
        self.turn, self.moves, self.i = 0, 0, 0
        self.kmax = 2 * (n + n) * self.k
        return self._obs(), {}

    def _obs(self):
        return np.concatenate([super()._obs(), health_channel(self.chip.h)])


@register
class Liang2021Health(Liang2021):
    """Not a published router: Liang 2021's shared policy with a health-map channel, trained on chips
    that also have blocked electrodes (Experiment 39)."""
    name = "liang2021-health"
    citation = "extension of Liang et al. (ICML 2021): health-map input, retrained here"
    uses_health = True
    model_file, n_channels = "liang2021-health.pt", 4
    _policy = None

    def _obs(self, chip, k, others, i):
        return np.concatenate([super()._obs(chip, k, others, i), health_channel(chip.health)])

