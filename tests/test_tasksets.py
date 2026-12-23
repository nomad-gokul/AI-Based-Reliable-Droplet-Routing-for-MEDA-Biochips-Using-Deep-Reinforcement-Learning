"""Frozen benchmark task sets v1.0 (backlog Q1)."""
import csv
import os

import numpy as np
import pytest

from medaroute import tasksets as ts

HAVE = os.path.isfile(os.path.join(ts.ROOT, "manifest.json"))
RES = os.path.join(os.path.dirname(__file__), "..", "results")
pytestmark = pytest.mark.skipif(not HAVE, reason="task sets v1.0 not built")


def test_every_setting_is_in_the_manifest_and_checksums_match():
    man = ts.manifest()
    assert man["version"] == ts.VERSION
    names = {f"{t}/{n}" for t, n, _ in ts.settings()}
    assert names == set(man["files"])
    for key in names:
        t, n = key.split("/")
        assert ts._file_sha(ts.path_of(t, n)) == man["files"][key]["sha256"], key


def test_a_changed_file_is_refused(tmp_path, monkeypatch):
    src = ts.path_of("D", "h0.05_c1")
    bad = tmp_path / "D" / "h0.05_c1.npz"
    bad.parent.mkdir()
    data = bytearray(open(src, "rb").read())
    data[-10] ^= 0xFF
    bad.write_bytes(bytes(data))
    man = ts.manifest()
    monkeypatch.setattr(ts, "ROOT", str(tmp_path))
    monkeypatch.setattr(ts, "manifest", lambda: man)
    with pytest.raises(ValueError, match="checksum"):
        ts.load("D", "h0.05_c1")


@pytest.mark.parametrize("track,name", [("D", "h0.05_c1"), ("D", "h0.05_c2"), ("M", "k2_b0.30"),
                                        ("M", "k3_b0.70"), ("R", "hard_b0.15"), ("R", "soft_b0.10"),
                                        ("B", "hard_worn_b0.50"), ("S", "pcb"), ("S", "sim"),
                                        ("L", "simple"), ("L", "elfar"), ("ML", "k3_s40_b0.30"),
                                        ("LG", "n2_d1.0")])
def test_regenerated_chips_match_the_fingerprint(track, name):
    d = ts.load(track, name, chips=True)
    assert "chips" in d


def test_d_jobs_are_the_exp18_jobs_as_a_prefix():
    """v1.0 track D has 1,000 jobs per chip; the first 400 are the jobs Exp 18 / Exp 25 ran."""
    d = ts.load("D", "h0.05_c1")
    assert d["jobs"].shape == (10, 1000, 2)
    for c in (0, 7):
        ports, jobs = ts._d_sites(c, tasks=400)
        assert np.array_equal(d["sites"][c], np.array(ports))
        assert np.array_equal(d["jobs"][c][:400], np.array(jobs))


@pytest.mark.skipif(not os.path.isdir(os.path.join(RES, "blockage_sweep")), reason="Exp 6 results not present")
@pytest.mark.parametrize("sub,csvname", [("soft", "soft_30"), ("soft_worn", "soft_30_worn"),
                                         ("hard_worn", "hard_30_worn"), ("soft12", "soft_12_ppo")])
def test_b_reachable_share_matches_exp6(sub, csvname):
    """The share of tasks whose goal can be reached equals Exp 6's stored `reachable_tasks`."""
    rows = list(csv.DictReader(open(os.path.join(RES, "blockage_sweep", f"blockage_results_{csvname}.csv"))))
    for b in ts.LEVELS_B:
        stored = next(float(r["reachable_tasks"]) for r in rows if abs(float(r["blockage"]) - b) < 1e-9)
        d = ts.load("B", f"{sub}_b{b:.2f}")
        assert len(d["seed"]) == 300
        assert (d["least_steps"] >= 0).mean() == pytest.approx(stored, abs=1e-12), (sub, b)


@pytest.mark.skipif(not os.path.isfile(os.path.join(RES, "multi_deadline", "per_task.csv")),
                    reason="Exp 24 results not present")
