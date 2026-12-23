"""Tests for medaroute/scoring.py (benchmark metrics, backlog item P2)."""
import csv
import os

import numpy as np
import pytest

from medaroute import scoring

ROOT = os.path.join(os.path.dirname(__file__), "..")
EXP24 = os.path.join(ROOT, "results", "multi_deadline", "per_task.csv")


def write_long(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["track", "setting", "task", "router", "ok", "t", "T"])
        w.writerows(rows)


def test_on_time_rule_matches_ceil_convention():
    d = {"ok": np.array([1, 1, 1, 0]), "t": np.array([14.0, 15.0, 16.0, 5.0]), "T": np.array([10.0] * 4)}
    # 1.5 * 10 = 15: v1.0 rule t <= 15, legacy multi-droplet rule t < 15; unsolved never on time
    assert scoring.on_time(d, 1.5).tolist() == [1, 1, 0, 0]
    assert scoring.on_time(d, 1.5, "<").tolist() == [1, 0, 0, 0]
    assert scoring.eventual(d).tolist() == [1, 1, 1, 0]


def test_paired_ratio_only_on_tasks_both_solved():
    a = {"ok": np.array([1, 1, 0]), "t": np.array([10.0, 30.0, 5.0])}
    b = {"ok": np.array([1, 0, 1]), "t": np.array([20.0, 10.0, 5.0])}
    r = scoring.paired_ratio(a, b)
    assert r[0] == 0.5 and np.isnan(r[1]) and np.isnan(r[2])


def test_bootstrap_identical_routers_give_zero():
    x = np.random.default_rng(1).integers(0, 2, 100).astype(float)
    p, lo, hi = scoring.bootstrap_diff([(x, x.copy())], n_boot=500)
    assert p == lo == hi == 0.0


def test_bootstrap_ci_covers_point_and_detects_clear_gap():
    rng = np.random.default_rng(2)
    a = (rng.random(400) < 0.8).astype(float)
    b = (rng.random(400) < 0.5).astype(float)
    p, lo, hi = scoring.bootstrap_diff([(a, b)], n_boot=2000)
    assert lo < p < hi and lo > 0


def test_load_rejects_unpaired_tasks(tmp_path):
    f = tmp_path / "r.csv"
    write_long(f, [["M", "s", 0, "A", 1, 10, 10], ["M", "s", 1, "A", 1, 10, 10],
                   ["M", "s", 0, "B", 1, 10, 10], ["M", "s", 2, "B", 1, 10, 10]])
    with pytest.raises(ValueError):
        scoring.load(str(f))


def test_score_small_example(tmp_path):
    f = tmp_path / "r.csv"
    rows = []
    for i in range(10):          # setting "m": A always on time; B on time on half, 2x slower when solved
        rows += [["M", "m", i, "A", 1, 10, 10], ["M", "m", i, "B", 1, 10 if i < 5 else 20, 10]]
    for i in range(10):          # setting "s": nobody on time, A delivers all, B delivers 3
        rows += [["M", "s", i, "A", 1, 50, 10], ["M", "s", i, "B", int(i < 3), 50, 10]]
    write_long(f, rows)
    ref, tiers, per, board = scoring.score(scoring.load(str(f)), "A", 1.5, n_boot=200)
    assert ref == "A" and tiers == {"m": "easy", "s": "stress"}
    B = next(r for r in board if r["router"] == "B")
    assert B["easy_on_time"] == 0.5 and B["stress_eventual"] == 0.3 and B["headline_on_time"] is None
    assert B["easy_on_time_vs_ref"][0] == pytest.approx(-0.5)
    pm = next(r for r in per if r["router"] == "B" and r["setting"] == "m")
    assert pm["paired_time_ratio"] == pytest.approx(2 ** 0.5)      # geometric mean of 1 x5 and 2 x5


@pytest.mark.skipif(not os.path.exists(EXP24), reason="Experiment 24 results not present")
def test_reproduces_experiment24_on_time_counts(tmp_path):
    long = tmp_path / "long.csv"
    scoring.wide_to_long(EXP24, str(long))
    data = scoring.load(str(long))
    with open(os.path.join(ROOT, "results", "multi_deadline", "on_time_by_deadline.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    assert rows, "on_time_by_deadline.csv is empty"
    checked = 0
    for r in rows:
        s = f"k{r['droplets']}_b{float(r['blockage']):.1f}"
        d = data[s][r["method"]]
        assert int(scoring.eventual(d).sum()) == int(r["eventual"])
        for slack in (1.5, 1.75, 2.0, 2.5, 3.0):
            assert int(scoring.on_time(d, slack, "<").sum()) == int(r[f"on_time_{slack}x"]), (s, r["method"], slack)
            checked += 1
    assert checked == 64 * 5
