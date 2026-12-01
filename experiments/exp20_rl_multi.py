"""
Experiment 20 - A learned controller (PPO) on top of the joint plan for several droplets.

See medaroute/rl_multi.py for the controller. Training:
  1. behaviour cloning: copy Experiment 13's executor (follow the plan, else wait)
  2. PPO on the real reward (1 if every droplet arrives within the deadline), with
     common random numbers: in every training run the advantage is the policy's
     outcome minus the planner's outcome on the same chip and the same dice
     (a valid baseline: it does not depend on the policy's actions)
  3. the weights that score best on validation tasks (never the test tasks) are kept
Test: Experiment 13's tasks (3 droplets, 30x30, 20/30/40% blocked), several dice per task,
paired comparison with the planner and with hand-made rules.

  python experiments/exp20_rl_multi.py tasks --set train --first 9000000 --n 400
  python experiments/exp20_rl_multi.py tasks --set test --n 100
  python experiments/exp20_rl_multi.py train --seed 0 --iters 300
  python experiments/exp20_rl_multi.py test --seed 0
  python experiments/exp20_rl_multi.py summary
Outputs: results/rl_multi/
"""
import argparse, glob, json, math, os, pickle, sys, time
import multiprocessing as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute.rl_multi import (Task, run_episode, planner_policy, candidate_plans, plan_features,  # noqa: E402
                                N_FEAT, N_ACT, N_PFEAT, MAX_CAND)

LEVELS = (0.2, 0.3, 0.4)
# number of droplets and chip size; the defaults (3 droplets, 30x30) are the published Experiment 20 set-up,
# other set-ups get their own output and task folders (set by the --droplets / --size options below)
K, SIZE = 3, 30
OUT = os.path.join(HERE, "..", "results", "rl_multi")
TASKS = os.environ.get("MEDA_TASKS", os.path.join(HERE, "..", "results", "rl_multi", "tasks"))


def configure(k, size):
    global K, SIZE, OUT, TASKS
    K, SIZE = k, size
    if (k, size) != (3, 30):
        OUT = os.path.join(HERE, "..", "results", "rl_multi", f"k{k}_s{size}")
        TASKS = os.path.join(os.environ.get("MEDA_TASKS", os.path.join(HERE, "..", "results", "rl_multi", "tasks")),
                             f"k{k}_s{size}")


# ------------------------------------------------------------------ policy (numpy forward, torch training)
def init_params(rng, sizes=(N_FEAT, 128, 128)):
    P = {}
    for name, out, ins in (("pi", N_ACT, sizes), ("v", 1, sizes), ("sel", 1, (N_PFEAT, 64, 64))):
        dims = list(ins) + [out]
        for l in range(len(dims) - 1):
            P[f"{name}W{l}"] = (rng.standard_normal((dims[l], dims[l + 1])) * np.sqrt(2 / dims[l])).astype(np.float32)
            P[f"{name}b{l}"] = np.zeros(dims[l + 1], np.float32)
        P[f"{name}W{len(dims) - 2}"] *= 0.01
    return P


def forward(P, x, name="pi"):
    h = x
    n = sum(1 for key in P if key.startswith(name + "W"))
    for l in range(n):
        h = h @ P[f"{name}W{l}"] + P[f"{name}b{l}"]
        if l < n - 1:
            h = np.maximum(h, 0)
    return h


def make_policy(P, greedy, rng):
    def pol(f, mask, ready):
        z = forward(P, f[None])[0]
        z = np.where(mask, z, -1e9)
        if greedy:
            return int(np.argmax(z))
        p = np.exp(z - z.max()); p /= p.sum()
        return int(rng.choice(N_ACT, p=p))
    return pol


# hand-made rules (fair baselines for the learned controller)
def rule_go(f, mask, ready):
    return 0 if mask[0] else 1


def make_rule_detour(w):
    def pol(f, mask, ready):
        if ready and mask[0]:
            return 0
        if f[6] * 20 >= w and mask[2]:
            return 2
        return 1
    return pol


