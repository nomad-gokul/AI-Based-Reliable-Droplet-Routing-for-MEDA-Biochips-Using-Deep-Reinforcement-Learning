"""
Benchmark runner (backlog Q2): run routers on the frozen task sets (medaroute/tasksets.py) and
write the long results format of medaroute/scoring.py:

    track, setting, task, router, ok, t, T

  ok  1 if the droplet(s) arrived within the eventual budget (10 T)
  t   finishing time (time steps)
  T   the task's least time (B: least steps of the 3x3 droplet; M: least time of the slowest droplet)

Each task is run ONCE with the eventual budget; the on-time flag is computed by the scorer from t
and T, so one run serves every deadline rule (the routers here plan once and do not look at the
deadline, so the run up to the deadline is the same as a run with the deadline as budget).

Router interfaces (v0):
  track B, R  planner(env, start, goal) -> list of actions (medaroute.routers.ROUTERS style); the
              runner executes it with medaroute.routers.run_router on a copy of the task's env
  track M     route(chip, S, G, budget, rng) -> (all arrived, finishing time), as
              medaroute.multi.route_sequential (see M_ROUTERS)

    python -m medaroute.runner --track B --settings soft_b0.30 --out results.csv
"""
from __future__ import annotations

import argparse
import copy
import csv
import math
import os
import re
from multiprocessing import Pool

import numpy as np

from . import tasksets as ts

FIELDS = ["track", "setting", "task", "router", "ok", "t", "T"]
EVENTUAL = 10.0


# ------------------------------------------------------------------ track B
def b_routers():
    from .routers import ROUTERS
    return dict(ROUTERS)


def b_env(setting, k, deadline=1.5):
    """The Gymnasium environment (medaroute.blockage.BlockageEnv) of frozen task k of a track-B
    setting, reset to that task, with max_steps = ceil(deadline * T) (v1.0: on time = reach the
    goal within max_steps steps). For learning agents: obs, reward, terminated, truncated, info =
    env.step(action). Returns None if the task's goal is unreachable (T = -1)."""
    kw = next(kw for t, n, kw in ts.settings() if t == "B" and n == setting)
    d = ts.load("B", setting)
    for j, (seed, env) in enumerate(ts.gen_B(kw["sub"], kw["li"], k + 1)):
        if j == k:
            assert seed == d["seed"][k]
            L = int(d["least_steps"][k])
            if L < 0:
                return None
            env.max_steps = math.ceil(deadline * L)
            return env


def run_B(setting, routers=None):
    from .routers import run_router
    routers = routers or b_routers()
    kw = next(kw for t, n, kw in ts.settings() if t == "B" and n == setting)
    d = ts.load("B", setting, chips=True)                 # checks file and chip fingerprints
    rows = []
    for k, (seed, env) in enumerate(ts.gen_B(kw["sub"], kw["li"], len(d["seed"]))):
        assert seed == d["seed"][k] and tuple(env.pos) == tuple(d["start"][k])
        L = int(d["least_steps"][k])
        for name, planner in routers.items():
            if L < 0:                                     # goal cut off: nobody can succeed (as Exp 6)
                rows.append(["B", setting, k, name, 0, 0, L])
                continue
            e = copy.deepcopy(env)
            e.max_steps = math.ceil(EVENTUAL * L)
            r = run_router(e, planner)
            rows.append(["B", setting, k, name, int(r["success"]), int(r["steps"]), L])
    return rows


PPO_MODELS = os.environ.get("MEDA_PPO_MODELS", os.path.join(
    os.path.expanduser("~"), "AI-Based-Reliable-Droplet-Routing-for-MEDA-Biochips-Using-Deep-Reinforcement-Learning",
    "results", "health_ppo", "models"))
# Exp 7's final PPO agents: label -> (model file stem, observation mode)
PPO_AGENTS = {f"PPO (no health), seed {s}": (f"nohealth_s{s}", "none") for s in range(3)}
PPO_AGENTS.update({f"PPO (health map), seed {s}": (f"health_s{s}", "map") for s in range(3)})
PPO_AGENTS.update({f"Health-aware PPO (warm start), seed {s}": (f"ego_bc_s{s}", "ego") for s in range(3)})


DEADLINE_OBS = ("ego", "rich_time")                  # observations that include the steps left


