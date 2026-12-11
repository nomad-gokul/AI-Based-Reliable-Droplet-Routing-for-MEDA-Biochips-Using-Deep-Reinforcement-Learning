"""Retrain the two learned routers from the literature for the benchmark (medabench/learned.py).

    python experiments/train_rl_baselines.py elfar2023 --steps 1500000
    python experiments/train_rl_baselines.py liang2021 --steps 1500000

Both use PPO (Stable-Baselines3) on CPU with 8 parallel environments, each on its own
paper's chip distribution at the benchmark's 30 x 30 scale. Elfar et al. used PPO2 with
8 workers and a learning rate of 3.5e-4, decayed by 0.7 whenever the success rate passes
0.99 (down to 1e-6); the same schedule is used for both routers. The weights go to
medabench/models/<router>.pt and a training log to results/benchmark/training/<router>.csv.
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
import time

import numpy as np
import gymnasium as gym
import torch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from medabench.learned import ElfarEnv, LiangEnv, policy_kwargs, MODEL_DIR  # noqa: E402

from stable_baselines3 import PPO  # noqa: E402
from stable_baselines3.common.callbacks import BaseCallback  # noqa: E402
from stable_baselines3.common.vec_env import SubprocVecEnv  # noqa: E402

ENVS = {"elfar2023": ElfarEnv, "liang2021": LiangEnv}
ROOT = os.path.join(os.path.dirname(__file__), "..")


class GymEnv(gym.Env):
    def __init__(self, router, seed):
        self.inner = ENVS[router](seed)
        self.observation_space = self.inner.observation_space
        self.action_space = self.inner.action_space

    def reset(self, *, seed=None, options=None):
        return self.inner.reset(seed, options)

    def step(self, a):
        return self.inner.step(a)


class Schedule(BaseCallback):
    """Elfar et al.'s learning-rate rule, plus a log of the success rate."""

    def __init__(self, log_path, lr, window=400):
        super().__init__()
        self.lr, self.window, self.done = lr, window, []
        self.log_path, self.t0, self.next_log = log_path, time.time(), 0
        self.rows = []

    def _on_step(self):
        for info, d in zip(self.locals["infos"], self.locals["dones"]):
            if d:
                self.done.append(bool(info.get("is_success")))
        if len(self.done) >= self.window:
            rate = float(np.mean(self.done[-self.window:]))
            if rate > 0.99 and self.lr > 1e-6:
                self.lr = max(1e-6, self.lr * 0.7)
                self.done = []
                for g in self.model.policy.optimizer.param_groups:
                    g["lr"] = self.lr
                self.model.learning_rate = self.lr
                self.model.lr_schedule = lambda _: self.lr
        if self.num_timesteps >= self.next_log:
            rate = float(np.mean(self.done[-self.window:])) if self.done else float("nan")
            self.rows.append((self.num_timesteps, round(time.time() - self.t0), rate, self.lr))
            print(f"{self.num_timesteps:>9} steps  {self.rows[-1][1]:>6} s  success {rate:.3f}  lr {self.lr:.2e}",
                  flush=True)
            self.next_log += 25_000
            with open(self.log_path, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["timesteps", "seconds", "success_rate_last_400_episodes", "learning_rate"])
                w.writerows(self.rows)
        return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("router", choices=sorted(ENVS))
    ap.add_argument("--steps", type=int, default=1_500_000)
    ap.add_argument("--envs", type=int, default=8)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--threads", type=int, default=4)
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    lr = 3.5e-4
    venv = SubprocVecEnv([lambda i=i: GymEnv(a.router, 1000 * a.seed + i) for i in range(a.envs)])
    model = PPO("CnnPolicy", venv, learning_rate=lr, n_steps=256, batch_size=512, n_epochs=4, gamma=0.99,
                gae_lambda=0.95, ent_coef=0.01, clip_range=0.2, policy_kwargs=policy_kwargs(),
                seed=a.seed, verbose=0, device="cpu")
    os.makedirs(os.path.join(ROOT, "results", "benchmark", "training"), exist_ok=True)
    cb = Schedule(os.path.join(ROOT, "results", "benchmark", "training", f"{a.router}.csv"), lr)
    model.learn(a.steps, callback=cb)
    os.makedirs(MODEL_DIR, exist_ok=True)
    torch.save(model.policy.state_dict(), os.path.join(MODEL_DIR, f"{a.router}.pt"))
    print("saved", os.path.join(MODEL_DIR, f"{a.router}.pt"))


if __name__ == "__main__":
    main()
