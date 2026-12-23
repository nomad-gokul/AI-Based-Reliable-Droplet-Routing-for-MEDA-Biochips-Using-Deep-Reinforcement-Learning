"""Benchmark runner (backlog Q2): it must reproduce the stored experiment results."""
import csv
import os

import numpy as np
import pytest

from medaroute import runner, scoring, tasksets as ts

RES = os.path.join(os.path.dirname(__file__), "..", "results")
pytestmark = pytest.mark.skipif(not os.path.isfile(os.path.join(ts.ROOT, "manifest.json")),
                                reason="task sets v1.0 not built")


@pytest.mark.skipif(not os.path.isdir(os.path.join(RES, "blockage_sweep")), reason="Exp 6 results not present")
def test_track_b_reproduces_exp6_with_inclusive_deadline(tmp_path):
    """Exp 6's env counts arrival on the last allowed step: its stored on-time is the '<=' rule."""
    out = str(tmp_path / "b.csv")
    runner.run("B", ["hard_worn_b0.30"], out)
    data = scoring.load(out)
    rows = list(csv.DictReader(open(os.path.join(RES, "blockage_sweep", "blockage_results_hard_30_worn.csv"))))
    for name in ("A*", "Health-aware A*"):
        st = next(r for r in rows if r["method"] == name and abs(float(r["blockage"]) - 0.3) < 1e-9)
        d = data["hard_worn_b0.30"][name]
        assert scoring.on_time(d, 1.5, "<=").mean() == pytest.approx(float(st["success_deadline"]), abs=1e-12)
        assert scoring.eventual(d).mean() == pytest.approx(float(st["success_no_deadline"]), abs=1e-12)


@pytest.mark.skipif(not os.path.isfile(os.path.join(RES, "multi_deadline", "per_task.csv")),
                    reason="Exp 24 results not present")
def test_track_m_reproduces_exp24_per_task():
    rows = runner.run_M("k2_b0.50", n=6)
    stored = {int(r["task"]): r for r in csv.DictReader(open(os.path.join(RES, "multi_deadline", "per_task.csv")))
              if r["droplets"] == "2" and abs(float(r["blockage"]) - 0.5) < 1e-9}
    assert len(rows) == 6 * 4
    for _, _, i, name, ok, t, T in rows:
        r = stored[i]
        assert (ok, t, T) == (int(r[name + "|ok"]), int(r[name + "|t"]), int(r["T"])), (i, name)


@pytest.mark.skipif(not os.path.isdir(os.path.join(RES, "sensing", "base")), reason="Exp 17 results not present")
def test_track_s_reproduces_exp17_jobs():
    """Legacy settings (ratio-3 library, T_r3): the runner gives Exp 17's per-job flags and reads."""
    r = runner.run_seq("S", "pcb", "ours", 1, n_jobs=150, max_aspect=3.0)
    z = np.load(os.path.join(RES, "sensing", "base", "chip01_ours.npz"))
    assert np.array_equal(r["ok"], z["met"][:150]) and np.array_equal(r["got"], z["got"][:150])
    assert np.allclose(r["t"], z["time"][:150])
    assert np.array_equal(np.cumsum(r["reads"]), z["reads"][:150])


@pytest.mark.skipif(not os.path.isdir(os.path.join(RES, "hidden_defects_jobs", "h0.05_c1_f5e-5")),
                    reason="Exp 25 per-job runs not present")
def test_track_d_reproduces_exp25_jobs():
    r = runner.run_seq("D", "h0.05_c1", "blacklist", 2, n_jobs=150, max_aspect=3.0)
    z = np.load(os.path.join(RES, "hidden_defects_jobs", "h0.05_c1_f5e-5", "chip02_blacklist.npz"))
    assert np.array_equal(r["ok"], z["met"][:150]) and np.allclose(r["t"], z["time"][:150])


def test_v1_sequence_run_uses_the_2to1_library_and_t_r2():
    d = ts.load("D", "h0.05_c1")
    r = runner.run_seq("D", "h0.05_c1", "counts", 0, n_jobs=20, max_aspect=2.0)
    D = np.ceil(1.5 * d["T_r2"][0][:20])
    assert np.array_equal(r["ok"], r["got"] & (r["t"] <= D))


def test_b_env_is_the_frozen_task():
    import gymnasium as gym
    d = ts.load("B", "soft_b0.30")
    env = runner.b_env("soft_b0.30", 5)
    assert isinstance(env, gym.Env)
    assert tuple(env.pos) == tuple(d["start"][5]) and tuple(env.goal) == tuple(d["goal"][5])
    assert env.max_steps == int(np.ceil(1.5 * d["least_steps"][5]))