def _agent_episode(base, model, obs, max_steps):
    e = copy.deepcopy(base)                            # same chip, task and random stream
    e.obs_mode, e.shaping = obs, 0.0
    e.max_steps = max_steps
    o = e._obs()
    while True:
        act, _ = model.predict(o, deterministic=True)
        o, _, term, trunc, _ = e.step(int(act))
        if term or trunc:
            return int(term), int(e.steps)


def run_B_agents(setting, agents=None, models_dir=None, slack=1.5):
    """Learned step-by-step agents (Stable-Baselines3 PPO, Exp 7) on a frozen track-B setting: the
    task's chip is rebuilt as a HealthPPOEnv (same seed, same chip and task), the agent acts
    deterministically for up to 10 T steps. Agents whose observation holds the steps left before
    the deadline (ego, rich_time) behave differently with another step limit, so they are also run
    with the real deadline ceil(slack T): on time = that run succeeded. Rows as run_B."""
    from stable_baselines3 import PPO
    from .blockage import HealthPPOEnv
    agents = agents or PPO_AGENTS
    models_dir = models_dir or PPO_MODELS
    models = {n: (PPO.load(os.path.join(models_dir, stem), device="cpu"), obs) for n, (stem, obs) in agents.items()}
    kw = next(kw for t, n, kw in ts.settings() if t == "B" and n == setting)
    d = ts.load("B", setting)
    rows = []
    for k, seed in enumerate(d["seed"]):
        L = int(d["least_steps"][k])
        base = ts._b_env(ts.LEVELS_B[kw["li"]], kw["sub"], cls=HealthPPOEnv, obs="map", shaping=0.0)
        base.reset(seed=int(seed), options={"new_chip": True})
        assert tuple(base.pos) == tuple(d["start"][k]) and tuple(base.goal) == tuple(d["goal"][k])
        for name, (model, obs) in models.items():
            if L < 0:
                rows.append(["B", setting, k, name, 0, 0, L])
                continue
            ok, t = _agent_episode(base, model, obs, math.ceil(EVENTUAL * L))
            if obs in DEADLINE_OBS:                    # the agent sees the steps left: run at the deadline too
                D = math.ceil(slack * L)
                ok_d, t_d = _agent_episode(base, model, obs, D)
                if ok_d:
                    ok, t = 1, t_d
                elif ok and t <= D:                    # late at the real deadline: never count it on time
                    t = D + 1
            rows.append(["B", setting, k, name, int(ok), int(t), L])
    return rows


# ------------------------------------------------------------------ track R
def run_R(setting, routers=None):
    """Exp 9's four routers (medaroute.reshape9) on a frozen R task set; one run per task with the
    eventual budget 10 T (T = least steps of a reshaping droplet), same dice seed as Exp 9."""
    from . import reshape9 as r9
    routers = routers or list(r9.METHODS)
    kw = next(kw for t, n, kw in ts.settings() if t == "R" and n == setting)
    d = ts.load("R", setting)
    rows = []
    for i, seed in enumerate(d["seed"]):
        health, blocked, s, g = ts._r_chip(kw["mode"], ts.LEVELS_R[kw["mode"]][kw["li"]], int(seed))
        chip = r9.Chip(health, blocked, kw["mode"] == "hard")
        L = int(d["least_steps"][i])
        for name in routers:
            if L < 0:
                rows.append(["R", setting, i, name, 0, 0, L])
                continue
            path = r9.plan(chip, (*s, 0), (*g, 0), *r9.METHODS[name])
            ok, t = r9.execute(chip, (*s, 0), path, math.ceil(EVENTUAL * L), np.random.default_rng(int(seed) + 1))
            rows.append(["R", setting, i, name, int(ok), int(t), L])
    return rows


# ------------------------------------------------------------------ track M
def _seq(cost, reshape):
    from .multi import route_sequential
    return lambda chip, S, G, budget, rng: route_sequential(chip, S, G, cost, reshape, budget, rng)


def _joint(chip, S, G, budget, rng):
    """Joint planning + joint re-planning (Exp 13), sequential fallback when CBS finds no plan."""
    from .multi import route_sequential, cbs, execute_joint
    paths, _, _ = cbs(chip, S, G, "health_time", True)
    if not paths:
        return route_sequential(chip, S, G, "health_time", True, budget, rng)
    ok, t, _ = execute_joint(chip, S, G, paths, budget, rng,
                             replan=lambda st: cbs(chip, st, G, "health_time", True)[0])
    return ok, t


