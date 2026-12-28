"""Score routers on benchmark tracks and build the results table.

  python -m medabench.score --router hv-reshaping --track blockage-soft
  python -m medabench.score --router joint-hv-reshaping --track multi-droplet --jobs 4
  python -m medabench.score --router all --track all --quick     # smoke run
  python -m medabench.score --table                               # docs/benchmark_results.md
  python -m medabench.score --list

Results go to results/benchmark/<track>/<router>.json (summary) and .npz (per task).
A --quick run uses the first tasks of each track only; it is marked as such and
left out of the results table.
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import math
import os
import subprocess
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from medaroute.shapes import plan  # noqa: E402
from medabench import available_routers, get_router, get_track, TRACKS  # noqa: E402
from medabench.api import run_task  # noqa: E402
from medabench.multi import run_multi  # noqa: E402
from medabench.bioassay import run_router_assay  # noqa: E402
from medabench.tracks import SLACK, make_single, make_lifetime, make_multi, make_bioassay  # noqa: E402

RESULTS = os.path.join(ROOT, "results", "benchmark")
BUILTIN_ORDER = ["astar", "health-astar", "keszocze2017", "shiro2022", "elfar2023", "hv-reshaping",
                 "seq-health-astar", "seq-shiro2022", "liang2021", "seq-hv-reshaping", "joint-hv-reshaping"]
MANIFESTS = os.path.join(HERE, "tasks")


def wilson(k, n, z=1.96):
    """95% Wilson interval for k successes out of n."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def load_manifest(track):
    fn = os.path.join(MANIFESTS, f"{track.name}.json")
    if not os.path.exists(fn):
        return None
    with open(fn) as f:
        return json.load(f)


def check(manifest, key, idx, fp):
    if manifest is None:
        return
    want = manifest["fingerprints"][key][idx]
    if want != fp:
        raise RuntimeError(f"task {key}/{idx} no longer matches medabench/tasks: generator changed "
                           f"({fp} != {want}). Benchmark tasks are frozen; do not edit the generators.")


# ------------------------------------------------------------------ tracks
# Which die the executor's random numbers come from (v1.1 proposal 14, Experiment 122): die 0 is the v1.0 run;
# die d > 0 uses seed + 1 + 10,000,000 d for single- and multi-droplet tracks and stores results as <router>.die<d>.
DIE, DIE_STRIDE = 0, 10_000_000


def _single_level(job):
    router_name, track_name, li, n = job
    router, track = get_router(router_name), get_track(track_name)
    man = load_manifest(track)
    out = np.zeros((4, n), np.int64)           # on_time, delivered, time, reshapes
    for i in range(n):
        chip, s, g, (b_dl, b_nd), seed, fp = make_single(track, li, i)
        check(man, str(li), i, fp)
        router.reset(track.name, li * 10_000 + i)
        r_dl = run_task(router, chip, s, g, b_dl, np.random.default_rng(seed + 1 + DIE_STRIDE * DIE))
        r_nd = run_task(router, chip, s, g, b_nd, np.random.default_rng(seed + 1 + DIE_STRIDE * DIE))
        out[:, i] = r_dl.success, r_nd.success, r_nd.time, r_nd.reshapes
    return out


def score_single(router_name, track, n, n_jobs=1):
    outs = _pool_map(_single_level, [(router_name, track.name, li, n) for li in range(len(track.levels))], n_jobs)
    full = np.stack(outs)                      # (levels, 4, n)
    raw = {name: full[:, r].astype(dtype) for r, (name, dtype) in
           enumerate((("on_time", bool), ("delivered", bool), ("time", np.int64), ("reshapes", np.int64)))}
    levels = []
    for li, b in enumerate(track.levels):
        k, kd = int(raw["on_time"][li].sum()), int(raw["delivered"][li].sum())
        t = raw["time"][li][raw["delivered"][li]]
        levels.append({"blockage": b, "n": n, "on_time": k, "on_time_ci95": wilson(k, n),
                       "delivered": kd, "delivered_ci95": wilson(kd, n),
                       "mean_time_delivered": float(t.mean()) if len(t) else None,
                       "reshapes_per_task": float(raw["reshapes"][li].mean())})
        print(f"  {b:>5.0%}  on time {k:>4}/{n}  delivered {kd:>4}/{n}", flush=True)
    return {"levels": levels}, raw


