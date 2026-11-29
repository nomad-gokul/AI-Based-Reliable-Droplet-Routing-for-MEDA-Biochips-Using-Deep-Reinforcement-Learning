"""
Experiment 7 - Making the health-aware PPO agent beat PPO without health.

Same benchmark as Experiment 6 with PPO: 12x12 chip, 3x3 droplet, each
electrode blocked with probability b (10 ... 90 %), a move succeeds with
probability = share of good electrodes under the droplet. Every agent is
trained on chips with random 0-90 % blockage, and all methods are tested on
the SAME 300 tasks per blockage level as Experiment 6.

PPO variants (same network, same training budget):
  nohealth       sees droplet + goal only                          (baseline)
  health         + the blockage/health map; exp6 training rules    (baseline)
  shaped         health map + health-aware reward shaping, 2x training limit
  costmap        + move-success map and health-aware cost-to-go map
  costmap_shaped costmap + reward shaping
  full           costmap + shaping + warm start by imitating health-aware A*

  python experiments/exp7_health_ppo.py train --variant full --seed 0 --steps 500000
  python experiments/exp7_health_ppo.py eval --runs nohealth:0 health:0 full:0
Outputs go to results/health_ppo/ (models in results/health_ppo/models/).
"""
import argparse, copy, csv, json, math, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute.env import ACTIONS
from medaroute.blockage import HealthPPOEnv
from medaroute.routers import ROUTERS, run_router, astar, health_astar

OUT = os.path.join(HERE, "..", "results", "health_ppo")
SIZE, RADIUS, MIN_DIST = 12, 1, 3          # exp6 --size 12 settings
LEVELS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
NO_DEADLINE = 10.0

VARIANTS = {
    "nohealth":       dict(obs="none", shaping=0.0, slack=3.0, extra=5, bc=False),
    "health":         dict(obs="map",  shaping=0.0, slack=3.0, extra=5, bc=False),
    "shaped":         dict(obs="map",  shaping=1.0, slack=2.0, extra=2, bc=False),
    "costmap":        dict(obs="rich", shaping=0.0, slack=3.0, extra=5, bc=False),
    "costmap_shaped": dict(obs="rich", shaping=1.0, slack=2.0, extra=2, bc=False),
    "full":           dict(obs="rich", shaping=1.0, slack=2.0, extra=2, bc=True),
    # round 2
    "bc_only":        dict(obs="rich", shaping=1.0, slack=2.0, extra=2, bc=True, ppo=False),
    "full_gentle":    dict(obs="rich", shaping=1.0, slack=2.0, extra=2, bc=True, lr=1e-4, ent=0.001),
    "deadline":       dict(obs="rich_time", shaping=1.0, deadline=True, bc=False, lr=1e-4, ent=0.001),
    "deadline_bc":    dict(obs="rich_time", shaping=1.0, deadline=True, bc=True, lr=1e-4, ent=0.001),
    # round 3: droplet-centred view
    "ego":            dict(obs="ego", shaping=1.0, deadline=True, bc=False, lr=3e-4, ent=0.003),
    "ego_bc":         dict(obs="ego", shaping=1.0, deadline=True, bc=True, lr=1e-4, ent=0.001),
    "ego_bc_only":    dict(obs="ego", shaping=1.0, deadline=True, bc=True, ppo=False),
}
LABELS = {
    "nohealth": "PPO (no health)", "health": "PPO (health map)",
    "shaped": "PPO (health map + shaped reward)", "costmap": "PPO (health cost map)",
    "costmap_shaped": "PPO (cost map + shaped reward)", "full": "PPO (cost map + shaping + A* warm start)",
    "bc_only": "Imitation of health-aware A* only", "full_gentle": "PPO (warm start, gentle fine-tune)",
    "deadline": "PPO (deadline-aware)", "deadline_bc": "PPO (deadline-aware + warm start)",
    "ego": "Health-aware PPO (new)", "ego_bc": "Health-aware PPO (new, warm start)",
    "ego_bc_only": "Imitation of health-aware A* (droplet view)",
}


