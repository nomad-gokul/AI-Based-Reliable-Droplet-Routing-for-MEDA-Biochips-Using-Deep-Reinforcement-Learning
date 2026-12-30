"""Benchmark suite checks: registry, interface, frozen tasks, executor."""
import os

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


# ------------------------------------------------------------------ learned routers
def test_learned_routers_registered():
    assert "elfar2023" in available_routers("single")
    assert "liang2021" in available_routers("multi")


def test_elfar_multi_step_reach():
    from medabench.learned import elfar_reach, BASE
    st = (10, 10, BASE)                                    # 3x4 droplet: reliable distance 1 down, 2 across
    assert elfar_reach(st, (20, 20, BASE), (0, 1)) == 2
    assert elfar_reach(st, (20, 11, BASE), (0, 1)) == 1   # never past the goal
    assert elfar_reach(st, (20, 20, BASE), (1, 0)) == 1
    assert elfar_reach(st, (20, 20, BASE), (1, 1)) == 1
    assert elfar_reach(st, (0, 0, BASE), (0, 1)) == 1     # moving away: one electrode


def test_training_envs_are_seeded():
    from medabench.learned import ElfarEnv, LiangEnv
    for Env in (ElfarEnv, LiangEnv):
        runs = []
        for _ in range(2):
            e = Env()
            obs, _ = e.reset(seed=3)
            total = 0.0
            for a in [0, 1, 2, 3, 4, 5, 6, 7] * 5:
                obs, r, done, trunc, _ = e.step(a)
                total += r
                if done or trunc:
                    break
            runs.append((obs.sum(), total))
        assert obs.shape == (3, 30, 30)
        assert runs[0] == runs[1]


def _have_models():
    import os
    from medabench.learned import MODEL_DIR
    try:
        import torch  # noqa: F401
        import stable_baselines3  # noqa: F401
    except ImportError:
        return False
    return all(os.path.exists(os.path.join(MODEL_DIR, f"{n}.pt")) for n in ("elfar2023", "liang2021"))


def test_learned_routers_run_on_tracks():
    """Both trained policies load and run on frozen tasks; liang2021 never merges droplets."""
    if not _have_models():
        pytest.skip("PyTorch, Stable-Baselines3 or the trained models are missing")
    from medabench.tracks import make_single, make_multi
    router = get_router("elfar2023")
    for name in ("blockage-soft", "blockage-hard-elfar"):
        chip, s, g, (b_dl, _), seed, _ = make_single(get_track(name), 0, 0)
        r = run_task(router, chip, s, g, b_dl, np.random.default_rng(seed + 1))
        assert 0 < r.time <= b_dl and r.reshapes == 0
    router = get_router("liang2021")
    for i in range(3):
        chip, S, G, (_, b_nd), seed, _ = make_multi(get_track("multi-droplet"), 3, 0, i)
        router.reset("multi-droplet", i)
        ok, t, rs, merged = run_multi(router, chip, S, G, b_nd, np.random.default_rng(seed + 1))
        assert not merged and rs == 0


# ---------------------------------------------------------------- v1.0 2:1 tracks (Experiment 34)
TWO_TO_ONE = {"V-soft": "blockage-soft", "V-hard": "blockage-hard", "V-soft-elfar": "blockage-soft-elfar",
              "V-hard-elfar": "blockage-hard-elfar", "A-pcr": "bioassay-pcr", "A-invitro": "bioassay-invitro",
              "A-protein": "bioassay-protein", "L-simple": "lifetime", "L-elfar": "lifetime-elfar"}


@pytest.mark.parametrize("new,old", sorted(TWO_TO_ONE.items()))
def test_two_to_one_tracks_keep_the_legacy_tasks(new, old):
    """A 2:1 track has the legacy track's chips and tasks, with only 3x4 and 4x3 droplet shapes."""
    from medabench.tracks import shapes_and_base
    t, l = get_track(new), get_track(old)
    assert t.aspect == 2.0 and l.aspect == 3.0
    assert shapes_and_base(t.aspect)[0] == [(3, 4), (4, 3)]
    if t.kind == "single":
        man = load_manifest(t)
        a, b = make_single(t, 0, 0), make_single(l, 0, 0)
        assert np.array_equal(a[0].h, b[0].h) and a[1][:2] == b[1][:2] and a[2][:2] == b[2][:2]
        assert a[-1] == man["fingerprints"]["0"][0]
        assert a[3][0] >= b[3][0]                    # fewer shapes: the least time can only grow
    elif t.kind == "lifetime":
        assert make_lifetime(t, t.chips[0], 1)[-1] == load_manifest(t)["fingerprints"]["chips"][0]


def test_learned_routers_run_on_two_to_one_tracks():
    """The learned routers read droplet shapes from the chip, so they also run with the 2:1 library."""
    if not _have_models():
        pytest.skip("PyTorch, Stable-Baselines3 or the trained models are missing")
    router = get_router("elfar2023")
    for name in ("V-soft", "V-hard-elfar"):
        chip, s, g, (b_dl, _), seed, _ = make_single(get_track(name), 0, 0)
        r = run_task(router, chip, s, g, b_dl, np.random.default_rng(seed + 1))
        assert 0 < r.time <= b_dl and r.reshapes == 0


