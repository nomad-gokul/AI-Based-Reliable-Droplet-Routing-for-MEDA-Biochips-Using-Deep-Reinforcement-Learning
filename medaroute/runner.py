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
from multiprocessing import Pool

import numpy as np

from . import tasksets as ts

FIELDS = ["track", "setting", "task", "router", "ok", "t", "T"]
EVENTUAL = 10.0


# ------------------------------------------------------------------ track B
def b_routers():
    from .routers import ROUTERS
    return dict(ROUTERS)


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


RUN = {"B": run_B, "M": run_M}


def _job(a):
    if len(a) == 3:                                   # (track, setting, task indices): M only
        return run_M(a[1], idx=a[2])
    return RUN[a[0]](a[1])


def run(track, settings=None, out=None, workers=1, chunk=10):
    """Track M is split into chunks of `chunk` tasks so slow settings do not hold up the pool."""
    settings = settings or [n for t, n, _ in ts.settings() if t == track]
    if track == "M":
        jobs = []
        for s in settings:
            n = ts.manifest()["files"][f"M/{s}"]["tasks"]
            jobs += [(track, s, list(range(i, min(i + chunk, n)))) for i in range(0, n, chunk)]
        jobs.sort(key=lambda j: -float(j[1].split("_b")[1]) * int(j[1][1]))   # densest, most droplets first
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
