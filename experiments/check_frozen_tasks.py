"""
Maintainer check: every frozen track (medabench/tasks/*.json) still builds the same tasks. Rebuilds the first and the
last task of every level (or chip) of every frozen track and compares its fingerprint with the stored one.

    python experiments/check_frozen_tasks.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from medabench.score import get_track, MANIFESTS
from medabench.tracks import make_single, make_multi, make_bioassay, make_lifetime
bad, checked, skipped = [], 0, []
for fn in sorted(os.listdir(MANIFESTS)):
    name = fn[:-5]
    try:
        tr = get_track(name)
    except Exception as e:
        skipped.append(name); continue
    fps = json.load(open(os.path.join(MANIFESTS, fn)))["fingerprints"]
    for key, lst in fps.items():
        for idx in (0, len(lst) - 1):
            if tr.kind == "single":
                fp = make_single(tr, int(key), idx)[-1]
            elif tr.kind == "multi":
                k, li = map(int, key.split("/")); fp = make_multi(tr, k, li, idx)[-1]
            elif tr.kind == "bioassay":
                fp = make_bioassay(tr, tr.chips[idx])[-1]
            else:
                fp = make_lifetime(tr, tr.chips[idx], 1)[-1]
            checked += 1
            if fp != lst[idx]:
                bad.append((name, key, idx))
print("checked", checked, "fingerprints over", len(os.listdir(MANIFESTS)) - len(skipped), "tracks; mismatches:", len(bad))
print("skipped (no track definition):", skipped)
print(bad[:20])