RULES = {"Joint plan (Exp 13)": planner_policy, "+ always go when free": rule_go,
         "+ detour after 2 waits": make_rule_detour(2), "+ detour after 6 waits": make_rule_detour(6)}


# ------------------------------------------------------------------ tasks
def task_path(set_, seed, b):
    return os.path.join(TASKS, set_, f"k{K}_b{b}_s{seed}.pkl")


def _build_one(job):
    set_, s, b, k, size, tasks = job
    f = os.path.join(tasks, set_, f"k{k}_b{b}_s{s}.pkl")
    if os.path.exists(f):
        return 0
    seed = s + 1000 * int(round(100 * b)) if s >= 1_000_000 else 7_000_000 + 100_000 * k + 1000 * int(round(100 * b)) + s
    if size != 30:
        seed += 10_000_000 * size                      # other chips than Experiment 13's
    try:
        T = Task(seed, k, b, size=size)
    except RuntimeError:                              # droplets could not be placed on this chip
        return 0
    c = candidate_plans(T)
    T.cand_names = sorted(c, key=lambda n: n != "cbs")[:MAX_CAND]
    T.cands = [c[n] for n in T.cand_names]
    T.cbs_paths = T.paths
    T.pf = np.array([plan_features(T, c[n], n == "cbs") for n in T.cand_names])
    tmp = f + ".tmp"
    pickle.dump(T, open(tmp, "wb"))
    os.replace(tmp, f)
    return 1


def build(set_, seeds, workers=1):
    """Build tasks (chip, droplets, CBS plan, candidate plans) in parallel; already built ones are skipped."""
    os.makedirs(os.path.join(TASKS, set_), exist_ok=True)
    jobs = [(set_, s, b, K, SIZE, TASKS) for s in seeds for b in LEVELS]
    t0, n = time.time(), 0
    with mp.Pool(workers) as pool:
        for i, _ in enumerate(pool.imap_unordered(_build_one, jobs), 1):
            if i % 25 == 0 or i == len(jobs):
                print(f"  built {i}/{len(jobs)} {set_} tasks ({K} droplets, {SIZE}x{SIZE})  {(time.time() - t0) / 60:.1f} min", flush=True)


_cache = {}


def load(f):
    """Load a cached task; add its candidate plans and their features the first time."""
    if f not in _cache:
        T = pickle.load(open(f, "rb"))
        if not hasattr(T, "cands"):
            c = candidate_plans(T)
            T.cand_names = sorted(c, key=lambda n: n != "cbs")[:MAX_CAND]
            T.cands = [c[n] for n in T.cand_names]
            T.cbs_paths = T.paths
            T.pf = np.array([plan_features(T, c[n], n == "cbs") for n in T.cand_names])
            pickle.dump(T, open(f, "wb"))
        _cache[f] = T
    return _cache[f]


def select(P, T, greedy, rng):
    """Learned plan selector: index of the chosen candidate plan."""
    if P is None or len(T.cands) == 0:
        return 0
    z = forward(P, T.pf, "sel")[:, 0]
    if greedy:
        return int(np.argmax(z))
    p = np.exp(z - z.max()); p /= p.sum()
    return int(rng.choice(len(z), p=p))


def episode(T, plan_idx, dice, pol, rec=None):
    T.paths = T.cands[plan_idx] if T.cands else T.cbs_paths
    try:
        return float(run_episode(T, np.random.default_rng(dice), pol, rec)[0])
    finally:
        T.paths = T.cbs_paths


# ------------------------------------------------------------------ rollouts (worker processes)
def _rollout(job):
    P, f, dice, greedy, learn_exec = job
    T = load(f)
    rng = np.random.default_rng(dice + 77)
    c = select(P, T, greedy, rng)
    rec = []
    pol = make_policy(P, greedy, rng) if learn_exec else planner_policy
    ok = episode(T, c, dice, pol, rec)
    base = episode(T, 0, dice, planner_policy)
    return f, dice, ok, base, rec, c


def sim_pick(T, n):
    """Planner baseline: simulate every candidate plan n times (other dice than the test)
    and keep the one that met the deadline most often."""
    if not T.cands:
        return 0
    sc = [np.mean([episode(T, c, 8_000_000 + d, planner_policy) for d in range(n)]) for c in range(len(T.cands))]
    return int(np.argmax(sc))