def m_routers():
    """The four Exp 24 reference routers, named as in Exp 24."""
    return {"Health-aware A* (fixed shape) (sequential)": _seq("health", False),
            "Velocity-aware routing [Shiro 2022] (sequential)": _seq("time", True),
            "Sequential reshaping (Experiment 12)": _seq("health_time", True),
            "Joint planning + joint re-planning (new)": _joint}


def run_M(setting, routers=None, n=None, idx=None):
    routers = routers or m_routers()
    kw = next(kw for t, n, kw in ts.settings() if t == "M" and n == setting)
    d = ts.load("M", setting)
    rows = []
    for i in (idx if idx is not None else range(len(d["seed"]) if n is None else n)):
        seed, health, chip, S, G = ts._m_chip(kw["k"], kw["b"], i)
        assert seed == d["seed"][i]
        T = int(d["least_time"][i])
        for name, route in routers.items():
            ok, t = route(chip, S, G, math.ceil(EVENTUAL * T), np.random.default_rng(seed + 1))[:2]
            rows.append(["M", setting, i, name, int(ok), int(t), T])
    return rows


# ------------------------------------------------------------------ sequence tracks D, S, L
SEQ_FIELDS = ["track", "setting", "chip", "router", "job", "ok", "got", "t", "reads"]


LG_ROUTERS = ("Static router (Liang baseline)", "Planner (health-blind)", "Health-aware planner")
LG_EXTRA = ("Windowed space-time planner",)          # Experiment 74; not in LG_ROUTERS so Exp 29 runs as before


def run_LG(setting, policy, chip, n_games=None):
    """Track LG: Liang et al.'s meda-env (unchanged), one chip, its frozen games in order (the chip
    wears across games). ok = clean success (every droplet arrived, never too close), got = every
    droplet arrived, t = steps; as Experiment 21."""
    from .liang_env import make_env, run_episode, StaticRouter, PlannerAgent, WindowedPlanner
    d = ts.load("LG", setting)
    k = list(d["chip"]).index(chip)
    env = make_env(int(d["width"]), int(d["length"]), int(d["droplets"]), float(d["degrade"]), seed=chip)
    pol = {LG_ROUTERS[0]: StaticRouter, LG_ROUTERS[1]: lambda: PlannerAgent(health_aware=False),
           LG_ROUTERS[2]: lambda: PlannerAgent(health_aware=True), LG_EXTRA[0]: WindowedPlanner}[policy]()
    n = d["start"].shape[1] if n_games is None else n_games
    ok, got, tt = np.zeros(n, bool), np.zeros(n, bool), np.zeros(n)
    for g in range(n):
        task = ([tuple(int(v) for v in x) for x in d["start"][k][g]], [tuple(int(v) for v in x) for x in d["goal"][k][g]])
        r = run_episode(env, task, pol)
        ok[g], got[g], tt[g] = r["clean"], r["success"], r["steps"]
    return {"ok": ok, "got": got, "t": tt, "reads": np.zeros(n, np.int64), "final_D": np.asarray(env.m_health, float)}