def test_m_least_time_matches_exp24():
    """The frozen least time T of every M task equals the T Exp 24 stored per task (k = 2, 3;
    the levels Exp 24 ran)."""
    rows = list(csv.DictReader(open(os.path.join(RES, "multi_deadline", "per_task.csv"))))
    seen = 0
    for k in (2, 3):
        for b in ts.LEVELS_M:
            rr = [r for r in rows if int(r["droplets"]) == k and abs(float(r["blockage"]) - b) < 1e-9]
            if not rr:
                continue
            d = ts.load("M", f"k{k}_b{b:.2f}")
            for r in rr:
                assert d["least_time"][int(r["task"])] == int(r["T"]), (k, b, r["task"])
                seen += 1
    assert seen > 0


@pytest.mark.skipif(not os.path.isdir(os.path.join(RES, "sensing", "base")), reason="Exp 17 results not present")
def test_s_deadlines_reproduce_exp17_flags():
    """With T_r3 (the ratio-3 least time on a fresh chip), every stored Exp 17 base job satisfies
    met == delivered and t <= ceil(1.5 T): the frozen S jobs and deadlines are Exp 17's."""
    import glob
    d = ts.load("S", "pcb")
    files = sorted(glob.glob(os.path.join(RES, "sensing", "base", "chip*_*.npz")))
    assert files
    for f in files:
        c = int(os.path.basename(f)[4:6])
        z = np.load(f)
        n = len(z["met"])
        D = np.ceil(1.5 * d["T_r3"][list(d["chip"]).index(c)][:n])
        assert np.array_equal(z["met"], z["got"] & (z["time"] <= D)), f


def test_l_sites_and_chips_are_exp11s():
    """Track L uses Experiment 11's own sites, job order and chip (imported unchanged)."""
    import importlib.util
    import sys
    here = os.path.join(os.path.dirname(__file__), "..", "experiments")
    argv = sys.argv
    sys.argv = ["exp11", "--model", "elfar", "--out", os.path.join(os.path.dirname(__file__), "..",
                                                                   "results", "aspect_ratio", "_exp11_unused")]
    spec = importlib.util.spec_from_file_location("exp11_t", os.path.join(here, "exp11_lifetime_wear.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    sys.argv = argv
    from medaroute.shapes import shape_library
    shapes = shape_library(12)
    d = ts.load("L", "elfar")
    for k, c in enumerate(d["chip"][:3]):
        c = int(c)
        rng = np.random.default_rng(10_000 + c)
        W = m.WearingChip(20_000 + c, 30, shapes)
        ports = m.make_ports(rng, 30, 3, 4)
        order = [tuple(rng.choice(len(ports), 2, replace=False)) for _ in range(1500)]
        assert np.array_equal(d["sites"][k], np.array(ports))
        assert np.array_equal(d["jobs"][k], np.array(order))
        assert np.array_equal(ts._l_chip("elfar", c), np.stack([W.decay, W.tau, W.c]))


@pytest.mark.parametrize("k,size", [(4, 30), (3, 40)])
def test_ml_tasks_are_the_exp20_test_tasks(k, size):
    """The frozen large multi-droplet tasks are exactly the Exp 20 test tasks that were run."""
    import json
    f = os.path.join(RES, "rl_multi", f"k{k}_s{size}", "test_results.jsonl")
    if not os.path.isfile(f):
        pytest.skip("Exp 20 results not present")
    ran = {json.loads(l)["task"] for l in open(f)}
    frozen = set()
    for b in (0.2, 0.3, 0.4):
        d = ts.load("ML", f"k{k}_s{size}_b{b:.2f}")
        frozen |= {f"k{k}_b{b:g}_s{i}.pkl" for i in d["task"]}
    assert frozen == ran


@pytest.mark.parametrize("mode", ["soft", "hard"])
def test_r_reachable_count_matches_exp9(mode):
    """The number of tasks with a reachable goal equals Exp 9's stored `reachable` on every level."""
    f = os.path.join(RES, "reshaping", f"reshaping_results_{mode}.csv")
    if not os.path.isfile(f):
        pytest.skip("Exp 9 results not present")
    rows = list(csv.DictReader(open(f)))
    checked = 0
    for b in ts.LEVELS_R[mode]:
        stored = next((int(r["reachable"]) for r in rows if abs(float(r["blockage"]) - b) < 1e-9), None)
        if stored is None:                       # level not run in Exp 9
            continue
        d = ts.load("R", f"{mode}_b{b:.2f}")
        assert int((d["least_steps"] >= 0).sum()) == stored, (mode, b)
        checked += 1
    assert checked >= 8
