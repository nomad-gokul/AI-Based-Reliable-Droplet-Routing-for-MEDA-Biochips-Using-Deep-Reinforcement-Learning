"""
medabench: command line of the MEDA routing benchmark (backlog Q3).

  medabench list                                   tracks, settings and task counts of v1.0
  medabench verify [--chips]                       file checksums (and regenerated chip fingerprints)
  medabench run --track B --settings soft_b0.30 --router my_module:my_planner --out results.csv
                [--name mine] [--no-reference] [--workers 1]
  medabench score results.csv --ref "Health-aware A*" [--slack 1.5]

`run` takes a router as module:function (the module must be importable, e.g. from the current
directory). Track B, R: planner(env, start, goal) -> actions (B) or the Exp 9 interface (R is
reference-only for now). Tracks M, ML: route(chip, S, G, budget, rng) -> (all arrived, time).
The track's reference routers are run as well unless --no-reference is given.
"""
from __future__ import annotations

import argparse
import csv
import importlib
import os
import sys


def _router(spec):
    mod, _, fn = spec.partition(":")
    if not fn:
        raise SystemExit(f"--router must be module:function, not {spec!r}")
    sys.path.insert(0, os.getcwd())
    return getattr(importlib.import_module(mod), fn)


def cmd_list(a):
    from . import tasksets as ts
    files = ts.manifest()["files"]
    by = {}
    for key, v in files.items():
        by.setdefault(v["track"], []).append((v["setting"], v["tasks"]))
    print(f"MEDA routing benchmark v{ts.VERSION}: {len(files)} task sets in {os.path.abspath(ts.ROOT)}")
    for t in sorted(by):
        items = sorted(by[t])
        print(f"  {t:3s} {len(items):3d} settings, {sum(n for _, n in items):6d} tasks/chips: "
              + ", ".join(s for s, _ in items[:6]) + (" ..." if len(items) > 6 else ""))


def cmd_verify(a):
    from . import tasksets as ts
    bad = 0
    for t, n, _ in ts.settings():
        try:
            ts.load(t, n, chips=a.chips)
        except Exception as e:                     # noqa: BLE001 - report every failure
            bad += 1
            print(f"FAIL {t}/{n}: {e}")
    total = len(ts.settings())
    print(f"{total - bad} of {total} task sets OK" + (" (files and chip fingerprints)" if a.chips else " (files)"))
    return 1 if bad else 0


def cmd_run(a):
    from . import runner, tasksets as ts
    settings = a.settings or [n for t, n, _ in ts.settings() if t == a.track]
    if a.track == "B":
        routers = {} if a.no_reference else runner.b_routers()
        if a.router:
            routers[a.name] = _router(a.router)
        rows = [r for s in settings for r in runner.run_B(s, routers)]
    elif a.track == "R":
        if a.router:
            raise SystemExit("track R takes reference routers only in v1.0 (Exp 9 interface)")
        rows = [r for s in settings for r in runner.run_R(s)]
    elif a.track in ("M", "ML"):
        routers = {} if a.no_reference else runner.m_routers()
        if a.router:
            routers[a.name] = _router(a.router)
        f = runner.run_M if a.track == "M" else runner.run_ML
        rows = [r for s in settings for r in f(s, routers)]
    else:
        raise SystemExit(f"track {a.track}: use medaroute.runner.run_sequence from Python (sequence tracks)")
    with open(a.out, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(runner.FIELDS)
        w.writerows(rows)
    print(f"{len(rows)} results -> {a.out}  (score with: medabench score {a.out} --ref ...)")


def cmd_score(a):
    from . import scoring
    args = [a.results, "--ref", a.ref, "--slack", str(a.slack), "--rule", a.rule]
    if a.out:
        args += ["--out", a.out]
    scoring.main(args)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="medabench", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").set_defaults(f=cmd_list)
    v = sub.add_parser("verify")
    v.add_argument("--chips", action="store_true", help="also regenerate every chip and check its fingerprint")
    v.set_defaults(f=cmd_verify)
    r = sub.add_parser("run")
    r.add_argument("--track", required=True, choices=["B", "R", "M", "ML"])
    r.add_argument("--settings", nargs="*")
    r.add_argument("--router", help="module:function")
    r.add_argument("--name", default="my router")
    r.add_argument("--no-reference", action="store_true")
    r.add_argument("--out", required=True)
    r.set_defaults(f=cmd_run)
    s = sub.add_parser("score")
    s.add_argument("results")
    s.add_argument("--ref", required=True)
    s.add_argument("--slack", type=float, default=1.5)
    s.add_argument("--rule", choices=["<=", "<"], default="<=")
    s.add_argument("--out")
    s.set_defaults(f=cmd_score)
    a = ap.parse_args(argv)
    return a.f(a) or 0


if __name__ == "__main__":
    sys.exit(main())
