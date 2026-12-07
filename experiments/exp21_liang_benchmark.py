"""
Experiment 21 - our planner against Liang et al.'s multi-agent RL router, in THEIR simulator.

Liang et al. (ICML 2021) released the MEDA multi-droplet simulator their MARL agents were
trained in (github.com/tcliang-tw/meda-env). Their paper compares the MARL agents only
with a static offline router, by total reward. Here every router runs in their
simulator, unchanged (medaroute/liang_env.py), on the same stored task sequences:

  Static router      their own baseline (offline x/y routes, retried when a move fails)
  MARL (Liang 2021)  their concurrent PPO agents, retrained with their settings
                     (medaroute/liang_marl.py); observation without health, as published
  MARL + health      the same agents with the health map as a 4th input (our addition)
  Planner            online cost-to-go planner, health-blind (expected steps with p = 1)
  Health planner     the same planner with their move-success model (1 / mean health)

Protocol (their degradation evaluation): one fresh chip per run, 2,000 routing games in a
row on it, so the chip wears as it is used; 30 x 60 electrodes, 7 x 7 droplets,
health tau^floor(n/50) with tau ~ U[0.6, 1) on a fraction `per_degrade` of electrodes.
Every router gets the same chip (same decay factors) and the same 2,000 tasks.
Reported: games where every droplet arrived within their step limit (w + l = 90),
games with a contamination risk (two droplets closer than 1.5 (r_i + r_j)), clean games
(every droplet arrived AND no contamination risk at any step), and their score.
(An electrode loses health only every 50 actuations, so wear shows after hundreds of games.)

  python experiments/exp21_liang_benchmark.py --part plan                 # planners, all settings
  python experiments/exp21_liang_benchmark.py --part train --agents 2 --degrade 1.0 --seed 0 --steps 500000 --threads 5
  python experiments/exp21_liang_benchmark.py --part marl                 # evaluate every trained model
  python experiments/exp21_liang_benchmark.py --part summary
Outputs: results/liang_benchmark/
"""
import argparse, csv, glob, os, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)
from medaroute.liang_env import make_env, task_list, run_episode, StaticRouter, PlannerAgent

OUT = os.path.join(ROOT, "results", "liang_benchmark")
MODELS = os.path.join(OUT, "models")
os.makedirs(MODELS, exist_ok=True)

p = argparse.ArgumentParser()
p.add_argument("--part", choices=["plan", "train", "marl", "summary"], default="plan")
p.add_argument("--agents", type=int, nargs="+", default=[2, 3, 4])
p.add_argument("--degrade", type=float, nargs="+", default=[0.0, 0.5, 1.0])
p.add_argument("--chips", type=int, nargs="+", default=[0, 1, 2, 3, 4])
p.add_argument("--games", type=int, default=2000)
p.add_argument("--seed", type=int, default=0)
p.add_argument("--steps", type=int, default=500_000)
p.add_argument("--threads", type=int, default=0, help="torch threads per run (0 = all but one core)")
p.add_argument("--envs", type=int, default=8)
p.add_argument("--health", action="store_true", help="MARL with the health map as input")
args = p.parse_args()

W, L = 30, 60
FIELDS = ["method", "agents", "degrade", "chip", "game", "success", "clean", "arrived", "steps", "close_steps", "score"]


def evaluate(method, policy, n, deg, chip):
    env = make_env(W, L, n, deg, seed=chip)          # same chip for every method
    tasks = task_list(env, args.games, chip)          # same tasks for every method
    rows = []
    for g, t in enumerate(tasks):
        r = run_episode(env, t, policy)
        rows.append(dict(method=method, agents=n, degrade=deg, chip=chip, game=g, **r))
    return rows


def write(rows, path):
    new = not os.path.exists(path)
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        if new:
            w.writeheader()
        w.writerows(rows)


def done_keys(path):
    if not os.path.exists(path):
        return set()
    with open(path) as f:
        return {(r["method"], int(r["agents"]), float(r["degrade"]), int(r["chip"])) for r in csv.DictReader(f)}


if args.part == "plan":
    path = os.path.join(OUT, "games.csv")
    have = done_keys(path)
    methods = [("Static router (Liang baseline)", StaticRouter),
               ("Planner (health-blind)", lambda: PlannerAgent(health_aware=False)),
               ("Health-aware planner", lambda: PlannerAgent(health_aware=True))]
    for n in args.agents:
        for deg in args.degrade:
            for chip in args.chips:
                for name, mk in methods:
                    if (name, n, deg, chip) in have:
                        continue
                    t0 = time.time()
                    rows = evaluate(name, mk(), n, deg, chip)
                    write(rows, path)
                    s = np.mean([r["success"] for r in rows]) * 100
                    c = np.mean([r["close_steps"] > 0 for r in rows]) * 100
                    print(f"{n} droplets  degrade {deg:.1f}  chip {chip}  {name:32s} all arrived {s:5.1f}%  "
                          f"too close {c:5.1f}%  clean {np.mean([r['clean'] for r in rows]) * 100:5.1f}%  "
                          f"last quarter clean {np.mean([r['clean'] for r in rows[-len(rows) // 4:]]) * 100:5.1f}%  ({time.time() - t0:.0f}s)", flush=True)

