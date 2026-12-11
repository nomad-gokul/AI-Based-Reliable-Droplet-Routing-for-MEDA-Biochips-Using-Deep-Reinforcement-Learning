"""Score routers on benchmark tracks and build the results table.

  python -m medabench.score --router hv-reshaping --track blockage-soft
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
from medabench.tracks import SLACK, make_single, make_lifetime  # noqa: E402

RESULTS = os.path.join(ROOT, "results", "benchmark")
BUILTIN_ORDER = ["astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"]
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
def score_single(router, track, n):
    man = load_manifest(track)
    raw = {k: np.zeros((len(track.levels), n), dtype) for k, dtype in
           (("on_time", bool), ("delivered", bool), ("time", np.int64), ("reshapes", np.int64))}
    levels = []
    for li, b in enumerate(track.levels):
        for i in range(n):
            chip, s, g, (b_dl, b_nd), seed, fp = make_single(track, li, i)
            check(man, str(li), i, fp)
            router.reset(track.name, li * 10_000 + i)
            r_dl = run_task(router, chip, s, g, b_dl, np.random.default_rng(seed + 1))
            r_nd = run_task(router, chip, s, g, b_nd, np.random.default_rng(seed + 1))
            raw["on_time"][li, i], raw["delivered"][li, i] = r_dl.success, r_nd.success
            raw["time"][li, i], raw["reshapes"][li, i] = r_nd.time, r_nd.reshapes
        k, kd = int(raw["on_time"][li].sum()), int(raw["delivered"][li].sum())
        t = raw["time"][li][raw["delivered"][li]]
        levels.append({"blockage": b, "n": n, "on_time": k, "on_time_ci95": wilson(k, n),
                       "delivered": kd, "delivered_ci95": wilson(kd, n),
                       "mean_time_delivered": float(t.mean()) if len(t) else None,
                       "reshapes_per_task": float(raw["reshapes"][li].mean())})
        print(f"  {b:>5.0%}  on time {k:>4}/{n}  delivered {kd:>4}/{n}", flush=True)
    return {"levels": levels}, raw


def score_lifetime(router, track, chips, tasks):
    man = load_manifest(track)
    per_chip, curves = [], []
    for c in chips:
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
        per_chip.append({"chip": c, "tasks": len(succ), "success": float(succ.mean()),
                         "tasks_before_first_failure": first,
                         "success_last_500": float(succ[-500:].mean()),
                         "dead_electrodes": int((W.health < 0.1).sum()),
                         "electrodes_used": int(W.used().sum()),
                         "total_time": int(np.sum(times))})
        curves.append(succ)
        print(f"  chip {c:>2}  success {succ.mean():.3f}  first failure at task {first}", flush=True)
    agg = {}
    for k in ("success", "tasks_before_first_failure", "success_last_500", "dead_electrodes"):
        v = np.array([r[k] for r in per_chip], float)
        half = 1.96 * v.std(ddof=1) / math.sqrt(len(v)) if len(v) > 1 else float("nan")
        agg[k] = {"mean": float(v.mean()), "ci95": (float(v.mean() - half), float(v.mean() + half))}
    return {"chips": per_chip, "summary": agg}, {"success": np.array(curves)}


def git_commit():
    try:
        return subprocess.check_output(["git", "-C", ROOT, "rev-parse", "--short", "HEAD"],
                                       stderr=subprocess.DEVNULL, text=True).strip()
    except Exception:
        return None


def score(router_name, track_name, quick=False, out=RESULTS):
    router, track = get_router(router_name), get_track(track_name)
    print(f"{router_name} on {track_name}{' (quick)' if quick else ''}", flush=True)
    t0 = time.time()
    if track.kind == "single":
        n = track.quick.get("n", track.n) if quick else track.n
        res, raw = score_single(router, track, n)
    else:
        chips = track.quick.get("chips", track.chips) if quick else track.chips
        tasks = track.quick.get("tasks", track.tasks) if quick else track.tasks
        res, raw = score_lifetime(router, track, chips, tasks)
    meta = {"router": router_name, "citation": router.citation, "uses_health": router.uses_health,
            "reshapes": router.reshapes, "track": track_name, "quick": quick,
            "seconds": round(time.time() - t0, 1), "commit": git_commit(),
            "date": dt.date.today().isoformat()}
    d = os.path.join(out, track_name)
    os.makedirs(d, exist_ok=True)
    stem = os.path.join(d, router_name + (".quick" if quick else ""))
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
             "Full runs only; quick runs are left out.", ""]
    for name, track in TRACKS.items():
        runs = []
        for p in sorted(glob.glob(os.path.join(out, name, "*.json"))):
            if p.endswith(".quick.json"):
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
        else:
            lines += ["| Router | Success (95% CI) | Tasks before first failure | Success, last 500 tasks |",
                      "|---|:---:|:---:|:---:|"]
            for r in runs:
                s = r["summary"]
                lo, hi = s["success"]["ci95"]
                lines.append(f"| {r['meta']['router']} | {s['success']['mean']:.3f} ({lo:.3f}-{hi:.3f}) | "
                             f"{s['tasks_before_first_failure']['mean']:.0f} | {s['success_last_500']['mean']:.3f} |")
        lines.append("")
    lines += ["## Routers", "", "| Name | Uses health | Reshapes | Source |", "|---|:---:|:---:|---|"]
    for name in available_routers():
        r = get_router(name)
        lines.append(f"| {name} | {'yes' if r.uses_health else 'no'} | {'yes' if r.reshapes else 'no'} | "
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
    a = ap.parse_args(argv)
    if a.list:
        print("routers:", ", ".join(available_routers()))
        print("tracks: ", ", ".join(TRACKS))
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
    routers = available_routers() if a.router == "all" else [a.router]
    tracks = list(TRACKS) if a.track == "all" else [a.track]
    for t in tracks:
        for r in routers:
            score(r, t, a.quick, a.out)


if __name__ == "__main__":
    main()