def _lifetime_chip(job):
    router_name, track_name, c, tasks = job
    router, track = get_router(router_name), get_track(track_name)
    man = load_manifest(track)
    W, ports, order, base, exec_rng, fp = make_lifetime(track, c, tasks)
    check(man, "chips", track.chips.index(c), fp)
    router.reset(track.name, c)
    succ, times = [], []
    for i, j in order:
        s, g = (*ports[i], base), (*ports[j], base)
        ref = plan(W.chip, s, g, "time", True)
        T = sum(d for _, d, _ in ref) if ref else 1
        r = run_task(router, W.chip, s, g, math.ceil(SLACK * T), exec_rng, wear=W.wear)
        succ.append(r.success)
        times.append(r.time)
        W.refresh()
    succ = np.array(succ)
    first = int(np.argmin(succ)) if (~succ).any() else len(succ)
    print(f"  chip {c:>2}  success {succ.mean():.3f}  first failure at task {first}", flush=True)
    return {"chip": c, "tasks": len(succ), "success": float(succ.mean()),
            "tasks_before_first_failure": first,
            "success_last_500": float(succ[-500:].mean()),
            "dead_electrodes": int((W.health < 0.1).sum()),
            "electrodes_used": int(W.used().sum()),
            "total_time": int(np.sum(times))}, succ


def score_lifetime(router_name, track, chips, tasks, n_jobs=1):
    outs = _pool_map(_lifetime_chip, [(router_name, track.name, c, tasks) for c in chips], n_jobs)
    per_chip, curves = [o[0] for o in outs], [o[1] for o in outs]
    agg = {}
    for k in ("success", "tasks_before_first_failure", "success_last_500", "dead_electrodes"):
        v = np.array([r[k] for r in per_chip], float)
        half = 1.96 * v.std(ddof=1) / math.sqrt(len(v)) if len(v) > 1 else float("nan")
        agg[k] = {"mean": float(v.mean()), "ci95": (float(v.mean() - half), float(v.mean() + half))}
    return {"chips": per_chip, "summary": agg}, {"success": np.array(curves)}


def _pool_map(fn, jobs, n_jobs):
    if n_jobs <= 1 or len(jobs) <= 1:
        return [fn(j) for j in jobs]
    import multiprocessing as mp
    with mp.get_context("fork").Pool(min(n_jobs, len(jobs))) as pool:
        return pool.map(fn, jobs, chunksize=1)


CHUNK = 25                                     # multi-droplet tasks per worker job


def _multi_chunk(job):
    router_name, track_name, k, li, i0, i1 = job
    router, track = get_router(router_name), get_track(track_name)
    man = load_manifest(track)
    out = np.zeros((5, i1 - i0), np.int64)     # on_time, delivered, time, reshapes, merged
    for i in range(i0, i1):
        chip, S, G, (b_dl, b_nd), seed, fp = make_multi(track, k, li, i)
        check(man, f"{k}/{li}", i, fp)
        router.reset(track.name, k * 1_000_000 + li * 10_000 + i)
        ok_dl, _, _, m_dl = run_multi(router, chip, S, G, b_dl, np.random.default_rng(seed + 1 + DIE_STRIDE * DIE))
        ok_nd, t_nd, rs, m_nd = run_multi(router, chip, S, G, b_nd, np.random.default_rng(seed + 1 + DIE_STRIDE * DIE))
        out[:, i - i0] = ok_dl, ok_nd, t_nd, rs, m_dl or m_nd
    return out


