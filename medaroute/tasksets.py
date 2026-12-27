"""
Frozen, versioned benchmark task sets (backlog Q1), v1.0.

A task set is one (track, setting): a list of tasks, each a chip plus droplet starts and goals.
The task files hold the SEEDS, the starts and goals and the least time per task, plus a SHA-256
fingerprint of the full chip arrays (health, blocked) the generator makes from those seeds. The
chip arrays themselves are not stored (worn chips are float maps: 300 tasks x 900 cells x 9
levels x 3 sub-tracks would be ~60 MB); `load(..., chips=True)` regenerates them and refuses to
return them if the fingerprint differs, so any change in the generator code is caught.

Generators are the ones of the experiments whose numbers the benchmark reproduces:
  B  (blockage sweep)       Exp 6:  BlockageEnv(b, mode, worn), reset(seed = 100000 * li + j),
                                    30x30, plus soft12 = Exp 6's 12x12 soft setting (Exp 7's PPO tasks)
                                    tasks without a start (pos None) are skipped, as in Exp 6
  R  (reshaping, blockage)  Exp 9:  make_chip(b, seed = 900000 + 10000 * li + i), and the least
                                    steps of a reshaping droplet from Exp 9's planner (both copied
                                    below: Exp 9 runs its sweep on import); -1 = goal unreachable
  M  (multi-droplet)        Exp 12/13: seed = 7000000 + 100000 k + 1000 * round(100 b) + i
  D  (hidden defects)       Exp 18: per chip c: sites and job list from seed 10000 + c, chip from
                                    20000 + c, move dice 30000 + c, router 40000 + c
  S  (sensing cost)         Exp 17: the same sites / job lists as D; chip TrueChip(seed 20000 + c)
                                    with the pcb or sim wear parameters
  ML (multi-droplet, large) Exp 20 test tasks: k4 on 30x30 and k3 on 40x40, b = 0.2-0.4, i = 0-99;
                                    seed as M (+ 10000000 * size when size != 30); chips where the
                                    droplets cannot be placed are skipped, as in Exp 20
  LG (Liang meda-env)       Exp 21: make_env(30, 60, n, degrade, seed = chip), task_list(env, 2000,
                                    chip), chips 0-4; needs data/liang_meda_env/meda.py
  L  (lifetime wear)        Exp 11: sites from Exp 11's own make_ports (seed 10000 + c, sep 8),
                                    chip WearingChip(seed 20000 + c), chips 2-11
Sequence tracks (D, S, L) store the least time of every job on a FRESH chip twice: T_r3 with the
volume-12 library of max aspect ratio 3 (the Exp 11 / 17 / 18 deadline) and T_r2 with Elfar's 2:1
library (3x4, 4x3 only), the v1.0 deadline (Exp 26: the deadline moves with the library).
Index: benchmark/tasks/v1.0/manifest.json (one entry per file, with its own SHA-256).

    from medaroute import tasksets
    ts = tasksets.load("B", "soft_b0.30")             # checks the file checksum
    ts = tasksets.load("B", "soft_b0.30", chips=True) # + regenerates and checks the chips
"""
from __future__ import annotations

import hashlib
import json
import math
import os

import numpy as np

VERSION = "1.0"
HERE = os.path.dirname(os.path.abspath(__file__))
def _root():
    """The task sets: $MEDABENCH_TASKS, else the repository copy (benchmark/tasks/v1.0), else the copy
    installed with the package (module medabench_tasks)."""
    if os.environ.get("MEDABENCH_TASKS"):
        return os.environ["MEDABENCH_TASKS"]
    repo = os.path.join(HERE, "..", "benchmark", "tasks", "v" + VERSION)
    if os.path.isfile(os.path.join(repo, "manifest.json")):
        return repo
    try:
        import medabench_tasks
        return os.path.join(os.path.dirname(medabench_tasks.__file__), "v" + VERSION)
    except ImportError:
        return repo


ROOT = _root()
LEVELS_B = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
LEVELS_M = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8)
LEVELS_R = {"soft": LEVELS_B, "hard": (0.02, 0.04, 0.06, 0.08, 0.1, 0.12, 0.15, 0.2)}   # Exp 9's levels
B_SUB = {"soft": ("soft", False), "soft_worn": ("soft", True), "hard_worn": ("hard", True),
         "soft12": ("soft", False)}