def episode_budget(v, L, rng):
    """Step limit of a training episode. Deadline-aware variants train on the real
    test deadline (1.5x) 70% of the time and on a looser 3x limit otherwise."""
    if v.get("deadline"):
        return math.ceil((1.5 if rng.random() < 0.7 else 3.0) * L)
    return math.ceil(v["slack"] * L) + v["extra"]


def make_env(blockage, variant):
    v = VARIANTS[variant]
    return HealthPPOEnv(blockage, obs=v["obs"], shaping=v["shaping"], height=SIZE, width=SIZE,
                        droplet_radius=RADIUS, min_task_distance=MIN_DIST)


# ======================================================================= train
def train(args):
    import gymnasium as gym
    import torch, torch.nn as nn
    from stable_baselines3 import PPO
    from stable_baselines3.common.monitor import Monitor
    from stable_baselines3.common.vec_env import DummyVecEnv
    from stable_baselines3.common.callbacks import BaseCallback
    from stable_baselines3.common.torch_layers import BaseFeaturesExtractor
    torch.set_num_threads(args.threads)
    v = VARIANTS[args.variant]

    class SmallCNN(BaseFeaturesExtractor):       # same network as exp4 / exp6
        def __init__(self, space, features_dim=256):
            super().__init__(space, features_dim)
            c, h, w = space.shape
            self.cnn = nn.Sequential(nn.Conv2d(c, 32, 3, padding=1), nn.ReLU(),
                                     nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(),
                                     nn.Conv2d(64, 64, 3, padding=1), nn.ReLU(), nn.Flatten())
            with torch.no_grad():
                n = self.cnn(torch.zeros(1, c, h, w)).shape[1]
            self.linear = nn.Sequential(nn.Linear(n, features_dim), nn.ReLU())
        def forward(self, x):
            return self.linear(self.cnn(x))

    class Fresh(gym.Wrapper):                    # new random chip every episode
        def reset(self, **kw):
            obs, info = self.env.reset(options={"new_chip": True})
            e = self.env.unwrapped
            e.max_steps = episode_budget(v, e._cheb(e.pos, e.goal), e.np_random)
            return e._obs(), info

    os.makedirs(os.path.join(OUT, "models"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "logs"), exist_ok=True)
    name = f"{args.variant}_s{args.seed}"
    log = os.path.join(OUT, "logs", name)

    def mk(rank):
        def f():
            e = make_env((0.0, 0.9), args.variant)
            e = Fresh(e)
            if rank == 0:
                e = Monitor(e, log, info_keywords=("reached",))
            e.reset(seed=1000 * args.seed + 7000 + rank)
            return e
        return f

    venv = DummyVecEnv([mk(r) for r in range(8)])
    model = PPO("MlpPolicy", venv, device="cpu", seed=args.seed, verbose=0, n_steps=256,
                batch_size=512, n_epochs=4, learning_rate=v.get("lr", 3e-4), gamma=0.99,
                ent_coef=v.get("ent", 0.01),
                policy_kwargs=dict(features_extractor_class=SmallCNN,
                                   net_arch=dict(pi=[128], vf=[128])))

    if v["bc"]:
        behaviour_clone(model, args)

    class Progress(BaseCallback):
        def __init__(self):
            super().__init__(); self.t0 = time.time(); self.last = 0
        def _on_step(self):
            if self.num_timesteps - self.last >= 25_000:
                self.last = self.num_timesteps
                ep = self.training_env.envs[0]
                while not isinstance(ep, Monitor):
                    ep = ep.env
                rs = [r for r in ep.get_episode_rewards()[-300:]]
                mins = (time.time() - self.t0) / 60
                print(f"  {name}: {self.num_timesteps:>8} steps  {mins:5.1f} min  "
                      f"mean episode reward {np.mean(rs) if rs else float('nan'):.2f}", flush=True)
            return True

    if v.get("ppo", True):                       # bc_only: imitation alone, no PPO
        print(f"training {name} for {args.steps} steps ...", flush=True)
        model.learn(total_timesteps=args.steps, callback=Progress())
    model.save(os.path.join(OUT, "models", name))
    print("saved", name, flush=True)


