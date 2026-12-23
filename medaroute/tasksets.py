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
                                    tasks without a start (pos None) are skipped, as in Exp 6
  R  (reshaping, blockage)  Exp 9:  make_chip(b, seed = 900000 + 10000 * li + i) (copied below,
                                    Exp 9 runs its sweep on import); no least time stored yet
  M  (multi-droplet)        Exp 12/13: seed = 7000000 + 100000 k + 1000 * round(100 b) + i
  D  (hidden defects)       Exp 18: per chip c: sites and job list from seed 10000 + c, chip from
                                    20000 + c, move dice 30000 + c, router 40000 + c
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
ROOT = os.path.join(HERE, "..", "benchmark", "tasks", "v" + VERSION)
LEVELS_B = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9)
LEVELS_M = (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8)
B_SUB = {"soft": ("soft", False), "soft_worn": ("soft", True), "hard_worn": ("hard", True)}


def _sha(*arrays):
    h = hashlib.sha256()
    for a in arrays:
        a = np.ascontiguousarray(a)
        h.update(str(a.dtype).encode() + str(a.shape).encode())
        h.update(a.tobytes())
    return h.hexdigest()


def _file_sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ------------------------------------------------------------------ track B (Exp 6)
def _b_env(b, sub, size=30):
    from .blockage import BlockageEnv
    mode, worn = B_SUB[sub]
    r = 1 if mode == "soft" else 0
    return BlockageEnv(b, mode, worn, height=size, width=size, droplet_radius=r,
                       observe_health=False, min_task_distance=max(3, size // 6))


def gen_B(sub, li, n=300, size=30):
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


def build_R(mode, li, n=300):
    b = LEVELS_B[li]
    seeds = [900_000 + 10_000 * li + i for i in range(n)]
    out = [_r_chip(mode, b, sd) for sd in seeds]
    return dict(seed=np.array(seeds), start=np.array([o[2] for o in out]), goal=np.array([o[3] for o in out]),
                blockage=b, mode=mode, shapes="3x3, 2x4, 4x2 (Exp 9)",
                chip_sha=_sha(np.array([o[0] for o in out]), np.array([o[1] for o in out])))


def chips_R(mode, li, n=300):
    out = [_r_chip(mode, LEVELS_B[li], 900_000 + 10_000 * li + i) for i in range(n)]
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


def build_D(hidden, cluster, chips=range(10), tasks=1000, size=30):
    from .hidden_faults import HiddenChip
    P, J, Hd = [], [], []
    for c in chips:
        ports, jobs = _d_sites(c, size, tasks=tasks)
        chip = HiddenChip(size, np.random.default_rng(20_000 + c), hidden=hidden, cluster=cluster,
                          fault_rate=5e-5)
        P.append(ports); J.append(jobs); Hd.append(chip.hidden)
    return dict(chip=np.array(list(chips)), sites=np.array(P), jobs=np.array(J), hidden=hidden,
                cluster=cluster, fault_rate=5e-5, chip_sha=_sha(np.array(Hd)))


# ------------------------------------------------------------------ registry, save, load
def settings():
    """Every (track, setting name, builder kwargs) of v1.0."""
    out = []
    for sub in B_SUB:
        for li, b in enumerate(LEVELS_B):
            out.append(("B", f"{sub}_b{b:.2f}", dict(sub=sub, li=li)))
    for mode in ("soft", "hard"):
        for li, b in enumerate(LEVELS_B):
            out.append(("R", f"{mode}_b{b:.2f}", dict(mode=mode, li=li)))
    for k in (2, 3):
        for b in LEVELS_M:
            out.append(("M", f"k{k}_b{b:.2f}", dict(k=k, b=b)))
    for h, cl in ((0.05, 1), (0.05, 2)):
        out.append(("D", f"h{h:.2f}_c{cl}", dict(hidden=h, cluster=cl)))
    return out


BUILD = {"B": build_B, "R": build_R, "M": build_M, "D": build_D}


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
        kw = next(kw for t, n, kw in settings() if t == track and n == name)
        if track == "B":
            arr = chips_B(kw["sub"], kw["li"], len(d["seed"]))
        elif track == "R":
            arr = chips_R(kw["mode"], kw["li"], len(d["seed"]))
        elif track == "M":
            arr = chips_M(kw["k"], kw["b"], len(d["seed"]))
        else:
            from .hidden_faults import HiddenChip
            arr = (np.array([HiddenChip(30, np.random.default_rng(20_000 + int(c)), hidden=d["hidden"],
                                        cluster=d["cluster"], fault_rate=d["fault_rate"]).hidden
                             for c in d["chip"]]),)
        if _sha(*arr) != d["chip_sha"]:
            raise ValueError(f"{track}/{name}: regenerated chips differ from v{VERSION}")
        d["chips"] = arr
    return d