def _eval(job):
    name, P, f, dice = job
    T = load(f)
    if P is not None:
        return f, dice, name, episode(T, select(P, T, True, None), dice, make_policy(P, True, None))
    if name.startswith("Simulation pick"):
        n = int(name.split("(")[1].split()[0])
        key = ("sim", n)
        if not hasattr(T, "_pick"):
            T._pick = {}
        if key not in T._pick:
            T._pick[key] = sim_pick(T, n)
        return f, dice, name, episode(T, T._pick[key], dice, planner_policy)
    return f, dice, name, episode(T, 0, dice, RULES[name])


# ------------------------------------------------------------------ training
def train(args):
    import torch
    torch.manual_seed(args.seed)
    rng = np.random.default_rng(args.seed)
    os.makedirs(OUT, exist_ok=True)
    tr = sorted(glob.glob(os.path.join(TASKS, "train", "*.pkl")))
    rng.shuffle(tr)
    val, tr = tr[:args.val], tr[args.val:]
    print(f"{len(tr)} training tasks, {len(val)} validation tasks", flush=True)
    P = init_params(rng)
    P["selb2"] = P["selb2"] * 0
    net = {k_: torch.tensor(v, requires_grad=True) for k_, v in P.items()}
    opt = torch.optim.Adam(net.values(), lr=args.lr)
    pool = mp.Pool(args.workers)
    pool.map(load, tr + val, chunksize=4)            # adds candidate plans to the cache files once

    def to_np():
        return {k_: v.detach().numpy().copy() for k_, v in net.items()}

    def tforward(x, name):
        h = x
        n = sum(1 for key in net if key.startswith(name + "W"))
        for l in range(n):
            h = h @ net[f"{name}W{l}"] + net[f"{name}b{l}"]
            if l < n - 1:
                h = torch.relu(h)
        return h

    vjobs = [(f, 5_000_000 + d) for f in val for d in range(args.val_dice)]
    base_val = np.mean([r[3] for r in pool.map(_eval, [("Joint plan (Exp 13)", None, f, d) for f, d in vjobs])])

    def validate():
        return np.mean([r[3] for r in pool.map(_eval, [("rl", to_np(), f, d) for f, d in vjobs])])

    # 1. behaviour cloning: the executor copies Experiment 13, the selector starts on the CBS plan
    jobs = [(to_np(), f, int(rng.integers(1 << 30)), True, False) for f in rng.choice(tr, args.bc_episodes)]
    X, M, A = [], [], []
    for _, _, _, _, rec, _ in pool.imap_unordered(_rollout, jobs):
        for f_, m_, a_, ready in rec:
            X.append(f_); M.append(m_); A.append(planner_policy(f_, m_, ready))
    X, M, A = map(lambda z: torch.tensor(np.array(z)), (X, M, A))
    SF = [torch.tensor(load(f).pf) for f in tr]
    print(f"behaviour cloning on {len(X)} decisions", flush=True)
    for ep in range(args.bc_epochs):
        perm = torch.randperm(len(X))
        for s0 in range(0, len(X), 256):
            b_ = perm[s0:s0 + 256]
            z = tforward(X[b_], "pi").masked_fill(~M[b_], -1e9)
            loss = torch.nn.functional.cross_entropy(z, A[b_], label_smoothing=args.smooth)
            # selector: prefer the CBS plan (index 0)
            idx = rng.choice(len(SF), 32)
            ls = sum(torch.nn.functional.cross_entropy(tforward(SF[j], "sel")[:, 0][None], torch.tensor([0]),
                                                       label_smoothing=args.sel_smooth) for j in idx) / 32
            opt.zero_grad(); (loss + ls).backward(); opt.step()
    with torch.no_grad():
        acc = (tforward(X, "pi").masked_fill(~M, -1e9).argmax(1) == A).float().mean().item()
        sacc = np.mean([int(tforward(sf, "sel")[:, 0].argmax()) == 0 for sf in SF])
        pc = np.mean([torch.softmax(tforward(sf, "sel")[:, 0], 0)[0].item() for sf in SF])
    print(f"  selector puts {pc:.0%} probability on the CBS plan", flush=True)
    with torch.no_grad():
        pass
    v0 = validate()
    print(f"  copies the planner on {acc:.1%} of decisions, picks the CBS plan on {sacc:.1%} of tasks; "
          f"validation {v0:.3f} (planner {base_val:.3f})", flush=True)
    best, best_P, hist = v0, to_np(), [(0, v0)]
    for g in opt.param_groups:
        g["lr"] = args.lr_ppo

    # 2. PPO; advantage = outcome - planner's outcome on the same chip and dice
    t0 = time.time()
    for it in range(1, args.iters + 1):
        Pn = to_np()
        jobs = [(Pn, f, int(rng.integers(1 << 30)), False, True) for f in rng.choice(tr, args.episodes)]
        X, M, A, ADV, R, SX, SA, SADV = [], [], [], [], [], [], [], []
        wins = []
        for f, _, ok, base, rec, c in pool.imap_unordered(_rollout, jobs):
            wins.append(ok - base)
            for f_, m_, a_, _ in rec:
                X.append(f_); M.append(m_); A.append(a_); ADV.append(ok - base); R.append(ok)
            if len(load(f).cands) > 1:
                SX.append(load(f).pf); SA.append(c); SADV.append(ok - base)
        X, M, A = torch.tensor(np.array(X)), torch.tensor(np.array(M)), torch.tensor(np.array(A))
        ADV, R = torch.tensor(ADV, dtype=torch.float32), torch.tensor(R, dtype=torch.float32)
        SXt = [torch.tensor(x) for x in SX]
        with torch.no_grad():
            lp_old = torch.log_softmax(tforward(X, "pi").masked_fill(~M, -1e9), 1).gather(1, A[:, None])[:, 0] if len(X) else None
            slp_old = torch.stack([torch.log_softmax(tforward(x, "sel")[:, 0], 0)[a] for x, a in zip(SXt, SA)])
        sadv = torch.tensor(SADV, dtype=torch.float32)
        for _ in range(args.epochs):
            loss = 0.0
            if len(X):
                logits = tforward(X, "pi").masked_fill(~M, -1e9)
                logp = torch.log_softmax(logits, 1)
                ratio = torch.exp(logp.gather(1, A[:, None])[:, 0] - lp_old)
                pg = -torch.min(ratio * ADV, torch.clamp(ratio, 0.8, 1.2) * ADV).mean()
                ent = -(torch.softmax(logits, 1) * logp.clamp(min=-30)).sum(1).mean()
                loss = pg - args.ent * ent
            slp = torch.stack([torch.log_softmax(tforward(x, "sel")[:, 0], 0)[a] for x, a in zip(SXt, SA)])
            sr = torch.exp(slp - slp_old)
            loss = loss - torch.min(sr * sadv, torch.clamp(sr, 0.8, 1.2) * sadv).mean()
            opt.zero_grad(); loss.backward(); opt.step()
        if it % args.eval_every == 0 or it == args.iters:
            v = validate()
            hist.append((it, v))
            tag = ""
            if v > best:
                best, best_P, tag = v, to_np(), "  (best so far)"
            print(f"iter {it:4d}  {len(X):5d} decisions  train win vs planner {np.mean(wins):+.3f}  "
                  f"validation {v:.3f} (planner {base_val:.3f}){tag}  {(time.time() - t0) / 60:5.1f} min", flush=True)
    pickle.dump({"params": best_P, "val": best, "planner_val": base_val, "history": hist, "args": vars(args)},
                open(os.path.join(OUT, f"policy_seed{args.seed}.pkl"), "wb"))
    print(f"kept the weights with validation {best:.3f} (planner {base_val:.3f})", flush=True)


