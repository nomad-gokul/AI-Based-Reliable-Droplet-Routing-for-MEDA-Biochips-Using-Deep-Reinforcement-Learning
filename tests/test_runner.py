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


@pytest.mark.parametrize("model,folder", [("simple", "lifetime_wear"), ("elfar", "lifetime_wear_elfar")])
def test_track_l_reproduces_exp11_jobs(model, folder):
    """Legacy settings: the runner gives Experiment 11's per-job results (first 120 jobs, chip 2,
    fixed-shape health-aware A* and health- and velocity-aware reshaping)."""
    from medaroute import lifetime_wear as lw
    f = os.path.join(RES, folder, "chip2_curves.npz")
    if not os.path.isfile(f):
        pytest.skip("Exp 11 results not present")
    z = np.load(f)
    for m in (0, 2):
        r = runner.run_seq("L", model, lw.METHODS[m], 2, n_jobs=120, max_aspect=3.0)
        assert np.array_equal(r["ok"], z[f"m{m}"][:120]), (model, m)


LIANG_GAMES = os.environ.get("MEDA_LIANG_GAMES", r"C:\Users\Gokul\meda-liang\results\liang_benchmark\games.csv")


@pytest.mark.skipif(not os.path.isfile(LIANG_GAMES), reason="Exp 21 games.csv not present")
@pytest.mark.skipif(not os.path.isfile(os.path.join(os.path.dirname(__file__), "..", "data", "liang_meda_env", "meda.py")),
                    reason="Liang et al.'s meda.py not present")
def test_track_lg_reproduces_exp21_games():
    rows = [r for r in csv.DictReader(open(LIANG_GAMES))
            if r["agents"] == "2" and r["degrade"] == "1.0" and r["chip"] == "3"]
    for m in runner.LG_ROUTERS:
        st = [r for r in rows if r["method"] == m][:25]
        r = runner.run_LG("n2_d1.0", m, 3, n_games=25)
        assert np.array_equal(r["ok"], np.array([int(x["clean"]) for x in st], bool)), m
        assert np.array_equal(r["t"], np.array([int(x["steps"]) for x in st], float)), m


@pytest.mark.skipif(not os.path.isfile(os.path.join(RES, "reshaping", "reshaping_results_hard.csv")),
                    reason="Exp 9 results not present")
def test_track_r_reproduces_exp9():
    rows = runner.run_R("hard_b0.15")
    st = list(csv.DictReader(open(os.path.join(RES, "reshaping", "reshaping_results_hard.csv"))))
    for name in ("A*", "Reshaping A*", "Health-aware reshaping A*"):
        rr = [x for x in rows if x[3] == name]
        d = {"ok": np.array([x[4] for x in rr]), "t": np.array([x[5] for x in rr], float),
             "T": np.array([max(x[6], 1) for x in rr], float)}
        s = next(x for x in st if x["method"] == name and abs(float(x["blockage"]) - 0.15) < 1e-9)
        assert int(scoring.on_time(d, 1.5, "<=").sum()) == int(s["success_deadline"])
        assert int(d["ok"].sum()) == int(s["success_no_deadline"])


@pytest.mark.skipif(not os.path.isfile(os.path.join(RES, "rl_multi", "k4_s30", "test_results.jsonl")),
                    reason="Exp 20 results not present")
def test_track_ml_reproduces_exp20_joint_baseline():
    import json
    stored = {json.loads(l)["task"]: json.loads(l) for l in open(os.path.join(RES, "rl_multi", "k4_s30", "test_results.jsonl"))}
    for j in (0, 2):
        v = runner.exp20_joint_baseline("k4_s30_b0.30", j)
        assert v == pytest.approx(stored[f"k4_b0.3_s{j}.pkl"]["Joint plan (Exp 13)"], abs=1e-12)
    rows = runner.run_ML("k4_s30_b0.30", idx=[0])
    assert len(rows) == 4 and all(r[6] > 0 for r in rows)


@pytest.mark.skipif(not os.path.isdir(runner.PPO_MODELS), reason="Exp 7 PPO models not present")
@pytest.mark.skipif(not os.path.isfile(os.path.join(RES, "health_ppo", "runs_final.csv")), reason="Exp 7 results not present")
def test_ppo_agents_reproduce_exp7_on_soft12():
    """Includes the deadline-aware ego agent, which must also be run with the real deadline."""
    ag = {k: v for k, v in runner.PPO_AGENTS.items() if k.endswith("seed 0")}
    rows = runner.run_B_agents("soft12_b0.90", agents=ag)
    lab = {"nohealth": "PPO (no health)", "health": "PPO (health map)", "ego_bc": "Health-aware PPO (warm start)"}
    st = [r for r in csv.DictReader(open(os.path.join(RES, "health_ppo", "runs_final.csv")))
          if abs(float(r["blockage"]) - 0.9) < 1e-9 and r["seed"] == "0"]
    assert len(st) == 3
    for r in st:
        name = f"{lab[r['variant']]}, seed 0"
        rr = [x for x in rows if x[3] == name]
        d = {"ok": np.array([x[4] for x in rr]), "t": np.array([x[5] for x in rr], float),
             "T": np.array([x[6] for x in rr], float)}
        assert int(scoring.on_time(d, 1.5, "<=").sum()) == int(r["success_deadline"]), name
        assert int(d["ok"].sum()) == int(r["success_no_deadline"]), name