def score_multi(router_name, track, n, n_jobs=1):
    jobs = [(router_name, track.name, k, li, i0, min(i0 + CHUNK, n))
            for k in track.droplets for li in range(len(track.levels)) for i0 in range(0, n, CHUNK)]
    outs = _pool_map(_multi_chunk, jobs, n_jobs)
    by_level = {}
    for job, o in zip(jobs, outs):
        by_level.setdefault((job[2], job[3]), []).append(o)
    shape = (len(track.droplets), len(track.levels), n)
    full = np.stack([np.concatenate(by_level[(k, li)], axis=1) for k in track.droplets
                     for li in range(len(track.levels))])          # (levels, 5, n)
    raw = {name: full[:, r].reshape(shape).astype(dtype) for r, (name, dtype) in
           enumerate((("on_time", bool), ("delivered", bool), ("time", np.int64), ("reshapes", np.int64),
                      ("merged", bool)))}
    levels = []
    for ki, k in enumerate(track.droplets):
        for li, b in enumerate(track.levels):
            on, dl = raw["on_time"][ki, li], raw["delivered"][ki, li]
            kk, kd = int(on.sum()), int(dl.sum())
            t = raw["time"][ki, li][dl]
            print(f"  {k} droplets {b:>5.0%}  on time {kk:>4}/{n}  delivered {kd:>4}/{n}", flush=True)
            levels.append({"droplets": k, "blockage": b, "n": n, "on_time": kk, "on_time_ci95": wilson(kk, n),
                           "delivered": kd, "delivered_ci95": wilson(kd, n),
                           "mean_time_delivered": float(t.mean()) if len(t) else None,
                           "merges": int(raw["merged"][ki, li].sum())})
    return {"levels": levels}, raw


def _assay_chip(job):
    router_name, track_name, c, runs = job
    router, track = get_router(router_name), get_track(track_name)
    man = load_manifest(track)
    E, rng, dag, base, ideal, limit, fp = make_bioassay(track, c)
    check(man, "chips", track.chips.index(c), fp)
    router.reset(track.name, c)
    shapes = E.chip.shapes
    ok, times = [], []
    for _ in range(runs):
        fin, t = run_router_assay(router, E, rng, dag, shapes, base)
        ok.append(fin and t <= limit)
        times.append(t if fin else -1)
    ok = np.array(ok)
    first = int(np.argmin(ok)) if (~ok).any() else len(ok)
    fin_t = [x for x in times if x >= 0]
    print(f"  chip {c}  successful runs {int(ok.sum())}/{runs}  first failure at run {first}", flush=True)
    return {"chip": c, "runs": runs, "ideal_time": ideal, "limit": limit, "successful_runs": int(ok.sum()),
            "runs_before_first_failure": first,
            "mean_time_finished": float(np.mean(fin_t)) if fin_t else None,
            "success_curve": "".join("1" if x else "0" for x in ok)}, ok, np.array(times)


def score_bioassay(router_name, track, chips, runs, n_jobs=1):
    outs = _pool_map(_assay_chip, [(router_name, track.name, c, runs) for c in chips], n_jobs)
    per_chip = [o[0] for o in outs]
    s = np.array([r["successful_runs"] for r in per_chip], float)
    f = np.array([r["runs_before_first_failure"] for r in per_chip], float)
    summary = {"successful_runs": {"mean": float(s.mean()), "min": float(s.min()), "max": float(s.max())},
               "runs_before_first_failure": {"mean": float(f.mean())},
               "ideal_time": per_chip[0]["ideal_time"], "limit": per_chip[0]["limit"]}
    return ({"chips": per_chip, "summary": summary},
            {"success": np.array([o[1] for o in outs]), "time": np.array([o[2] for o in outs])})


def git_commit():
    try:
        return subprocess.check_output(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"],
                                       stderr=subprocess.DEVNULL, text=True).strip()
    except Exception:
        return None


