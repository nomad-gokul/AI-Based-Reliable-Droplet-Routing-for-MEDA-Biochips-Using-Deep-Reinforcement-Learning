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
                                        ("M", "k3_b0.70"), ("R", "hard_b0.40"), ("R", "soft_b0.10"),
                                        ("B", "hard_worn_b0.50")])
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
                                         ("hard_worn", "hard_30_worn")])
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