def run_seq(track, setting, policy, chip, n_jobs=None, max_aspect=2.0, slack=1.5):
    """One chip of a sequence track (D, S or L): the policy routes the chip's whole job list in order.
    Track L legacy (max_aspect 3.0) is Exp 11 exactly: deadline recomputed on the worn chip, budget =
    deadline; v1.0 uses T_r2 and the eventual budget 10 T like D and S.
    max_aspect 2.0 (v1.0): routers use the 2:1 shape library (3x4, 4x3) and the deadline is T_r2;
    max_aspect 3.0 (legacy): the Exp 17 / 18 library and deadline T_r3.
    Returns per-job arrays ok (t <= ceil(slack T)), got, t, reads, and the final health map."""
    if track == "LG":                                  # Liang's own env, library and step limit
        return run_LG(setting, policy, chip, n_jobs)
    from .shapes import shape_library
    from .sensing import lambda_bins, run_job, Router
    d = ts.load(track, setting)
    k = list(d["chip"]).index(chip)
    sites, jobs = d["sites"][k], d["jobs"][k]
    T = d["T_r2" if max_aspect == 2.0 else "T_r3"][k]
    if max_aspect not in (2.0, 3.0):
        raise ValueError("max_aspect must be 2.0 (v1.0) or 3.0 (legacy)")
    n = len(jobs) if n_jobs is None else n_jobs
    shapes = shape_library(12, max_aspect=max_aspect)
    base = shapes.index((3, 4))
    if track == "L":                                   # Exp 11's chip and routers (no health reads)
        from . import lifetime_wear as lw
        if max_aspect == 2.0:
            r = lw.run_chip(chip, d["model"], policy, sites, jobs, shapes, T=T, slack=slack, n_jobs=n,
                            eventual=EVENTUAL)
        else:                                          # legacy: Exp 11's own deadline and budget
            r = lw.run_chip(chip, d["model"], policy, sites, jobs, shapes, slack=slack, n_jobs=n)
        r["reads"] = np.zeros(n, np.int64)
        return r
    if track == "D":
        from .hidden_faults import HiddenChip, DefectRouter
        ch = HiddenChip(30, np.random.default_rng(20_000 + chip), hidden=d["hidden"], cluster=d["cluster"],
                        fault_rate=d["fault_rate"])
        router = DefectRouter(policy, 30, shapes, lambda_bins(), d["fault_rate"], 2, prior=0.05,
                              rng=np.random.default_rng(40_000 + chip))
    elif track == "S":
        ch = ts._s_chip(d["params"], chip)
        tau, c = tuple(d["tau"]), tuple(d["c"])
        router = Router(policy, 30, shapes, lambda_bins(tau=tau, c=c), d["fault_rate"], d["bits"], eta=0.5,
                        period=25, rng=np.random.default_rng(40_000 + chip), defects=0.0, a_min=1.0)
    else:
        raise ValueError(f"no sequence runner for track {track}")
    ex = np.random.default_rng(30_000 + chip)
    ok = np.zeros(n, bool); got = np.zeros(n, bool); tt = np.zeros(n); reads = np.zeros(n, np.int64)
    for j in range(n):
        a, b = jobs[j]
        s_, g_ = (int(sites[a][0]), int(sites[a][1]), base), (int(sites[b][0]), int(sites[b][1]), base)
        ok[j], got[j], tt[j] = run_job(router, ch, s_, g_, math.ceil(slack * T[j]), EVENTUAL * T[j], ex)
        reads[j] = ch.reads
    return {"ok": ok, "got": got, "t": tt, "reads": np.diff(np.concatenate([[0], reads])), "final_D": ch.D()}


def _cache_path(cache, a):
    track, setting, policy, chip, n_jobs, max_aspect = a
    safe = re.sub(r"[^A-Za-z0-9_.-]+", "_", policy)    # router names may hold * [ ] + (not allowed on Windows)
    return os.path.join(cache, f"{track}_{setting}_r{max_aspect:g}_n{n_jobs or 'all'}", f"chip{chip:02d}_{safe}.npz")


def _seq_job(a, cache=None):
    if cache:
        f = _cache_path(cache, a)
        if os.path.exists(f):
            z = np.load(f)
            return a, {k: z[k] for k in z.files}
    r = run_seq(*a)
    if cache:
        os.makedirs(os.path.dirname(f), exist_ok=True)
        np.savez_compressed(f + ".tmp.npz", **r)
        os.replace(f + ".tmp.npz", f)
    return a, r


def _seq_job_c(x):
    return _seq_job(*x)


def run_sequence(track, settings, policies, chips=None, n_jobs=None, max_aspect=2.0, out=None, end=None,
                 workers=1, cache=None, log=None):
    """All (setting, policy, chip) runs of a sequence track -> the job file and chip-end file of
    medaroute.seq_scoring (dead = electrodes with true health < 0.1 at the end). With `cache`, every
    chip run is saved as it finishes and reused on a restart."""
    jobs = []
    for s in settings:
        cs = ts.load(track, s)["chip"] if chips is None else chips
        jobs += [(track, s, p, int(c), n_jobs, max_aspect) for p in policies for c in cs]
    res = []
    if workers > 1:
        with Pool(workers) as pool:
            for k, (a, r) in enumerate(pool.imap_unordered(_seq_job_c, [(j, cache) for j in jobs]), 1):
                res.append((a, r))
                if log:
                    log(f"  [{k}/{len(jobs)}] {a[1]} {a[2]} chip {a[3]}: on-time {r['ok'].mean():.3f}")
    else:
        res = [_seq_job(a, cache) for a in jobs]
    res.sort(key=lambda x: (x[0][1], x[0][2], x[0][3]))
    if out:
        with open(out, "w", newline="") as fj, open(end, "w", newline="") as fe:
            wj, we = csv.writer(fj), csv.writer(fe)
            wj.writerow(SEQ_FIELDS)
            we.writerow(["track", "setting", "chip", "router", "dead"])
            for (track_, s, p, c, _, _), r in res:
                for j in range(len(r["ok"])):
                    wj.writerow([track_, s, c, p, j, int(r["ok"][j]), int(r["got"][j]), f"{r['t'][j]:g}",
                                 int(r["reads"][j])])
                we.writerow([track_, s, c, p, int((r["final_D"] < 0.1).sum())])
    return res


