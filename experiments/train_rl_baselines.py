"""Retrain the two learned routers from the literature for the benchmark (medabench/learned.py).

    python experiments/train_rl_baselines.py elfar2023 --steps 1500000
    python experiments/train_rl_baselines.py liang2021 --steps 1500000

Both use PPO (Stable-Baselines3) on CPU with 8 parallel environments, each on its own
paper's chip distribution at the benchmark's 30 x 30 scale. Elfar et al. used PPO2 with
8 workers and a learning rate of 3.5e-4, decayed by 0.7 whenever the success rate passes
0.99 (down to 1e-6); the same schedule is used for both routers. The weights go to
medabench/models/<router>.pt and a training log to results/benchmark/training/<router>.csv.

Tuning (what the papers leave open) is judged only on held-out chips of each paper's own
distribution, never on the benchmark: every 250,000 steps the policy runs 200 held-out
episodes (moves drawn from the policy, as at test time) and the weights with the highest
success rate (fewest actions on ties) are kept. The published weights come from

    python experiments/train_rl_baselines.py elfar2023 --steps 2000000
    python experiments/train_rl_baselines.py liang2021 --steps 2000000 --max-use 800
    python experiments/train_rl_baselines.py liang2021 --steps 1500000 --init --log liang2021_mild

(A further 1.5 million Elfar steps with discount 0.95 did not beat the first weights on the
held-out chips, so they were not kept. Liang's second stage uses the milder default prior use.)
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
from medabench.learned import ElfarEnv, ElfarTimeEnv, LiangEnv, LiangHealthEnv, policy_kwargs, MODEL_DIR  # noqa: E402

from stable_baselines3 import PPO  # noqa: E402
from stable_baselines3.common.callbacks import BaseCallback  # noqa: E402
from stable_baselines3.common.vec_env import SubprocVecEnv  # noqa: E402

ENVS = {"elfar2023": ElfarEnv, "elfar2023-time": ElfarTimeEnv, "liang2021": LiangEnv, "liang2021-health": LiangHealthEnv}
ROOT = os.path.join(os.path.dirname(__file__), "..")


class GymEnv(gym.Env):
    def __init__(self, router, seed, max_use=None):
        self.inner = ENVS[router](seed)
        if max_use is not None:
            self.inner.max_use = max_use
        self.observation_space = self.inner.observation_space
        self.action_space = self.inner.action_space

    def reset(self, *, seed=None, options=None):
        return self.inner.reset(seed, options)

    def step(self, a):
        return self.inner.step(a)


def validate(policy, router, n=200):
    """Success rate and mean actions on held-out episodes of the paper's own chips."""
    rng, wins, acts, times = np.random.default_rng(1), 0, [], []
    for j in range(n):
        env = ENVS[router]()
        obs, _ = env.reset(seed=10**6 + j)
        k = 0
        while True:
            with torch.no_grad():
                p = policy.get_distribution(torch.as_tensor(obs[None])).distribution.probs[0].numpy()
            obs, _, done, trunc, info = env.step(int(rng.choice(8, p=p / p.sum())))
            k += 1
            if done or trunc:
                break
        wins += done
        acts.append(k)
        if done and "time" in info:
            times.append(info["time"])
    validate.mean_time = float(np.mean(times)) if times else None
    return wins / n, float(np.mean(acts))


class Schedule(BaseCallback):
    """Elfar et al.'s learning-rate rule, plus a log of the success rate."""

    def __init__(self, log_path, lr, router, window=400, val_every=250_000):
        super().__init__()
        self.router, self.val_every, self.next_val = router, val_every, 0
        self.best, self.best_state, self.val_rows = None, None, []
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
        if self.num_timesteps >= self.next_val:
            self._validate()
            self.next_val += self.val_every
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

    def _validate(self):
        rate, acts = validate(self.model.policy, self.router)
        self.val_rows.append((self.num_timesteps, rate, round(acts, 2)))
        print(f"  held-out check at {self.num_timesteps}: success {rate:.3f}, {acts:.1f} actions", flush=True)
        t = validate.mean_time
        if t is not None:                          # time-aware variant: keep the fastest at equal success
            print(f"    mean time of the delivered episodes {t:.1f}", flush=True)
        key = (rate, -(t if t is not None else acts))
        if self.best is None or key > self.best:
            self.best = key
            self.best_state = {k: v.detach().clone() for k, v in self.model.policy.state_dict().items()}
        with open(self.log_path.replace(".csv", "_heldout.csv"), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["timesteps", "heldout_success", "heldout_mean_actions"])
            w.writerows(self.val_rows)

    def _on_training_end(self):
        self._validate()
        self.model.policy.load_state_dict(self.best_state)
        print(f"kept weights with held-out success {self.best[0]:.3f}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("router", choices=sorted(ENVS))
    ap.add_argument("--steps", type=int, default=1_500_000)
    ap.add_argument("--envs", type=int, default=8)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--gamma", type=float, default=0.99)
    ap.add_argument("--max-use", type=int, default=None, help="liang2021: most prior actuations per electrode")
    ap.add_argument("--init", action="store_true", help="continue from the saved weights")
    ap.add_argument("--out", default=None, help="where to save the weights (default: medabench/models)")
    ap.add_argument("--log", default=None, help="training log name (default: the router)")
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    lr = 3.5e-4
    venv = SubprocVecEnv([lambda i=i: GymEnv(a.router, 1000 * a.seed + i, a.max_use) for i in range(a.envs)])
    model = PPO("CnnPolicy", venv, learning_rate=lr, n_steps=256, batch_size=512, n_epochs=4, gamma=a.gamma,
                gae_lambda=0.95, ent_coef=0.01, clip_range=0.2, policy_kwargs=policy_kwargs(),
                seed=a.seed, verbose=0, device="cpu")
    path = os.path.join(MODEL_DIR, f"{a.router}.pt")
    if a.init:
        model.policy.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    os.makedirs(os.path.join(ROOT, "results", "benchmark", "training"), exist_ok=True)
    cb = Schedule(os.path.join(ROOT, "results", "benchmark", "training", f"{a.log or a.router}.csv"), lr, a.router)
    model.learn(a.steps, callback=cb)
    os.makedirs(MODEL_DIR, exist_ok=True)
    out = path if a.out is None else a.out
    torch.save(model.policy.state_dict(), out)
    print("saved", out)


if __name__ == "__main__":
    main()