elif args.part == "train":
    if args.threads:
        os.environ["MEDA_THREADS"] = str(args.threads)
    from medaroute.liang_marl import MARL
    for n in args.agents:
        for deg in args.degrade:
            tag = f"marl{'_health' if args.health else ''}_n{n}_d{deg:.1f}_s{args.seed}"
            out = os.path.join(MODELS, tag + ".pt")
            if os.path.exists(out):
                print("already trained:", tag)
                continue
            logf = open(os.path.join(OUT, f"train_{tag}.log"), "a")
            def log(msg):
                print(f"[{tag}] {msg}", flush=True)
                logf.write(msg + "\n"); logf.flush()
            m = MARL(W, L, n, health=args.health, seed=args.seed)
            hist = m.train(args.steps, per_degrade=deg, n_envs=args.envs, seed=args.seed, log=log)
            m.save(out)
            with open(os.path.join(OUT, f"curve_{tag}.csv"), "w", newline="") as f:
                w = csv.writer(f); w.writerow(["episode", "score", "all_arrived"])
                w.writerows([(i, round(s, 4), a) for i, (s, a) in enumerate(hist)])

elif args.part == "marl":
    from medaroute.liang_marl import MARL
    path = os.path.join(OUT, "games.csv")
    have = done_keys(path)
    for f in sorted(glob.glob(os.path.join(MODELS, "marl*.pt"))):
        tag = os.path.basename(f)[:-3]
        parts = tag.split("_")
        health = "health" in parts
        n = int([x for x in parts if x.startswith("n")][-1][1:])
        deg = float([x for x in parts if x.startswith("d")][-1][1:])
        seed = int(parts[-1][1:])
        name = f"MARL{' + health' if health else ''} (Liang 2021), seed {seed}"
        m = MARL.load(f)
        policy = lambda env, obs, m=m: m.act(env, greedy=False)
        for chip in args.chips:
            if (name, n, deg, chip) in have:
                continue
            t0 = time.time()
            rows = evaluate(name, policy, n, deg, chip)
            write(rows, path)
            print(f"{n} droplets  degrade {deg:.1f}  chip {chip}  {name:40s} all arrived "
                  f"{np.mean([r['success'] for r in rows]) * 100:5.1f}%  too close "
                  f"{np.mean([r['close_steps'] > 0 for r in rows]) * 100:5.1f}%  clean {np.mean([r['clean'] for r in rows]) * 100:5.1f}%  "
                  f"last quarter clean {np.mean([r['clean'] for r in rows[-len(rows) // 4:]]) * 100:5.1f}%  ({time.time() - t0:.0f}s)", flush=True)

else:   # summary
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    with open(os.path.join(OUT, "games.csv")) as f:
        rows = list(csv.DictReader(f))
    def fam(m):
        return m.split(", seed")[0]
    groups = {}
    for r in rows:
        k = (fam(r["method"]), int(r["agents"]), float(r["degrade"]))
        groups.setdefault(k, []).append(r)
    out = []
    for (m, n, d), rs in sorted(groups.items(), key=lambda x: (x[0][1], x[0][2], x[0][0])):
        # per chip (and seed) means, then mean and 95% CI over those runs
        runs = {}
        for r in rs:
            runs.setdefault((r["method"], r["chip"]), []).append(r)
        succ = np.array([np.mean([int(x["success"]) for x in v]) * 100 for v in runs.values()])
        close = np.array([np.mean([int(x["close_steps"]) > 0 for x in v]) * 100 for v in runs.values()])
        score = np.array([np.mean([float(x["score"]) for x in v]) for v in runs.values()])
        clean = np.array([np.mean([int(x["clean"]) for x in v]) * 100 for v in runs.values()])
        late = np.array([np.mean([int(x["clean"]) for x in v if int(x["game"]) >= args.games * 3 // 4]) * 100 for v in runs.values()])
        ci = lambda a: 1.96 * a.std(ddof=1) / np.sqrt(len(a)) if len(a) > 1 else 0.0
        out.append(dict(method=m, agents=n, degrade=d, runs=len(runs), all_arrived=round(succ.mean(), 1),
                        all_arrived_ci=round(ci(succ), 1), too_close=round(close.mean(), 1),
                        too_close_ci=round(ci(close), 1), clean=round(clean.mean(), 1), clean_ci=round(ci(clean), 1),
                        clean_last_quarter=round(late.mean(), 1), score=round(score.mean(), 2)))
    with open(os.path.join(OUT, "summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(out[0].keys())); w.writeheader(); w.writerows(out)
    for o in out:
        print(o)
    # figure: all-arrived % vs game number (chip wear), per setting
    settings = sorted({(int(r["agents"]), float(r["degrade"])) for r in rows})
    fams = sorted({fam(r["method"]) for r in rows})
    fig, axes = plt.subplots(1, len(settings), figsize=(4.2 * len(settings), 3.6), squeeze=False)
    for ax, (n, d) in zip(axes[0], settings):
        for m in fams:
            rs = [r for r in rows if fam(r["method"]) == m and int(r["agents"]) == n and float(r["degrade"]) == d]
            if not rs:
                continue
            g = np.array([int(r["game"]) for r in rs]); s = np.array([int(r["clean"]) for r in rs])
            bins = np.linspace(0, args.games, 11)
            y = [s[(g >= a) & (g < b)].mean() * 100 for a, b in zip(bins[:-1], bins[1:])]
            ax.plot((bins[:-1] + bins[1:]) / 2, y, marker="o", ms=3, label=m)
        ax.set_title(f"{n} droplets, {int(d * 100)}% degradable")
        ax.set_xlabel("game on the same chip"); ax.set_ylim(0, 102); ax.grid(alpha=.3)
    axes[0][0].set_ylabel("clean games: all arrived, never too close (%)")
    axes[0][-1].legend(fontsize=7, loc="lower left")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "liang_benchmark.png"), dpi=150)
    print("wrote", os.path.join(OUT, "summary.csv"))