def score(router_name, track_name, quick=False, out=RESULTS, jobs=1):
    router, track = get_router(router_name), get_track(track_name)
    if getattr(router, "kind", "single") != track.router_kind:
        raise ValueError(f"{router_name} is a {getattr(router, 'kind', 'single')}-droplet router; "
                         f"{track_name} needs a {track.router_kind}-droplet router")
    print(f"{router_name} on {track_name}{' (quick)' if quick else ''}", flush=True)
    t0 = time.time()
    if track.kind == "single":
        n = track.quick.get("n", track.n) if quick else track.n
        res, raw = score_single(router_name, track, n, jobs)
    elif track.kind == "multi":
        n = track.quick.get("n", track.n) if quick else track.n
        res, raw = score_multi(router_name, track, n, jobs)
    elif track.kind == "bioassay":
        chips = track.quick.get("chips", track.chips) if quick else track.chips
        runs = track.quick.get("runs", track.runs) if quick else track.runs
        res, raw = score_bioassay(router_name, track, chips, runs, jobs)
    else:
        chips = track.quick.get("chips", track.chips) if quick else track.chips
        tasks = track.quick.get("tasks", track.tasks) if quick else track.tasks
        res, raw = score_lifetime(router_name, track, chips, tasks, jobs)
    meta = {"router": router_name, "citation": router.citation, "uses_health": router.uses_health,
            "reshapes": router.reshapes, "track": track_name, "quick": quick,
            "seconds": round(time.time() - t0, 1), "commit": git_commit(),
            "date": dt.date.today().isoformat()}
    d = os.path.join(out, track_name)
    os.makedirs(d, exist_ok=True)
    stem = os.path.join(d, router_name + (".quick" if quick else "") + (f".die{DIE}" if DIE else ""))
    with open(stem + ".json", "w") as f:
        json.dump({"meta": meta, **res}, f, indent=1)
    np.savez_compressed(stem + ".npz", **raw)
    print(f"saved {stem}.json ({meta['seconds']} s)")
    return res


# ------------------------------------------------------------------ manifests
def freeze(track_name):
    """Write the task fingerprints of a track (maintainers only)."""
    track = get_track(track_name)
    if track.kind == "single":
        fps = {str(li): [make_single(track, li, i)[-1] for i in range(track.n)]
               for li in range(len(track.levels))}
    elif track.kind == "multi":
        fps = {f"{k}/{li}": [make_multi(track, k, li, i)[-1] for i in range(track.n)]
               for k in track.droplets for li in range(len(track.levels))}
    elif track.kind == "bioassay":
        fps = {"chips": [make_bioassay(track, c)[-1] for c in track.chips]}
    else:
        fps = {"chips": [make_lifetime(track, c, 1)[-1] for c in track.chips]}
    spec = {k: (list(v) if isinstance(v, tuple) else v) for k, v in track.__dict__.items() if k != "quick"}
    os.makedirs(MANIFESTS, exist_ok=True)
    with open(os.path.join(MANIFESTS, f"{track_name}.json"), "w") as f:
        json.dump({"track": spec, "fingerprints": fps}, f, separators=(",", ":"))
    print("froze", track_name)