B_SIZE = {"soft12": 12}        # Exp 6's 12x12 setting, the chip size the PPO agents of Exp 7 learned on


def _sha(*arrays):
    h = hashlib.sha256()
    for a in arrays:
        a = np.ascontiguousarray(a)
        h.update(str(a.dtype).encode() + str(a.shape).encode())
        h.update(a.tobytes())
    return h.hexdigest()


def _sha_rounded(*arrays, decimals=9):
    """Fingerprint of the arrays with floats rounded to `decimals` places. Raw float bytes can differ in
    the last bit between platforms (a C pow() in numpy differs between libm builds), which makes the exact
    fingerprint fail on some machines although the chips are the same (Experiment 51); rounded values agree."""
    out = []
    for a in arrays:
        a = np.asarray(a)
        out.append(np.round(a, decimals) if np.issubdtype(a.dtype, np.floating) else a)
    return _sha(*out)


def _file_sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ------------------------------------------------------------------ track B (Exp 6)
def _b_env(b, sub, size=None, cls=None, **kw):
    from .blockage import BlockageEnv
    size = size or B_SIZE.get(sub, 30)
    mode, worn = B_SUB[sub]
    r = 1 if mode == "soft" else 0
    if cls is not None:                        # e.g. HealthPPOEnv for learned agents (same chip and task)
        return cls(b, mode=mode, worn=worn, height=size, width=size, droplet_radius=r,
                   min_task_distance=max(3, size // 6), **kw)
    return BlockageEnv(b, mode, worn, height=size, width=size, droplet_radius=r,
                       observe_health=False, min_task_distance=max(3, size // 6))


def gen_B(sub, li, n=300, size=None):
    """Exp 6 tasks of level index li: yields (seed, env) for the first n chips with a task."""
    b = LEVELS_B[li]
    seed, k = 0, 0
    while k < n:
        env = _b_env(b, sub, size)
        env.reset(seed=100_000 * li + seed, options={"new_chip": True})
        s = 100_000 * li + seed
        seed += 1
        if env.pos is None:
            continue
        k += 1
        yield s, env


def build_B(sub, li, n=300):
    from .routers import astar
    seeds, start, goal, L, H, Bk = [], [], [], [], [], []
    for s, env in gen_B(sub, li, n):
        path = astar(env, env.pos, env.goal)
        seeds.append(s); start.append(env.pos); goal.append(env.goal)
        L.append(-1 if path is None else max(1, len(path)))
        H.append(env.health); Bk.append(env.blocked)
    return dict(seed=np.array(seeds), start=np.array(start), goal=np.array(goal),
                least_steps=np.array(L), blockage=LEVELS_B[li],
                chip_sha=_sha(np.array(H), np.array(Bk)))


def chips_B(sub, li, n=300):
    H, Bk = [], []
    for _, env in gen_B(sub, li, n):
        H.append(env.health); Bk.append(env.blocked)
    return np.array(H), np.array(Bk)


# ------------------------------------------------------------------ track R (Exp 9)
def _r_chip(mode, b, seed, S=30):
    """experiments/exp9_reshaping.py make_chip, with the mode as an argument."""
    rng = np.random.default_rng(seed)
    blocked = rng.random((S, S)) < b
    health = np.where(blocked, 0.0, 1.0)
    if mode == "hard":
        degr = rng.random((S, S)) < 0.5
        decay = np.where(degr, rng.uniform(0.6, 1.0, (S, S)), 1.0)
        health = np.where(blocked, 0.0, decay ** rng.integers(0, 16, (S, S)))
    while True:
        s = tuple(int(v) for v in rng.integers(0, S - 2, 2)); g = tuple(int(v) for v in rng.integers(0, S - 2, 2))
        if max(abs(s[0] - g[0]), abs(s[1] - g[1])) >= 6:
            break
    if mode == "hard":
        for (y, x) in (s, g):
            blocked[y:y + 3, x:x + 3] = False
            health[y:y + 3, x:x + 3] = np.maximum(health[y:y + 3, x:x + 3], 0.5)
    return health, blocked, s, g


R_SHAPES = [(3, 3), (2, 4), (4, 2)]          # Exp 9's shapes (height, width); 0 = the normal droplet


def _r_least_steps(health, blocked, hard, s, g):
    """Exp 9: len(plan(chip, s, g, health_aware=False, reshape=True)), the shortest route of a
    droplet that may reshape (-1 if the goal cannot be reached). Exp 9's Chip and plan, copied."""
    import heapq
    import itertools
    from .env import ACTIONS
    H, W = health.shape
    cb = np.pad(blocked.astype(float), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    ok = {}
    for k, (hh, ww) in enumerate(R_SHAPES):
        box = cb[hh:, ww:] - cb[:-hh, ww:] - cb[hh:, :-ww] + cb[:-hh, :-ww]
        ok[k] = box == 0 if hard else np.ones_like(box, bool)

    def valid(y, x, k):
        P = ok[k]
        return 0 <= y < P.shape[0] and 0 <= x < P.shape[1] and P[y, x]

    def neighbours(st):
        y, x, k = st
        for dy, dx in ACTIONS:
            if valid(y + dy, x + dx, k):
                yield (y + dy, x + dx, k)
        h0, w0 = R_SHAPES[k]
        for k2, (h2, w2) in enumerate(R_SHAPES):
            if k2 == k:
                continue
            for oy in range(min(0, h0 - h2), max(0, h0 - h2) + 1):
                for ox in range(min(0, w0 - w2), max(0, w0 - w2) + 1):
                    if valid(y + oy, x + ox, k2):
                        yield (y + oy, x + ox, k2)

    start, goal = (*s, 0), (*g, 0)
    h = lambda st: max(abs(st[0] - goal[0]), abs(st[1] - goal[1]))
    tie = itertools.count()
    open_, gc, parent, closed = [(h(start), next(tie), start)], {start: 0.0}, {start: None}, set()
    while open_:
        _, _, u = heapq.heappop(open_)
        if u == goal:
            break
        if u in closed:
            continue
        closed.add(u)
        for v in neighbours(u):
            if v in closed:
                continue
            nv = gc[u] + 1.0
            if nv < gc.get(v, np.inf):
                gc[v], parent[v] = nv, u
                heapq.heappush(open_, (nv + h(v), next(tie), v))
    if goal not in parent:
        return -1
    n, st = 0, goal
    while parent[st] is not None:
        n += 1; st = parent[st]
    return max(1, n)


def build_R(mode, li, n=300):
    b = LEVELS_R[mode][li]
    seeds = [900_000 + 10_000 * li + i for i in range(n)]
    out = [_r_chip(mode, b, sd) for sd in seeds]
    L = [_r_least_steps(o[0], o[1], mode == "hard", o[2], o[3]) for o in out]
    return dict(seed=np.array(seeds), start=np.array([o[2] for o in out]), goal=np.array([o[3] for o in out]),
                least_steps=np.array(L), blockage=b, mode=mode, shapes="3x3, 2x4, 4x2 (Exp 9)",
                chip_sha=_sha(np.array([o[0] for o in out]), np.array([o[1] for o in out])))


def chips_R(mode, li, n=300):
    out = [_r_chip(mode, LEVELS_R[mode][li], 900_000 + 10_000 * li + i) for i in range(n)]
    return np.array([o[0] for o in out]), np.array([o[1] for o in out])


# ------------------------------------------------------------------ track M (Exp 12/13)
def _m_chip(k, b, i, size=30):
    from .shapes import ShapeChip, shape_library
    from .multi import sample_task
    shapes = shape_library(12)
    base = shapes.index((3, 4))
    seed = 7_000_000 + 100_000 * k + 1000 * int(round(100 * b)) + i
    rng = np.random.default_rng(seed)
    health = np.where(rng.random((size, size)) < b, 0.0, 1.0)
    chip = ShapeChip(health, shapes)
    S, G = sample_task(rng, k, size, chip, base)
    return seed, health, chip, S, G


def build_ML(k, size, b, n=100):
    """Exp 20 test tasks (experiments/exp20_rl_multi.py _build_one)."""
    from .shapes import ShapeChip, shape_library, plan
    from .multi import sample_task
    shapes = shape_library(12)
    base = shapes.index((3, 4))
    idx, seeds, S_, G_, T_, H = [], [], [], [], [], []
    for i in range(n):
        seed = 7_000_000 + 100_000 * k + 1000 * int(round(100 * b)) + i + (10_000_000 * size if size != 30 else 0)
        rng = np.random.default_rng(seed)
        health = np.where(rng.random((size, size)) < b, 0.0, 1.0)
        chip = ShapeChip(health, shapes)
        try:
            S, G = sample_task(rng, k, size, chip, base)
        except RuntimeError:
            continue
        T = max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(k))
        idx.append(i); seeds.append(seed); S_.append(S); G_.append(G); T_.append(T); H.append(health)
    return dict(task=np.array(idx), seed=np.array(seeds), start=np.array(S_), goal=np.array(G_),
                least_time=np.array(T_), blockage=b, droplets=k, size=size, chip_sha=_sha(np.array(H)))


def chips_ML(size, b, seeds):
    return (np.array([np.where(np.random.default_rng(int(sd)).random((size, size)) < b, 0.0, 1.0) for sd in seeds]),)


# ------------------------------------------------------------------ track LG (Exp 21, Liang meda-env)
def _lg_env(n, deg, chip):
    from .liang_env import make_env
    return make_env(30, 60, n, deg, seed=chip)


def build_LG(n, deg, chips=range(5), games=2000):
    from .liang_env import task_list
    S_, G_, H = [], [], []
    for c in chips:
        env = _lg_env(n, deg, c)
        tasks = task_list(env, games, c)
        S_.append([t[0] for t in tasks]); G_.append([t[1] for t in tasks])
        H.append(np.stack([np.asarray(env.m_degrade, float), np.asarray(env.m_health, float)]))
    return dict(chip=np.array(list(chips)), start=np.array(S_), goal=np.array(G_), droplets=n, degrade=deg,
                width=30, length=60, liang_commit="e0ba12a5ae85ea98d5a4dee9d21bb9c51510a675",
                chip_sha=_sha(np.array(H)))


def chips_LG(n, deg, chips):
    out = []
    for c in chips:
        env = _lg_env(n, deg, int(c))
        out.append(np.stack([np.asarray(env.m_degrade, float), np.asarray(env.m_health, float)]))
    return (np.array(out),)


def build_M(k, b, n=200):
    from .shapes import plan
    seeds, S_, G_, T_, H = [], [], [], [], []
    for i in range(n):
        seed, health, chip, S, G = _m_chip(k, b, i)
        T = max(sum(d for _, d, _ in plan(chip, S[j], G[j], "time", True)) for j in range(k))
        seeds.append(seed); S_.append(S); G_.append(G); T_.append(T); H.append(health)
    return dict(seed=np.array(seeds), start=np.array(S_), goal=np.array(G_), least_time=np.array(T_),
                blockage=b, droplets=k, chip_sha=_sha(np.array(H)))


def chips_M(k, b, n=200):
    return (np.array([_m_chip(k, b, i)[1] for i in range(n)]),)


# ------------------------------------------------------------------ track D (Exp 18)
def _d_sites(c, size=30, n_ports=6, tasks=1000):
    from .shapes import shape_library
    shapes = shape_library(12)
    hh, ww = shapes[shapes.index((3, 4))]
    rng = np.random.default_rng(10_000 + c)
    sep = max(8, size // 4)
    ports = []
    for _ in range(100_000):
        q = (int(rng.integers(0, size - hh + 1)), int(rng.integers(0, size - ww + 1)))
        if all(max(abs(q[0] - r[0]), abs(q[1] - r[1])) >= sep for r in ports):
            ports.append(q)
            if len(ports) == n_ports:
                break
    jobs = [tuple(int(v) for v in rng.choice(len(ports), 2, replace=False)) for _ in range(tasks)]
    return ports, jobs


def _seq_T(sites, jobs, size=30):
    """Least time of every job on a fresh chip, with the ratio-3 and the ratio-2 volume-12 library."""
    from .shapes import shape_library
    from .sensing import graph
    ones = np.ones((size, size))
    out = {}
    for tag, ratio in (("T_r3", 3.0), ("T_r2", 2.0)):
        shapes = shape_library(12, max_aspect=ratio)
        base, G, memo = shapes.index((3, 4)), graph(size, shapes), {}
        T = []
        for i, j in jobs:
            if (i, j) not in memo:
                memo[(i, j)] = sum(d for _, d, _ in G.plan(ones, (*sites[i], base), (*sites[j], base), "time", True))
            T.append(memo[(i, j)])
        out[tag] = T
    return out


def build_D(hidden, cluster, chips=range(10), tasks=1000, size=30):
    from .hidden_faults import HiddenChip
    P, J, Hd, T2, T3 = [], [], [], [], []
    for c in chips:
        ports, jobs = _d_sites(c, size, tasks=tasks)
        chip = HiddenChip(size, np.random.default_rng(20_000 + c), hidden=hidden, cluster=cluster,
                          fault_rate=5e-5)
        T = _seq_T(ports, jobs, size)
        P.append(ports); J.append(jobs); Hd.append(chip.hidden); T2.append(T["T_r2"]); T3.append(T["T_r3"])
    return dict(chip=np.array(list(chips)), sites=np.array(P), jobs=np.array(J), T_r2=np.array(T2),
                T_r3=np.array(T3), hidden=hidden, cluster=cluster, fault_rate=5e-5, chip_sha=_sha(np.array(Hd)))


# ------------------------------------------------------------------ track S (Exp 17)
TAUC = {"pcb": ((0.5, 0.7), (500.0, 800.0)), "sim": ((0.5, 0.9), (200.0, 500.0))}


def _s_chip(params, c, size=30):
    from .sensing import TrueChip
    return TrueChip(size, np.random.default_rng(20_000 + c), 5e-5, 1.0, *TAUC[params])


def build_S(params, chips=range(20), tasks=1500, size=30):
    P, J, T2, T3, arr = [], [], [], [], []
    for c in chips:
        ports, jobs = _d_sites(c, size, tasks=tasks)
        ch = _s_chip(params, c, size)
        T = _seq_T(ports, jobs, size)
        P.append(ports); J.append(jobs); T2.append(T["T_r2"]); T3.append(T["T_r3"])
        arr.append(np.stack([ch.lam, ch.fault_at, ch.a]))
    return dict(chip=np.array(list(chips)), sites=np.array(P), jobs=np.array(J), T_r2=np.array(T2),
                T_r3=np.array(T3), params=params, tau=list(TAUC[params][0]), c=list(TAUC[params][1]),
                fault_rate=5e-5, omega=1.0, bits=2, chip_sha=_sha(np.array(arr)))


def chips_S(params, chips):
    return (np.array([np.stack([ch.lam, ch.fault_at, ch.a]) for ch in (_s_chip(params, int(c)) for c in chips)]),)


# ------------------------------------------------------------------ track L (Exp 11)
def _l_sites(c, size=30, tasks=1500):
    """experiments/exp11_lifetime_wear.py: make_ports (sep 8) and the job order."""
    rng = np.random.default_rng(10_000 + c)
    ports = []
    while len(ports) < 6:
        q = (int(rng.integers(0, size - 3 + 1)), int(rng.integers(0, size - 4 + 1)))
        if all(max(abs(q[0] - r[0]), abs(q[1] - r[1])) >= 8 for r in ports):
            ports.append(q)
    jobs = [tuple(int(v) for v in rng.choice(len(ports), 2, replace=False)) for _ in range(tasks)]
    return ports, jobs


def _l_chip(model, c, size=30):
    """experiments/exp11_lifetime_wear.py WearingChip: decay factors (+ Elfar tau, c)."""
    from .shapes import elfar_degradation
    rng = np.random.default_rng(20_000 + c)
    decay = np.where(rng.random((size, size)) < 0.5, rng.uniform(0.6, 1.0, (size, size)), 1.0)
    if model == "elfar":
        tau, cc = elfar_degradation(rng, size, size)
        return np.stack([decay, tau, cc])
    return decay[None]


def build_L(model, chips=range(2, 12), tasks=1500, size=30):
    P, J, T2, T3 = [], [], [], []
    for c in chips:
        ports, jobs = _l_sites(c, size, tasks)
        T = _seq_T(ports, jobs, size)
        P.append(ports); J.append(jobs); T2.append(T["T_r2"]); T3.append(T["T_r3"])
    return dict(chip=np.array(list(chips)), sites=np.array(P), jobs=np.array(J), T_r2=np.array(T2),
                T_r3=np.array(T3), model=model,
                chip_sha=_sha(np.array([_l_chip(model, c, size) for c in chips])))


def chips_L(model, chips):
    return (np.array([_l_chip(model, int(c)) for c in chips]),)


# ------------------------------------------------------------------ registry, save, load
def settings():
    """Every (track, setting name, builder kwargs) of v1.0."""
    out = []
    for sub in B_SUB:
        for li, b in enumerate(LEVELS_B):
            out.append(("B", f"{sub}_b{b:.2f}", dict(sub=sub, li=li)))
    for mode in ("soft", "hard"):
        for li, b in enumerate(LEVELS_R[mode]):
            out.append(("R", f"{mode}_b{b:.2f}", dict(mode=mode, li=li)))
    for k in (2, 3):
        for b in LEVELS_M:
            out.append(("M", f"k{k}_b{b:.2f}", dict(k=k, b=b)))
    for h, cl in ((0.05, 1), (0.05, 2)):
        out.append(("D", f"h{h:.2f}_c{cl}", dict(hidden=h, cluster=cl)))
    for k, size in ((4, 30), (3, 40)):
        for b in (0.2, 0.3, 0.4):
            out.append(("ML", f"k{k}_s{size}_b{b:.2f}", dict(k=k, size=size, b=b)))
    for n in (2, 3, 4):
        for deg in (0.0, 0.5, 1.0):
            out.append(("LG", f"n{n}_d{deg:.1f}", dict(n=n, deg=deg)))
    for prm in ("pcb", "sim"):
        out.append(("S", prm, dict(params=prm)))
    for model in ("simple", "elfar"):
        out.append(("L", model, dict(model=model)))
    return out


BUILD = {"B": build_B, "R": build_R, "M": build_M, "ML": build_ML, "LG": build_LG, "D": build_D,
         "S": build_S, "L": build_L}


def path_of(track, name):
    return os.path.join(ROOT, track, name + ".npz")


def save(track, name, d):
    p = path_of(track, name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    meta = {k: v for k, v in d.items() if not isinstance(v, np.ndarray)}
    arrays = {k: v for k, v in d.items() if isinstance(v, np.ndarray)}
    np.savez_compressed(p, meta=np.array(json.dumps(meta, sort_keys=True)), **arrays)
    return p


def manifest():
    with open(os.path.join(ROOT, "manifest.json")) as f:
        return json.load(f)


def regenerate_chips(track, name, d):
    """The chip arrays of a task set, regenerated from its seeds (d = the loaded file)."""
    kw = next(kw for t, n, kw in settings() if t == track and n == name)
    if track == "B":
        arr = chips_B(kw["sub"], kw["li"], len(d["seed"]))
    elif track == "R":
        arr = chips_R(kw["mode"], kw["li"], len(d["seed"]))
    elif track == "M":
        arr = chips_M(kw["k"], kw["b"], len(d["seed"]))
    elif track == "ML":
        arr = chips_ML(d["size"], d["blockage"], d["seed"])
    elif track == "LG":
        arr = chips_LG(d["droplets"], d["degrade"], d["chip"])
    elif track == "S":
        arr = chips_S(d["params"], d["chip"])
    elif track == "L":
        arr = chips_L(d["model"], d["chip"])
    else:
        from .hidden_faults import HiddenChip
        arr = (np.array([HiddenChip(30, np.random.default_rng(20_000 + int(c)), hidden=d["hidden"],
                                    cluster=d["cluster"], fault_rate=d["fault_rate"]).hidden
                         for c in d["chip"]]),)
    return arr


def load(track, name, chips=False):
    """The task set as a dict; checks the file against the manifest and, with chips=True,
    regenerates the chip arrays and checks them against the stored fingerprint."""
    p = path_of(track, name)
    entry = manifest()["files"][f"{track}/{name}"]
    if _file_sha(p) != entry["sha256"]:
        raise ValueError(f"{track}/{name}: file checksum differs from the manifest")
    z = np.load(p)
    d = {k: z[k] for k in z.files if k != "meta"}
    d.update(json.loads(str(z["meta"])))
    if chips:
        arr = regenerate_chips(track, name, d)
        if _sha(*arr) != d["chip_sha"] and _sha_rounded(*arr) != entry.get("chip_sha256_r9"):
            raise ValueError(f"{track}/{name}: regenerated chips differ from v{VERSION}")
        d["chips"] = arr
    return d
