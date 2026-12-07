"""
Retraining Liang et al.'s (ICML 2021) multi-agent RL droplet router in their own simulator.

Their code (stable-baselines 2 on TensorFlow 1) no longer installs, and no trained
models were released, so the agents are retrained here in PyTorch with their settings:
  * concurrent learning: one independent PPO learner per droplet (their default
    `--method concurrent`), all droplets acting in lock-step in the same chip;
  * their observation (w x l x 3 image: other droplets / own goal / own droplet, no
    health), their reward (+1 arrive, -0.05 closer, -0.1 otherwise, -0.8 too close),
    their 8 actions and their episode limit (w + l steps);
  * their network: three VGG blocks (2 x conv3x3 32, pool, 2 x 64, pool, 2 x 128, pool)
    with linear policy and value heads, as in their my_net.VggCnnPolicy;
  * stable-baselines PPO2 defaults: lr 2.5e-4, 128 steps per env, 4 epochs, 4
    minibatches, clip 0.2, entropy 0.01, value 0.5, gamma 0.99, GAE 0.95, grad-norm 0.5.
Differences, stated plainly: several chip copies run in parallel (N_ENVS) to make
training affordable, and episodes end together (when every droplet has arrived or
the step limit is reached) instead of each droplet getting a new task when it arrives.
The option `health=True` adds the electrode-health map as a fourth input channel
(not in their paper; used to ask whether the missing health input is the reason).
"""
from __future__ import annotations

import os
import time

import numpy as np
import torch
import torch.nn as nn

from .liang_env import make_env, task_list, set_task, R

torch.set_num_threads(int(os.environ.get("MEDA_THREADS", max(1, (os.cpu_count() or 2) - 1))))


class VggPolicy(nn.Module):
    def __init__(self, w, l, c_in=3, n_act=8):
        super().__init__()
        def block(i, o):
            return [nn.Conv2d(i, o, 3, padding=1), nn.ReLU(), nn.Conv2d(o, o, 3, padding=1), nn.ReLU(),
                    nn.MaxPool2d(2, ceil_mode=True)]
        self.body = nn.Sequential(*block(c_in, 32), *block(32, 64), *block(64, 128), nn.Flatten())
        with torch.no_grad():
            n = self.body(torch.zeros(1, c_in, w, l)).shape[1]
        self.pi = nn.Linear(n, n_act)
        self.v = nn.Linear(n, 1)
        nn.init.orthogonal_(self.pi.weight, 0.01)
        nn.init.zeros_(self.pi.bias)

    def forward(self, x):
        f = self.body(x)
        return self.pi(f), self.v(f).squeeze(-1)


def observe(env, i, health=False):
    """Exactly their getOneObs(i) (layer 0 other droplets, 1 own goal, 2 own droplet),
    built with array slices instead of Python loops, channels first."""
    rm = env.routing_manager
    o = np.zeros((4 if health else 3, env.width, env.length), dtype=np.float32)
    def put(d, k):
        o[k, max(d.y_min, 0):min(d.y_max, env.width - 1) + 1, max(d.x_min, 0):min(d.x_max, env.length - 1) + 1] = 1
    for j, d in enumerate(rm.droplets):
        if j != i:
            put(d, 0)
    put(rm.destinations[i], 1)
    put(rm.droplets[i], 2)
    if health:
        o[3] = env.m_health
    return o