# ------------------------------------------------------------------ learned plan critic
def _all_cands(job):
    f, dice = job
    T = load(f)
    return os.path.basename(f), np.array([[episode(T, c, d, planner_policy) for d in dice]
                                          for c in range(len(T.cands))], np.float32)


def collect(args):
    if os.path.exists(os.path.join(OUT, "experience.pkl")) and not args.force:
        print("simulated experience already collected, skipping", flush=True)
        return
    """Simulated experience for the critic: every candidate plan of every training task,
    run with `train_dice` different dice (none of them used for validation or test)."""
    os.makedirs(OUT, exist_ok=True)
    files = sorted(glob.glob(os.path.join(TASKS, "train", "*.pkl")))
    dice = list(range(9_100_000, 9_100_000 + args.train_dice))
    with mp.Pool(args.workers) as pool:
        res = pool.map(_all_cands, [(f, dice) for f in files], chunksize=4)
    out = {name: r for name, r in res}
    pickle.dump(out, open(os.path.join(OUT, "experience.pkl"), "wb"))
    print(f"{len(out)} tasks, {sum(r.size for r in out.values())} simulated runs", flush=True)


def train_critic(args):
    if os.path.exists(os.path.join(OUT, f"critic_seed{args.seed}.pkl")) and not args.force:
        print(f"critic seed {args.seed} already trained, skipping", flush=True)
        return
    """Fit Q(plan) = chance that every droplet arrives on time when this joint plan is
    run, from the simulated runs (Monte-Carlo value learning). Early stopping on 15% of
    the training tasks; at run time the controller picks the plan with the highest Q."""
    import torch
    torch.manual_seed(args.seed)
    rng = np.random.default_rng(args.seed)
    exp = pickle.load(open(os.path.join(OUT, "experience.pkl"), "rb"))
    names = sorted(n for n, r in exp.items() if r.ndim == 2 and r.size)      # tasks with at least one plan
    rng.shuffle(names)
    nv = int(0.15 * len(names))
    val, tr = names[:nv], names[nv:]
    pf = {n: load(os.path.join(TASKS, "train", n)).pf for n in names}

    def stack(ns):
        return (torch.tensor(np.concatenate([pf[n] for n in ns])),
                torch.tensor(np.concatenate([exp[n].mean(1) for n in ns])))
    X, Y = stack(tr)
    P = init_params(rng)
    net = {k_: torch.tensor(v, requires_grad=True) for k_, v in P.items() if k_.startswith("sel")}
    opt = torch.optim.Adam(net.values(), lr=1e-3, weight_decay=1e-4)

    def q(x):
        h = x
        for l in range(3):
            h = h @ net[f"selW{l}"] + net[f"selb{l}"]
            if l < 2:
                h = torch.relu(h)
        return h[:, 0]

    def val_score():
        with torch.no_grad():
            return np.mean([exp[n].mean(1)[int(q(torch.tensor(pf[n])).argmax())] for n in val])
    cbs_val = np.mean([exp[n].mean(1)[0] for n in val])
    best, best_P = -1, None
    for ep in range(1, args.iters + 1):
        perm = torch.randperm(len(X))
        for s0 in range(0, len(X), 256):
            b_ = perm[s0:s0 + 256]
            loss = ((q(X[b_]) - Y[b_]) ** 2).mean()
            opt.zero_grad(); loss.backward(); opt.step()
        if ep % 10 == 0:
            v = val_score()
            if v > best:
                best, best_P = v, {k_: t.detach().numpy().copy() for k_, t in net.items()}
            if ep % 50 == 0:
                print(f"epoch {ep:4d}  loss {loss.item():.4f}  validation {v:.3f} (CBS plan {cbs_val:.3f}, best {best:.3f})", flush=True)
    pickle.dump({"params": best_P, "val": best, "cbs_val": cbs_val, "args": vars(args)},
                open(os.path.join(OUT, f"critic_seed{args.seed}.pkl"), "wb"))
    print(f"kept validation {best:.3f} vs CBS plan {cbs_val:.3f}", flush=True)