# ------------------------------------------------------------------ table
def table(out=RESULTS, fn=os.path.join(ROOT, "docs", "benchmark_results.md")):
    lines = ["# Benchmark results", "",
             "Generated by `python -m medabench.score --table` from results/benchmark/. "
             "Full runs only, die 0; quick runs and other dice are left out.", ""]
    for name, track in TRACKS.items():
        runs = []
        for p in sorted(glob.glob(os.path.join(out, name, "*.json"))):
            if p.endswith(".quick.json") or ".die" in os.path.basename(p):
                continue
            with open(p) as f:
                runs.append(json.load(f))
        if not runs:
            continue
        order = {r: k for k, r in enumerate(BUILTIN_ORDER)}
        runs.sort(key=lambda r: (order.get(r["meta"]["router"], len(order)), r["meta"]["router"]))
        lines += [f"## {name}", "", track.description, ""]
        if track.kind == "single":
            n = runs[0]["levels"][0]["n"]
            head = "| Router | " + " | ".join(f"{100 * b:.0f}%" for b in track.levels) + " |"
            lines += [f"Tasks that arrive within the deadline (1.5x least possible time), out of {n} per level:", "",
                      head, "|---|" + ":---:|" * len(track.levels)]
            for r in runs:
                lines.append(f"| {r['meta']['router']} | " + " | ".join(str(l["on_time"]) for l in r["levels"]) + " |")
            lines += ["", f"Tasks delivered eventually (budget 10x), out of {n}:", "", head,
                      "|---|" + ":---:|" * len(track.levels)]
            for r in runs:
                lines.append(f"| {r['meta']['router']} | " + " | ".join(str(l["delivered"]) for l in r["levels"]) + " |")
        elif track.kind == "multi":
            n = runs[0]["levels"][0]["n"]
            for k in track.droplets:
                head = "| Router | " + " | ".join(f"{100 * b:.0f}%" for b in track.levels) + " |"
                for key, what in (("on_time", "every droplet delivered within the deadline (1.5x)"),
                                  ("delivered", "every droplet delivered eventually (10x)")):
                    lines += [f"{k} droplets, tasks with {what}, out of {n} per level:", "", head,
                              "|---|" + ":---:|" * len(track.levels)]
                    for r in runs:
                        lines.append(f"| {r['meta']['router']} | " + " | ".join(
                            str(l[key]) for l in r["levels"] if l["droplets"] == k) + " |")
                    lines.append("")
        elif track.kind == "bioassay":
            s0 = runs[0]["summary"]
            nch, nruns = len(runs[0]["chips"]), runs[0]["chips"][0]["runs"]
            lines += [f"{nch} chips, {nruns} runs each; a run succeeds within {s0['limit']} time steps "
                      f"(1.5x the ideal {s0['ideal_time']}).", "",
                      "| Router | Successful runs per chip, mean (min-max) | Runs before first failure |",
                      "|---|:---:|:---:|"]
            for r in runs:
                s_ = r["summary"]
                lines.append(f"| {r['meta']['router']} | {s_['successful_runs']['mean']:.1f} "
                             f"({s_['successful_runs']['min']:.0f}-{s_['successful_runs']['max']:.0f}) | "
                             f"{s_['runs_before_first_failure']['mean']:.1f} |")
        else:
            lines += ["| Router | Success (95% CI) | Tasks before first failure | Success, last 500 tasks |",
                      "|---|:---:|:---:|:---:|"]
            for r in runs:
                s = r["summary"]
                lo, hi = s["success"]["ci95"]
                lines.append(f"| {r['meta']['router']} | {s['success']['mean']:.3f} ({lo:.3f}-{hi:.3f}) | "
                             f"{s['tasks_before_first_failure']['mean']:.0f} | {s['success_last_500']['mean']:.3f} |")
        lines.append("")
    lines += ["## Routers", "", "| Name | Droplets | Uses health | Reshapes | Source |", "|---|:---:|:---:|:---:|---|"]
    for name in available_routers():
        r = get_router(name)
        lines.append(f"| {name} | {'several' if getattr(r, 'kind', 'single') == 'multi' else 'one'} | "
                     f"{'yes' if r.uses_health else 'no'} | {'yes' if r.reshapes else 'no'} | "
                     f"{r.citation or 'textbook'} |")
    with open(fn, "w") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote", fn)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--router", default=None, help="router name, or 'all'")
    ap.add_argument("--track", default=None, help="track name, or 'all'")
    ap.add_argument("--quick", action="store_true", help="first tasks only (smoke test)")
    ap.add_argument("--out", default=RESULTS)
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--freeze", default=None, help="maintainers: write task fingerprints for a track, or 'all'")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--jobs", type=int, default=1, help="worker processes")
    ap.add_argument("--die", type=int, default=0,
                    help="single and multi tracks: score with die d of the executor (0 = v1.0; results <router>.die<d>)")
    a = ap.parse_args(argv)
    if a.list:
        print("single-droplet routers:", ", ".join(available_routers("single")))
        print("multi-droplet routers: ", ", ".join(available_routers("multi")))
        print("tracks:", ", ".join(TRACKS))
        return
    if a.freeze:
        for t in (TRACKS if a.freeze == "all" else [a.freeze]):
            freeze(t)
        return
    if a.table:
        table(a.out)
        return
    if not (a.router and a.track):
        ap.error("give --router and --track (or --table / --list)")
    global DIE
    DIE = a.die
    tracks = list(TRACKS) if a.track == "all" else [a.track]
    for t in tracks:
        routers = available_routers(get_track(t).router_kind) if a.router == "all" else [a.router]
        for r in routers:
            score(r, t, a.quick, a.out, a.jobs)


if __name__ == "__main__":
    main()