class MARL:
    """Independent (concurrent) PPO learners, one per droplet, as in Liang et al."""

    def __init__(self, w=30, l=60, n_agents=2, health=False, seed=0, device="cpu"):
        torch.manual_seed(seed)
        self.w, self.l, self.n, self.health = w, l, n_agents, health
        self.device = device
        c = 4 if health else 3
        self.nets = [VggPolicy(w, l, c).to(device) for _ in range(n_agents)]
        self.opts = [torch.optim.Adam(p.parameters(), lr=2.5e-4, eps=1e-5) for p in self.nets]

    # ---------------------------------------------------------------- acting
    @torch.no_grad()
    def act(self, env, greedy=False):
        acts = []
        for i in range(self.n):
            x = torch.as_tensor(observe(env, i, self.health)[None], device=self.device)
            logits, _ = self.nets[i](x)
            if greedy:
                acts.append(int(logits.argmax(-1)))
            else:
                acts.append(int(torch.distributions.Categorical(logits=logits).sample()))
        return acts

    def save(self, path):
        torch.save({"nets": [p.state_dict() for p in self.nets], "health": self.health,
                    "w": self.w, "l": self.l, "n": self.n}, path)

    @classmethod
    def load(cls, path, device="cpu"):
        d = torch.load(path, map_location=device)
        m = cls(d["w"], d["l"], d["n"], d["health"], device=device)
        for p, s in zip(m.nets, d["nets"]):
            p.load_state_dict(s)
        return m

    # ---------------------------------------------------------------- training
    def train(self, total_steps, per_degrade=0.0, n_envs=8, seed=0, log=None, n_steps=128,
              epochs=4, minibatches=4, gamma=0.99, lam=0.95, clip=0.2, ent=0.01, vf=0.5,
              chip_life=2000):
        """total_steps = droplet moves per agent (as stable-baselines counts them).
        With degradation, each chip copy is replaced by a fresh chip (new random decay
        factors) after `chip_life` episodes, so training covers the whole range of wear
        seen in the evaluation (episodes 1..chip_life on one chip)."""
        n_chips = [0] * n_envs
        new = lambda k: make_env(self.w, self.l, self.n, per_degrade, seed=100_000 * (seed + 1) + 1000 * n_chips[k] + k)
        envs = [new(k) for k in range(n_envs)]
        ep_count = [0] * n_envs
        for e in envs:
            e.reset()
        ep_ret = np.zeros(n_envs)
        ep_hist = []
        t0, done_steps, it = time.time(), 0, 0
        while done_steps < total_steps:
            buf = [dict(o=[], a=[], lp=[], v=[], r=[], m=[], d=[]) for _ in range(self.n)]
            for t in range(n_steps):
                active = np.array([[not e.dones[a] for a in e.agents] for e in envs])   # (E, n)
                obs = np.stack([[observe(e, i, self.health) for i in range(self.n)] for e in envs])  # E,n,C,H,W
                acts = np.zeros((n_envs, self.n), dtype=int)
                for i in range(self.n):
                    with torch.no_grad():
                        logits, v = self.nets[i](torch.as_tensor(obs[:, i], device=self.device))
                        dist = torch.distributions.Categorical(logits=logits)
                        a = dist.sample()
                    acts[:, i] = a.cpu().numpy()
                    buf[i]["o"].append(obs[:, i]); buf[i]["a"].append(acts[:, i])
                    buf[i]["lp"].append(dist.log_prob(a).cpu().numpy()); buf[i]["v"].append(v.cpu().numpy())
                    buf[i]["m"].append(active[:, i].astype(np.float32))
                rews = np.zeros((n_envs, self.n)); term = np.zeros((n_envs, self.n))
                for k, e in enumerate(envs):
                    _, r, d, _ = e.step({ag: int(acts[k, i]) for i, ag in enumerate(e.agents)})
                    rr = np.array([r[ag] for ag in e.agents]) * active[k]
                    rews[k] = rr
                    term[k] = np.array([d[ag] for ag in e.agents], dtype=float)
                    ep_ret[k] += rr.mean()
                    if all(d.values()):
                        ep_hist.append((ep_ret[k], int(all(e.routing_manager.getTaskStatus()))))
                        ep_ret[k] = 0
                        ep_count[k] += 1
                        if per_degrade > 0 and ep_count[k] % chip_life == 0:
                            n_chips[k] += 1
                            envs[k] = e = new(k)
                        e.reset()
                for i in range(self.n):
                    buf[i]["r"].append(rews[:, i]); buf[i]["d"].append(term[:, i])
                done_steps += n_envs
            # bootstrap values and update each learner
            for i in range(self.n):
                b = {k: np.array(v) for k, v in buf[i].items()}        # (T, E, ...)
                with torch.no_grad():
                    last_obs = np.stack([observe(e, i, self.health) for e in envs])
                    _, last_v = self.nets[i](torch.as_tensor(last_obs, device=self.device))
                    last_v = last_v.cpu().numpy() * np.array([not e.dones[e.agents[i]] for e in envs])
                adv = np.zeros_like(b["r"]); gae = np.zeros(n_envs)
                for t in reversed(range(n_steps)):
                    nv = last_v if t == n_steps - 1 else b["v"][t + 1] * b["m"][t + 1]
                    nonterm = 1.0 - b["d"][t]
                    delta = b["r"][t] + gamma * nv * nonterm - b["v"][t]
                    gae = delta + gamma * lam * nonterm * gae
                    adv[t] = gae
                ret = adv + b["v"]
                mask = b["m"].reshape(-1) > 0
                O = torch.as_tensor(b["o"].reshape(-1, *b["o"].shape[2:])[mask], device=self.device)
                A = torch.as_tensor(b["a"].reshape(-1)[mask], device=self.device)
                LP = torch.as_tensor(b["lp"].reshape(-1)[mask], device=self.device)
                RET = torch.as_tensor(ret.reshape(-1)[mask], dtype=torch.float32, device=self.device)
                ADV = torch.as_tensor(adv.reshape(-1)[mask], dtype=torch.float32, device=self.device)
                N = len(A)
                if N < 8:
                    continue
                ADV = (ADV - ADV.mean()) / (ADV.std() + 1e-8)      # once per batch (as PPO2)
                mb = max(1, N // minibatches)
                for _ in range(epochs):
                    perm = torch.randperm(N, device=self.device)
                    for s in range(0, N, mb):
                        idx = perm[s:s + mb]
                        if len(idx) < 2:
                            continue
                        logits, v = self.nets[i](O[idx])
                        dist = torch.distributions.Categorical(logits=logits)
                        lp = dist.log_prob(A[idx])
                        adv_b = ADV[idx]
                        ratio = torch.exp(lp - LP[idx])
                        pl = -torch.min(ratio * adv_b, torch.clamp(ratio, 1 - clip, 1 + clip) * adv_b).mean()
                        vl = ((v - RET[idx]) ** 2).mean()
                        loss = pl + vf * vl - ent * dist.entropy().mean()
                        self.opts[i].zero_grad()
                        loss.backward()
                        nn.utils.clip_grad_norm_(self.nets[i].parameters(), 0.5)
                        self.opts[i].step()
            it += 1
            if log and it % 10 == 0 and ep_hist:
                last = ep_hist[-200:]
                msg = (f"steps {done_steps:>9,d}  episodes {len(ep_hist):>7,d}  score {np.mean([s for s, _ in last]):6.2f}  "
                       f"all arrived {100 * np.mean([x for _, x in last]):5.1f}%  {time.time() - t0:7.0f}s")
                log(msg)
        return ep_hist