def behaviour_clone(model, args, episodes=3000, epochs=8):
    """Warm start: teach the policy to copy health-aware A*'s moves, and the value
    head to predict the (shaped) return of those moves, so PPO starts from a
    policy that routes like health-aware A* and a critic that already fits it."""
    import torch
    v = VARIANTS[args.variant]
    rng = np.random.default_rng(args.seed)
    X, Y, G = [], [], []
    for i in range(episodes):
        e = make_env((0.0, 0.9), args.variant)
        e.reset(seed=int(rng.integers(1 << 30)), options={"new_chip": True})
        e.max_steps = episode_budget(v, e._cheb(e.pos, e.goal), rng) if v.get("deadline") else 10 ** 9
        path = health_astar(e, e.pos, e.goal) or []
        rews, done = [], False
        for a in path:
            for _ in range(20):               # retry a failed move, as the executor does
                X.append(e._obs()); Y.append(a)
                _, r, term, trunc, info = e.step(a)
                rews.append(r)
                if term or trunc:
                    done = True
                if info["moved"] or done:
                    break
            else:
                done = True
            if done:
                break
        ret, out = 0.0, []
        for r in reversed(rews):
            ret = r + 0.99 * ret; out.append(ret)
        G.extend(out[::-1])
    X = torch.as_tensor(np.array(X)); Y = torch.as_tensor(np.array(Y))
    G = torch.as_tensor(np.array(G, np.float32))
    pol = model.policy
    opt = torch.optim.Adam(pol.parameters(), lr=1e-3)
    print(f"  behaviour cloning on {len(X)} health-aware A* moves ...", flush=True)
    for ep in range(epochs):
        perm = torch.randperm(len(X)); tot = acc = 0.0
        for k in range(0, len(X), 512):
            idx = perm[k:k + 512]
            values, logp, _ = pol.evaluate_actions(X[idx], Y[idx])
            loss = -logp.mean() + 0.5 * ((values.flatten() - G[idx]) ** 2).mean()
            opt.zero_grad(); loss.backward(); opt.step()
            tot += loss.item() * len(idx)
            with torch.no_grad():
                acc += (pol.get_distribution(X[idx]).distribution.probs.argmax(1) == Y[idx]).float().sum().item()
        print(f"    epoch {ep + 1}: loss {tot / len(X):.3f}  agreement with A* {acc / len(X):.1%}", flush=True)


# ======================================================================== eval
def run_agent(env, model):
    obs = env._obs()
    while True:
        a, _ = model.predict(obs, deterministic=True)
        obs, _, term, trunc, _ = env.step(int(a))
        if term or trunc:
            return {"success": bool(term), "steps": env.steps}


def evaluate(args):
    import torch
    from stable_baselines3 import PPO
    torch.set_num_threads(args.threads)
    runs = [r.split(":") for r in args.runs]                   # variant:seed
    models = {(vn, int(s)): PPO.load(os.path.join(OUT, "models", f"{vn}_s{s}"), device="cpu")
              for vn, s in runs}
    keys = list(ROUTERS) + list(models)
    rows = []
    for li, b in enumerate(LEVELS):
        res = {k: [] for k in keys}
        for seed in range(args.n):
            base = make_env(b, "health")
            base.reset(seed=100_000 * li + seed, options={"new_chip": True})   # exp6's tasks
            L = max(1, len(astar(base, base.pos, base.goal)))
            for k in keys:
                out = {}
                for tag, sl in (("dl", args.slack), ("nodl", NO_DEADLINE)):
                    if k in ROUTERS:
                        e = copy.deepcopy(base); e.max_steps = math.ceil(sl * L)
                        out[tag] = run_router(e, ROUTERS[k])
                    else:
                        e = copy.deepcopy(base)         # same chip, task and random stream
                        e.obs_mode, e.shaping = VARIANTS[k[0]]["obs"], 0.0
                        e.max_steps = math.ceil(sl * L)
                        out[tag] = run_agent(e, models[k])
                res[k].append(out)
        for k in keys:
            rows.append({"blockage": b, "method": k if k in ROUTERS else LABELS[k[0]],
                         "variant": k if k in ROUTERS else k[0], "seed": "" if k in ROUTERS else k[1],
                         "success_deadline": int(sum(x["dl"]["success"] for x in res[k])),
                         "success_no_deadline": int(sum(x["nodl"]["success"] for x in res[k])),
                         "steps_nodl": [x["nodl"]["steps"] if x["nodl"]["success"] else -1 for x in res[k]],
                         "n": args.n})
        line = "  ".join(f"{(k if k in ROUTERS else f'{k[0]}:{k[1]}')}={rows[-len(keys) + i]['success_deadline']}"
                         for i, k in enumerate(keys))
        print(f"{b:>4.0%}  deadline successes: {line}", flush=True)
    return rows