# ------------------------------------------------------------------ track ML (Exp 20 tasks)
def _ml_chip(k, size, b, seed):
    from .shapes import ShapeChip, shape_library
    from .multi import sample_task
    shapes = shape_library(12)
    rng = np.random.default_rng(int(seed))
    chip = ShapeChip(np.where(rng.random((size, size)) < b, 0.0, 1.0), shapes)
    S, G = sample_task(rng, k, size, chip, shapes.index((3, 4)))
    return chip, S, G


def run_ML(setting, routers=None, idx=None):
    """The Exp 24 reference routers on the large multi-droplet tasks (4 droplets on 30x30, 3 on
    40x40), one run per task with the eventual budget, dice seed = task seed + 1 as in track M."""
    routers = routers or m_routers()
    d = ts.load("ML", setting)
    k, size, b = int(d["droplets"]), int(d["size"]), float(d["blockage"])
    rows = []
    for j in (idx if idx is not None else range(len(d["seed"]))):
        seed = int(d["seed"][j])
        chip, S, G = _ml_chip(k, size, b, seed)
        T = int(d["least_time"][j])
        for name, route in routers.items():
            ok, t = route(chip, S, G, math.ceil(EVENTUAL * T), np.random.default_rng(seed + 1))[:2]
            rows.append(["ML", setting, int(d["task"][j]), name, int(ok), int(t), T])
    return rows


def exp20_joint_baseline(setting, j, dice=range(6_000_000, 6_000_008), slack=1.5):
    """Exp 20's 'Joint plan (Exp 13)' test value of frozen ML task j: mean success over its 8 test
    dice with medaroute.rl_multi's executor and a ceil(slack T) budget (for reproduction)."""
    from .rl_multi import Task, run_episode, planner_policy
    d = ts.load("ML", setting)
    T = Task(int(d["seed"][j]), int(d["droplets"]), float(d["blockage"]), size=int(d["size"]), slack=slack)
    return float(np.mean([run_episode(T, np.random.default_rng(x), planner_policy)[0] for x in dice]))


RUN = {"B": run_B, "M": run_M, "R": run_R, "ML": run_ML}


def _job(a):
    if len(a) == 3:                                   # (track, setting, task indices): M and ML
        return (run_M if a[0] == "M" else run_ML)(a[1], idx=a[2])
    return RUN[a[0]](a[1])


def run(track, settings=None, out=None, workers=1, chunk=10):
    """Track M is split into chunks of `chunk` tasks so slow settings do not hold up the pool."""
    settings = settings or [n for t, n, _ in ts.settings() if t == track]
    if track in ("M", "ML"):
        jobs = []
        for s in settings:
            n = ts.manifest()["files"][f"{track}/{s}"]["tasks"]
            jobs += [(track, s, list(range(i, min(i + chunk, n)))) for i in range(0, n, chunk)]
        jobs.sort(key=lambda j: -float(j[1].split("_b")[1]) * int(j[1][1]))   # densest, most droplets first
        jobs = [(track,) + j[1:] for j in jobs]
    else:
        jobs = [(track, s) for s in settings]
    rows = []
    if workers > 1:
        with Pool(workers) as pool:
            for r in pool.imap_unordered(_job, jobs):
                rows += r
    else:
        for j in jobs:
            rows += _job(j)
    rows.sort(key=lambda r: (r[1], r[2], r[3]))
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        with open(out, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(FIELDS)
            w.writerows(rows)
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--track", choices=list(RUN), required=True)
    ap.add_argument("--settings", nargs="*")
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args(argv)
    rows = run(a.track, a.settings, a.out, a.workers)
    print(f"{len(rows)} rows -> {a.out}")


if __name__ == "__main__":
    main()
