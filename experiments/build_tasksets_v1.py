"""
Build the frozen benchmark task sets v1.0 (backlog Q1) and their manifest.

  python experiments/build_tasksets_v1.py [--workers 14]
Writes benchmark/tasks/v1.0/<track>/<setting>.npz and benchmark/tasks/v1.0/manifest.json.
Tracks in v1.0 so far: B (Exp 6), R (Exp 9), M 2-3 droplets on 30x30 (Exp 12/13), S (Exp 17), L (Exp 11), D (Exp 18 sites,
1,000 jobs, 10 chips). See medaroute/tasksets.py for the generators and seeds.
"""
import argparse
import json
import os
import sys
import time
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
from medaroute import tasksets as ts  # noqa: E402


def build(item):
    track, name, kw = item
    t0 = time.time()
    d = ts.BUILD[track](**kw)
    p = ts.save(track, name, d)
    n = len(d["seed"]) if "seed" in d else len(d["chip"])
    return track, name, p, n, d["chip_sha"], round(time.time() - t0, 1)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--workers", type=int, default=14)
    args = a.parse_args()
    items = ts.settings()
    items.sort(key=lambda x: x[0] != "B")          # track B is the slowest (A* per task)
    t0 = time.time()
    files = {}
    with Pool(args.workers) as pool:
        for k, (track, name, p, n, sha, secs) in enumerate(pool.imap_unordered(build, items), 1):
            files[f"{track}/{name}"] = {"track": track, "setting": name, "tasks": n,
                                        "chip_sha256": sha, "sha256": ts._file_sha(p),
                                        "bytes": os.path.getsize(p)}
            print(f"[{k:2d}/{len(items)}] {track}/{name:16s} {n:4d} tasks {secs:6.1f}s", flush=True)
    man = {"version": ts.VERSION, "generator": "medaroute/tasksets.py",
           "deadline_rule": "on time = delivered and t <= ceil(s * T); s = 1.5 (B, R, D), 2.0 (M)",
           "files": dict(sorted(files.items()))}
    with open(os.path.join(ts.ROOT, "manifest.json"), "w", newline="\n") as f:
        json.dump(man, f, indent=1)
    tot = sum(v["bytes"] for v in files.values())
    print(f"done: {len(files)} task sets, {tot / 1e6:.2f} MB, {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