# ---------------------------------------------------------------- research variants (Experiments 37-49)
def test_midpoint_router_equals_plain_with_exact_health():
    """With exact health (mean model, or a frontier chip with an exact sensor) the bin-midpoint router
    plans exactly as our router."""
    for name in ("V-soft", "V-hard-elfar-exact"):
        chip, s, g, (b_dl, _), seed, _ = make_single(get_track(name), 2, 3)
        a = get_router("hv-reshaping").plan(ChipView(chip), s, g, b_dl)
        b = get_router("hv-reshaping-mid").plan(ChipView(chip), s, g, b_dl)
        assert a == b


def test_unit_speed_track_has_unit_durations():
    t = get_track("V-soft-unit")
    chip, s, g, (b_dl, b_nd), seed, _ = make_single(t, 0, 0)
    assert all(d == 1 for _, d, _ in chip.transitions(s, True))
    r = run_task(get_router("astar"), chip, s, g, b_nd, np.random.default_rng(seed + 1))
    assert r.success and r.time <= b_nd


def test_sensor_bits_and_slack_variants():
    assert get_track("V-hard-elfar-b1").bits == 1 and get_track("V-hard-elfar").bits == 3
    assert get_track("A-pcr-2x").slack == 2.0 and get_track("A-pcr").slack == 1.5
    a = make_single(get_track("V-hard-elfar-b1"), 0, 0)[0]
    assert set(np.unique(a.obs)) <= {0.0, 0.5, 1.0}


def test_deadline_dp_bounds_fixed_routes():
    """Experiment 56: the deadline-aware DP value is at least every planner's exact on-time probability."""
    import math
    import sys as _sys
    _sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "experiments"))
    import dataclasses
    import exp56_deadline_optimum as e56
    from medabench.tracks import TRACKS
    e56.TRACKS["_t"] = dataclasses.replace(TRACKS["V-hard"], n=4)
    out = e56.job(("_t", 3))
    assert np.all(out[:-1] <= out[-1] + 1e-9)
    assert out[-1].max() > 0


def test_plan_on_time_matches_single_droplet_value():
    """Experiment 61: the joint plan's exact on-time value for one droplet is the single-route value."""
    import math
    import sys as _sys
    _sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "experiments"))
    from exp56_deadline_optimum import on_time_prob
    from medabench.multi import _plan_on_time
    from medabench.api import step_duration as _sd
    chip, s, g, (b_dl, _), seed, _ = make_single(get_track("V-soft"), 3, 0)
    path = plan(chip, s, g, "health_time", True)
    steps, t, cur = [], 0, s
    for v, d, _ in path:
        steps.append((cur, v, t, t + d))
        t, cur = t + d, v
    D = 40
    assert _plan_on_time(chip, [s], [steps], D) == pytest.approx(on_time_prob(chip, s, path, D))


def test_die_option_uses_its_own_executor_stream():
    """--die d (Experiment 122): die 0 is the v1.0 run; die 1 uses seed + 1 + 10,000,000."""
    import numpy as np
    from medabench import score as sc, get_router
    from medabench.api import run_task
    from medabench.tracks import TRACKS, make_single
    tr = TRACKS["V-hard"]
    old = sc.DIE
    try:
        for die in (0, 1):
            sc.DIE = die
            out = sc._single_level(("hv-reshaping", "V-hard", 3, 4))
            for i in range(4):
                chip, s, g, (b_dl, b_nd), seed, _ = make_single(tr, 3, i)
                R = get_router("hv-reshaping")
                R.reset(tr.name, 3 * 10_000 + i)
                r = run_task(R, chip, s, g, b_nd, np.random.default_rng(seed + 1 + 10_000_000 * die))
                assert out[1, i] == r.success and out[2, i] == r.time
    finally:
        sc.DIE = old


def test_executor_durations_match_the_chip():
    """Every executor charges the duration the chip's own transitions give, with every move rule (Experiment 299)."""
    import numpy as np
    from medabench.api import chip_step_duration, ChipView
    from medaroute.shapes import ShapeChip, shape_library
    shapes = shape_library(12)
    for rules in ({}, {"diag_sum": True}, {"reshape_one": True}, {"move_overhead": 6}, {"move_overhead": -1},
                  {"reshape_mult": 2}, {"unit_speed": True}, {"diag_sum": True, "move_overhead": 2}):
        chip = ShapeChip(np.ones((20, 20)), shapes)
        for k, v in rules.items():
            setattr(chip, k, v)
        for st in [(5, 5, s) for s in range(len(shapes))]:
            for nxt, dur, _ in chip.transitions(st):
                assert chip_step_duration(chip, st, nxt) == dur, (rules, st, nxt)
                assert chip_step_duration(ChipView(chip), st, nxt) == dur, (rules, st, nxt)
