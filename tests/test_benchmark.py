"""Benchmark suite checks: registry, interface, frozen tasks, executor."""
import numpy as np
import pytest

import medabench
from medabench import Router, register, get_router, available_routers, get_track, run_task
from medabench.api import Actuator, ChipView, legal_step, step_duration
from medabench.score import load_manifest, wilson
from medabench.tracks import make_single, make_lifetime, shapes_and_base
from medaroute.shapes import ShapeChip, FrontierChip, execute, plan


def test_builtin_routers_registered():
    for name in ("astar", "health-astar", "keszocze2017", "shiro2022", "hv-reshaping"):
        assert name in available_routers()
        r = get_router(name)
        assert r.name == name


def test_duplicate_name_rejected():
    class A(Router):
        name = "astar"
    with pytest.raises(ValueError):
        register(A)


@pytest.mark.parametrize("track", ["blockage-soft", "blockage-hard", "blockage-soft-elfar", "blockage-hard-elfar"])
def test_single_tasks_match_frozen_fingerprints(track):
    t = get_track(track)
    man = load_manifest(t)
    for li in (0, len(t.levels) - 1):
        for i in (0, 1, t.n - 1):
            assert make_single(t, li, i)[-1] == man["fingerprints"][str(li)][i]


@pytest.mark.parametrize("track", ["lifetime", "lifetime-elfar"])
def test_lifetime_chips_match_frozen_fingerprints(track):
    t = get_track(track)
    man = load_manifest(t)
    assert make_lifetime(t, t.chips[0], 1)[-1] == man["fingerprints"]["chips"][0]


def test_run_task_equals_reference_executor():
    """The benchmark executor reproduces medaroute.shapes.execute exactly."""
    t = get_track("blockage-soft-elfar")
    for li in (2, 5):
        for i in range(3):
            chip, s, g, (b_dl, _), seed, _ = make_single(t, li, i)
            path = plan(chip, s, g, "health_time", True)
            ref = execute(chip, s, path, b_dl, np.random.default_rng(seed + 1))
            got = run_task(get_router("hv-reshaping"), chip, s, g, b_dl, np.random.default_rng(seed + 1))
            assert (got.success, got.time, got.reshapes) == tuple(ref)


def test_view_hides_true_health():
    shapes, _ = shapes_and_base()
    h = np.full((10, 10), 0.77)
    chip = FrontierChip(h, shapes, bits=3)
    view = ChipView(chip)
    assert np.allclose(view.health, 0.75)            # 3-bit sensor reading
    assert not hasattr(view, "h")


def test_actuator_rejects_illegal_step_and_enforces_budget():
    shapes, base = shapes_and_base()
    chip = ShapeChip(np.ones((12, 12)), shapes)
    act = Actuator(chip, (0, 0, base), budget=5, rng=np.random.default_rng(0))
    with pytest.raises(ValueError):
        act.attempt((3, 3, base))                    # jumps three electrodes
    assert act.attempt((0, 1, base)) is True         # 3x4 droplet moving east takes 4 steps
    assert act.time == 4
    assert act.attempt((0, 2, base)) is None         # 4 more would exceed the budget of 5
    assert act.time == 5


def test_step_rules():
    shapes, base = shapes_and_base()
    assert step_duration(shapes, (0, 0, base), (1, 0, base)) == shapes[base][0]
    assert legal_step(shapes, (0, 0, base), (1, 1, base))
    assert not legal_step(shapes, (0, 0, base), (0, 0, base))


def test_online_router_interface():
    """A router that overrides route() and drives the droplet step by step."""
    class Greedy(Router):
        name = "test-greedy"

        def route(self, chip, start, goal, act):
            while act.state != goal:
                y, x, s = act.state
                v = (y + np.sign(goal[0] - y), x + np.sign(goal[1] - x), s)
                if act.attempt(tuple(int(k) for k in v)) is None:
                    return

    shapes, base = shapes_and_base()
    chip = ShapeChip(np.ones((20, 20)), shapes)
    r = run_task(Greedy(), chip, (0, 0, base), (8, 8, base), 1000, np.random.default_rng(0))
    assert r.success


def test_wilson_interval():
    lo, hi = wilson(150, 300)
    assert lo < 0.5 < hi and hi - lo < 0.12


# ------------------------------------------------------------------ several droplets
from medabench import MultiRouter, run_multi  # noqa: E402
from medabench.tracks import make_multi  # noqa: E402
from medaroute.multi import cbs, execute_joint  # noqa: E402


def test_multi_routers_registered_by_kind():
    multi = available_routers("multi")
    assert {"seq-health-astar", "seq-shiro2022", "seq-hv-reshaping", "joint-hv-reshaping"} <= set(multi)
    assert not set(multi) & set(available_routers("single"))


def test_multi_tasks_match_frozen_fingerprints():
    t = get_track("multi-droplet")
    man = load_manifest(t)
    for k in t.droplets:
        for li in (0, len(t.levels) - 1):
            for i in (0, t.n - 1):
                assert make_multi(t, k, li, i)[-1] == man["fingerprints"][f"{k}/{li}"][i]


def test_joint_router_reproduces_experiment_13_executor():
    """The joint router on the common executor equals medaroute.multi.execute_joint."""
    t = get_track("multi-droplet")
    router = get_router("joint-hv-reshaping")
    for i in range(3):
        chip, S, G, (b_dl, _), seed, _ = make_multi(t, 2, 0, i)
        paths = cbs(chip, S, G, "health_time", True)[0]
        ref = execute_joint(chip, S, G, paths, b_dl, np.random.default_rng(seed + 1),
                            replan=lambda st: cbs(chip, st, G, "health_time", True)[0])
        router.reset(t.name, i)
        ok, time_, _, merged = run_multi(router, chip, S, G, b_dl, np.random.default_rng(seed + 1))
        assert (ok, time_) == ref[:2] and not merged


def test_merging_two_droplets_fails_the_task():
    shapes, base = shapes_and_base()
    chip = ShapeChip(np.ones((20, 20)), shapes)

    class Reckless(MultiRouter):
        name = "reckless"

        def begin(self, chip, starts, goals, budget):
            pass

        def step(self, chip, act, t):
            y, x, s = act.pos[0]
            act.start(0, (y, x + 1, s))            # drives droplet 0 into droplet 1

    S = [(5, 2, base), (5, 8, base)]               # 3x4 droplets two electrodes apart
    ok, _, _, merged = run_multi(Reckless(), chip, S, [(5, 0, base), (5, 14, base)], 50,
                                 np.random.default_rng(0))
    assert merged and not ok


# ------------------------------------------------------------------ bioassays
def test_bioassay_pcr_matches_experiment_14_start():
    """The first PCR runs of hv-reshaping on chip 0 equal Experiment 14's success curve."""
    import os
    from medabench.bioassay import run_router_assay, ASSAYS, ROOT
    if not os.path.exists(os.path.join(ROOT, "data", "assays", os.path.basename(ASSAYS["pcr"]))):
        pytest.skip("bioassay files not downloaded (python -m medabench.score --track bioassay-pcr ...)")
    from medabench.tracks import make_bioassay
    t = get_track("bioassay-pcr")
    E, rng, dag, base, ideal, limit, fp = make_bioassay(t, 0)
    assert fp == load_manifest(t)["fingerprints"]["chips"][0]
    assert (ideal, limit) == (507, 761)
    router = get_router("hv-reshaping")
    curve = ""
    for _ in range(16):
        fin, tt = run_router_assay(router, E, rng, dag, E.chip.shapes, base)
        curve += "1" if fin and tt <= limit else "0"
    assert curve == "1111111111111100"