def report(rows, args):
    """CSV + bar charts (mean over seeds, error bar = min..max) + paired routing time."""
    os.makedirs(OUT, exist_ok=True)
    tag = args.tag
    with open(os.path.join(OUT, f"runs_{tag}.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[k for k in rows[0] if k != "steps_nodl"])
        w.writeheader(); w.writerows([{k: v for k, v in r.items() if k != "steps_nodl"} for r in rows])

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    methods = list(dict.fromkeys(r["method"] for r in rows))
    summ = []
    for b in LEVELS:
        R = [r for r in rows if r["blockage"] == b]
        # paired routing time: tasks every run of every method solved (no deadline)
        ok = np.all([np.array(r["steps_nodl"]) >= 0 for r in R], axis=0)
        for m in methods:
            rm = [r for r in R if r["method"] == m]
            dl = np.array([r["success_deadline"] for r in rm]); nd = np.array([r["success_no_deadline"] for r in rm])
            st = np.mean([np.array(r["steps_nodl"])[ok].mean() for r in rm]) if ok.any() else float("nan")
            summ.append({"blockage": b, "method": m, "seeds": len(rm),
                         "deadline_mean": dl.mean(), "deadline_min": dl.min(), "deadline_max": dl.max(),
                         "nodeadline_mean": nd.mean(), "nodeadline_min": nd.min(), "nodeadline_max": nd.max(),
                         "paired_steps": st, "n_paired": int(ok.sum()), "n": args.n})
    with open(os.path.join(OUT, f"summary_{tag}.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=summ[0].keys()); w.writeheader(); w.writerows(summ)

    x = np.array(LEVELS) * 100
    nseeds = max(s["seeds"] for s in summ)
    title = (f"{SIZE}x{SIZE} chip, soft blockage, 3x3 droplet, {args.n} tasks/level"
             + (f", PPO: mean of {nseeds} seeds (bars show min-max)" if nseeds > 1 else ""))
    colors = {"A*": "tab:blue", "Health-aware A*": "tab:orange", "PPO (no health)": "tab:gray",
              "PPO (health map)": "tab:green", "Health-aware PPO (new)": "tab:pink",
              "Health-aware PPO (new, warm start)": "tab:red",
              "Imitation of health-aware A* (droplet view)": "tab:brown"}
    fig, axes = plt.subplots(1, 2, figsize=(14, 4.8))
    width = 0.8 / len(methods)
    for ax, key, sub in zip(axes, ["deadline", "nodeadline"],
                            [f"within the deadline ({args.slack}x shortest path)",
                             f"eventually (budget {NO_DEADLINE:.0f}x)"]):
        for k, m in enumerate(methods):
            S = [s for s in summ if s["method"] == m]
            mean = np.array([s[f"{key}_mean"] for s in S])
            err = np.array([[s[f"{key}_mean"] - s[f"{key}_min"] for s in S],
                            [s[f"{key}_max"] - s[f"{key}_mean"] for s in S]])
            pos = np.arange(len(x)) + (k - (len(methods) - 1) / 2) * width
            bars = ax.bar(pos, mean, width, label=m, color=colors.get(m),
                          yerr=err if S[0]["seeds"] > 1 else None, capsize=1.5, error_kw=dict(lw=0.7))
            ax.bar_label(bars, labels=[f"{v:.0f}" for v in mean], fontsize=5.5, padding=1)
        ax.set_xticks(np.arange(len(x)), [f"{v:.0f}" for v in x])
        ax.set_xlabel("Blocked electrodes (% of chip)"); ax.set_ylabel(f"Successful tasks (out of {args.n})")
        ax.set_ylim(0, args.n * 1.25); ax.set_title(f"Successful tasks {sub}", fontsize=10)
        ax.grid(axis="y", alpha=0.3); ax.legend(fontsize=7, ncol=3, loc="upper right")
    fig.suptitle(title, fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, f"count_{tag}.png"), dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    for m, mk_ in zip(methods, "osd^vx"):
        ax.plot(x, [s["paired_steps"] for s in summ if s["method"] == m], marker=mk_, label=m,
                color=colors.get(m))
    lo, hi = ax.get_ylim(); ax.set_ylim(lo - 0.12 * (hi - lo), hi)
    for xv, s in zip(x, [s for s in summ if s["method"] == methods[0]]):
        ax.annotate(f"n={s['n_paired']}", (xv, 0), xycoords=("data", "axes fraction"), xytext=(0, 4),
                    textcoords="offset points", ha="center", fontsize=7, color="gray")
    ax.set_xticks(x); ax.set_xlabel("Blocked electrodes (% of chip)")
    ax.set_ylabel("Mean routing time on the same tasks (steps)")
    ax.set_title(title + "\nonly tasks solved by every method and seed (n = tasks per level)", fontsize=8)
    ax.grid(alpha=0.3); ax.legend(fontsize=7)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, f"steps_{tag}.png"), dpi=200); plt.close(fig)

    print(f"\n{'blocked':>7} " + " ".join(f"{m[:22]:>23}" for m in methods))
    for b in LEVELS:
        print(f"{b:>7.0%} " + " ".join(
            f"{s['deadline_mean']:>11.1f} / {s['nodeadline_mean']:>9.1f}" for s in summ
            if s["blockage"] == b))
    print("saved to", OUT)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("train")
    t.add_argument("--variant", choices=list(VARIANTS), required=True)
    t.add_argument("--seed", type=int, default=0)
    t.add_argument("--steps", type=int, default=500_000)
    t.add_argument("--threads", type=int, default=2)
    e = sub.add_parser("eval")
    e.add_argument("--runs", nargs="+", required=True, help="variant:seed ...")
    e.add_argument("--n", type=int, default=300)
    e.add_argument("--slack", type=float, default=1.5)
    e.add_argument("--tag", default="screen")
    e.add_argument("--threads", type=int, default=4)
    mg = sub.add_parser("merge", help="combine the raw results of several eval runs into one report")
    mg.add_argument("--tags", nargs="+", required=True)
    mg.add_argument("--tag", default="final")
    mg.add_argument("--n", type=int, default=300)
    mg.add_argument("--slack", type=float, default=1.5)
    a = p.parse_args()
    if a.cmd == "train":
        train(a)
    elif a.cmd == "eval":
        rows = evaluate(a)
        with open(os.path.join(OUT, f"raw_{a.tag}.json"), "w") as f:
            json.dump(rows, f)
        report(rows, a)
    else:                       # routers are in every raw file: keep them once
        rows, seen = [], set()
        for t in a.tags:
            for r in json.load(open(os.path.join(OUT, f"raw_{t}.json"))):
                key = (r["blockage"], r["method"], r["seed"])
                if key not in seen:
                    seen.add(key); rows.append(r)
        order = {b: i for i, b in enumerate(LEVELS)}
        rows.sort(key=lambda r: order[r["blockage"]])
        report(rows, a)