def _test_task(job):
    f, critics, dice, sims = job
    T = load(f)
    t0 = time.time()
    outs = np.array([[episode(T, c, d, planner_policy) for d in dice] for c in range(max(1, len(T.cands)))])
    row = {"task": os.path.basename(f), "blockage": T.b, "n_cands": len(T.cands)}
    row["Joint plan (Exp 13)"] = float(outs[0].mean())
    for n in sims:
        t1 = time.time()
        c = sim_pick(T, n)
        row[f"Simulation pick ({n} runs per plan)"] = float(outs[c].mean())
        row[f"sim{n}_ms"] = 1000 * (time.time() - t1)
    for name, P in critics:
        t1 = time.time()
        c = select(P, T, True, None)
        row[name] = float(outs[c].mean())
        row["critic_ms"] = 1000 * (time.time() - t1)
    row["Best plan for these dice (bound)"] = float(outs.mean(1).max())
    return row


def test(args):
    os.makedirs(OUT, exist_ok=True)
    files = sorted(glob.glob(os.path.join(TASKS, "test", "*.pkl")))
    critics = [("Learned plan critic, seed " + fn.split("seed")[-1][:-4], pickle.load(open(fn, "rb"))["params"])
               for fn in sorted(glob.glob(os.path.join(OUT, "critic_seed*.pkl")))]
    dice = list(range(6_000_000, 6_000_000 + args.dice))
    with mp.Pool(args.workers) as pool:
        rows = pool.map(_test_task, [(f, critics, dice, (10, 40)) for f in files], chunksize=2)
    with open(os.path.join(OUT, "test_results.jsonl"), "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    print(f"tested {len(rows)} tasks", flush=True)
    summary(args)


def summary(args):
    rows = [json.loads(l) for l in open(os.path.join(OUT, "test_results.jsonl"))]
    methods = [k_ for k_ in rows[0] if k_ not in ("task", "blockage", "n_cands") and not k_.endswith("_ms")]
    crit = [m for m in methods if m.startswith("Learned")]
    for r in rows:
        r["Learned plan critic (mean of seeds)"] = float(np.mean([r[m] for m in crit])) if crit else float("nan")
    methods = [m for m in methods if not m.startswith("Learned")] + (["Learned plan critic (mean of seeds)"] + crit if crit else [])
    rng = np.random.default_rng(0)
    lines, table = [], []
    for b in sorted({r["blockage"] for r in rows}) + ["all"]:
        R = [r for r in rows if b == "all" or r["blockage"] == b]
        base = np.array([r["Joint plan (Exp 13)"] for r in R])
        for m in methods:
            x = np.array([r[m] for r in R])
            d = x - base
            idx = rng.integers(0, len(d), (5000, len(d)))
            lo, hi = np.percentile(d[idx].mean(1), [2.5, 97.5])
            table.append({"blockage": b, "method": m, "tasks": len(R), "on_time": round(100 * x.mean(), 1),
                          "vs_exp13_pts": round(100 * d.mean(), 1), "ci_lo": round(100 * lo, 1), "ci_hi": round(100 * hi, 1)})
            lines.append(f"{str(b):>4} {m:<42} {100 * x.mean():5.1f}%  {100 * d.mean():+5.1f} pts (95% CI {100 * lo:+.1f} to {100 * hi:+.1f})")
    ms = {k_: np.mean([r[k_] for r in rows if k_ in r]) for k_ in rows[0] if k_.endswith("_ms")}
    lines.append("decision time per task (ms): " + ", ".join(f"{k_} {v:.1f}" for k_, v in ms.items()))
    print("\n".join(lines))
    with open(os.path.join(OUT, "summary.csv"), "w", newline="") as fh:
        import csv
        w = csv.DictWriter(fh, fieldnames=table[0].keys()); w.writeheader(); w.writerows(table)
    open(os.path.join(OUT, "summary.txt"), "w").write("\n".join(lines) + "\n")
    plot(rows, crit, ms)


def plot(rows, crit, ms):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    levels = sorted({r["blockage"] for r in rows})
    series = [("Joint plan (Exp 13)", "Joint plan (Exp 13)", "#257de0"),
              ("Simulation pick (40 runs per plan)", f"Simulation pick, 40 runs/plan ({ms.get('sim40_ms', 0):.0f} ms)", "#00b894"),
              ("Learned plan critic (mean of seeds)", f"Learned plan critic, 3 seeds ({ms.get('critic_ms', 0):.1f} ms)", "#f47230")]
    fig, ax = plt.subplots(figsize=(8.5, 4.4))
    w = 0.26
    for j, (key, label, col) in enumerate(series):
        x = np.arange(len(levels)) + (j - 1) * w
        v = [100 * np.mean([r[key] for r in rows if r["blockage"] == b]) for b in levels]
        bars = ax.bar(x, v, w - 0.02, color=col, label=label, zorder=2)
        ax.bar_label(bars, fmt="%.1f", fontsize=8, padding=-13, color="#ffffff", fontweight="bold")
        if key.startswith("Learned") and crit:
            per = [[100 * np.mean([r[m] for r in rows if r["blockage"] == b]) for m in crit] for b in levels]
            ax.errorbar(x, v, yerr=[np.array(v) - np.min(per, 1), np.max(per, 1) - np.array(v)],
                        fmt="none", ecolor="#333333", elinewidth=1, capsize=3, zorder=3)
    bound = [100 * np.mean([r["Best plan for these dice (bound)"] for r in rows if r["blockage"] == b]) for b in levels]
    for i, bv in enumerate(bound):
        ax.hlines(bv, i - 1.5 * w, i + 1.5 * w, colors="#333333", linestyles="dashed", linewidth=1, zorder=4,
                  label="Best candidate plan in hindsight (bound)" if i == 0 else None)
    ax.set_xticks(np.arange(len(levels)), [f"{100 * b:.0f}% blocked" for b in levels])
    ax.set_ylabel(f"Tasks with all {K} droplets on time (%)")
    ax.set_ylim(0, 105)
    ax.grid(axis="y", color="#e5e5e5", zorder=0)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(fontsize=8, frameon=False, loc="upper right")
    n_lv = len(rows) // max(1, len(levels))
    src = "Exp 13 tasks" if (K, SIZE) == (3, 30) else "new test tasks"
    ax.set_title(f"{K} droplets, {SIZE}x{SIZE} chip, {src} (about {n_lv} per level): picking the joint plan", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "rl_multi.png"), dpi=200)
    plt.close(fig)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=["tasks", "collect", "critic", "ppo", "test", "summary"])
    p.add_argument("--set", default="train")
    p.add_argument("--droplets", type=int, default=3)
    p.add_argument("--force", action="store_true", help="redo a step that already has results")
    p.add_argument("--size", type=int, default=30)
    p.add_argument("--first", type=int, default=0)
    p.add_argument("--n", type=int, default=100)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--workers", type=int, default=max(1, mp.cpu_count() - 1))
    p.add_argument("--iters", type=int, default=300)
    p.add_argument("--episodes", type=int, default=96)
    p.add_argument("--epochs", type=int, default=4)
    p.add_argument("--lr", type=float, default=1e-3)
    p.add_argument("--lr_ppo", type=float, default=3e-4)
    p.add_argument("--ent", type=float, default=0.01)
    p.add_argument("--smooth", type=float, default=0.15, help="label smoothing of the executor warm start (keeps exploring)")
    p.add_argument("--sel_smooth", type=float, default=0.6, help="label smoothing of the plan-selector warm start")
    p.add_argument("--bc_episodes", type=int, default=400)
    p.add_argument("--bc_epochs", type=int, default=30)
    p.add_argument("--val", type=int, default=90)
    p.add_argument("--val_dice", type=int, default=4)
    p.add_argument("--eval_every", type=int, default=10)
    p.add_argument("--dice", type=int, default=5)
    p.add_argument("--train_dice", type=int, default=32)
    a = p.parse_args()
    configure(a.droplets, a.size)
    if a.cmd == "tasks":
        build(a.set, range(a.first, a.first + a.n), a.workers)
    elif a.cmd == "collect":
        collect(a)
    elif a.cmd == "critic":
        train_critic(a)
    elif a.cmd == "ppo":
        train(a)
    elif a.cmd == "summary":
        summary(a)
    elif a.cmd == "test":
        test(a)
