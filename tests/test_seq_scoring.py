"""Tests for the sequence-track scorer (backlog P2b): definitions, pairing checks, and exact
reproduction of the stored Experiment 11 and 17 numbers through the long format."""
import csv
import json
import os
import re

import numpy as np
import pytest

from medaroute import seq_scoring as sq

ROOT = os.path.join(os.path.dirname(__file__), "..", "results")


def _write(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(sq.JOB_FIELDS)
        w.writerows(rows)


def test_first_fail_and_life():
    ok = np.array([1, 1, 1, 0, 1, 0, 0, 0, 0, 0], bool)
    assert sq.first_fail(ok) == 3
    assert sq.first_fail(np.ones(7, bool)) == 7
    # window 4, level 0.5: windows of successes 3,3,2,1,1,0,0 -> first below 2 is index 3 -> 3 + 4
    assert sq.usable_life(ok, window=4, level=0.5) == 7
    assert sq.usable_life(np.ones(10, bool), window=4) == 10


def test_identical_routers_give_zero_and_mismatch_is_refused(tmp_path):
    rng = np.random.default_rng(0)
    rows = []
    for c in range(5):
        ok = rng.random(30) < 0.6
        for n in ("a", "b"):
            rows += [["S", "x", c, n, j, int(ok[j]), 1, 10, 2] for j in range(30)]
    p = tmp_path / "j.csv"
    _write(p, rows)
    ref, per, pooled = sq.score(sq.load(p), "a", n_boot=500)
    b = next(r for r in pooled if r["router"] == "b")
    assert b["on_time_vs_ref"] == (0.0, 0.0, 0.0) and b["reads_per_job"] == 2.0
    _write(p, rows + [["S", "x", 0, "c", j, 1, 1, 10, 0] for j in range(29)])
    with pytest.raises(ValueError):
        sq.score(sq.load(p), "a", n_boot=10)


def test_chip_bootstrap_finds_clear_gap(tmp_path):
    rows = []
    for c in range(8):
        for j in range(40):
            rows.append(["S", "x", c, "good", j, 1, 1, 1, 0])
            rows.append(["S", "x", c, "bad", j, int(j % 2), 1, 1, 0])
    p = tmp_path / "j.csv"
    _write(p, rows)
    _, _, pooled = sq.score(sq.load(p), "good", n_boot=500)
    bad = next(r for r in pooled if r["router"] == "bad")
    assert bad["on_time_vs_ref"] == pytest.approx((-0.5, -0.5, -0.5))


@pytest.mark.skipif(not os.path.isdir(os.path.join(ROOT, "sensing", "base")), reason="Exp 17 results not present")
def test_reproduces_exp17_runs_and_summary(tmp_path):
    tags = ["base", "omega0", "defects5"]
    jobs, end = tmp_path / "j.csv", tmp_path / "e.csv"
    sq.exp17_to_long(os.path.join(ROOT, "sensing"), jobs, end, tags=tags)
    data = sq.load(jobs, end)
    checked = 0
    for tag in tags:
        for line in open(os.path.join(ROOT, "sensing", tag, "runs.jsonl")):
            r = json.loads(line)
            m = sq.chip_metrics(data[tag][r["policy"]][r["chip"]])
            assert m["on_time"] == pytest.approx(r["met"]) and m["eventual"] == pytest.approx(r["got"])
            assert m["reads_per_job"] * len(data[tag][r["policy"]][r["chip"]]["ok"]) == pytest.approx(r["reads"])
            checked += 1
    assert checked >= 100
    # usable life column of the stored SUMMARY.md, section "base"
    text = open(os.path.join(ROOT, "sensing", "SUMMARY.md")).read().split("## base\n")[1].split("## ")[0]
    _, per, _ = sq.score(data, "ours", settings=["base"], n_boot=10)
    life = {r["router"]: r for r in per}
    for pol, met, lf in re.findall(r"^\| (\w+) \| \d+ \| ([\d.]+) \| (\d+) \|", text, re.M):
        assert life[pol]["on_time"] == pytest.approx(float(met), abs=5.01e-4)   # SUMMARY.md prints 3 digits
        assert f"{life[pol]['life']:.0f}" == lf


@pytest.mark.skipif(not os.path.isdir(os.path.join(ROOT, "lifetime_wear")), reason="Exp 11 results not present")
def test_reproduces_exp11_chip_tables(tmp_path):
    jobs, end = tmp_path / "j.csv", tmp_path / "e.csv"
    folders = [os.path.join(ROOT, "lifetime_wear"), os.path.join(ROOT, "lifetime_wear_elfar")]
    n = sq.exp11_to_long(folders, jobs, end)
    data = sq.load(jobs, end)
    checked = 0
    for d in folders:
        tag = os.path.basename(d)
        for f in os.listdir(d):
            if not re.fullmatch(r"chip\d+\.csv", f):
                continue
            for r in csv.DictReader(open(os.path.join(d, f))):
                x = data[tag][r["method"]][int(r["chip"])]
                assert x["ok"].mean() == pytest.approx(float(r["success"]), abs=5e-4)
                assert sq.first_fail(x["ok"]) == int(r["tasks_before_first_failure"])
                assert x["ok"][-500:].mean() == pytest.approx(float(r["success_last_500"]), abs=5e-4)
                assert x["dead"] == int(r["dead_electrodes"])
                checked += 1
    assert checked == n and n >= 40
