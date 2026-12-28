"""Droplet reshaping in Liang et al.'s simulator wrapper (Experiment 22, backlog A1)."""
import random

import numpy as np
import pytest

from medaroute import liang_env as le


@pytest.fixture(scope="module")
def mod():
    return le.load()


def test_shapes_keep_area_and_aspect():
    for h, w in le.SHAPES:
        assert abs(h * w - 49) <= 1
        assert max(h, w) / min(h, w) <= 2
    assert le.SHAPES[0] == (7, 7)


def test_footprint_size_centre_and_on_chip():
    W, L = 30, 60
    for h, w in le.SHAPES:
        for yc in range(3, W - 3):
            for xc in range(3, L - 3):
                y0, y1, x0, x1 = le.footprint(yc, xc, h, w, W, L)
                assert (y1 - y0 + 1, x1 - x0 + 1) == (h, w)
                assert 0 <= y0 and y1 < W and 0 <= x0 and x1 < L
                if y0 > 0 and y1 < W - 1:
                    assert int((y0 + y1) / 2) == yc
                if x0 > 0 and x1 < L - 1:
                    assert int((x0 + x1) / 2) == xc


def test_reshape_and_move_keep_area_and_stay_on_chip(mod):
    Shaped = le.shaped_droplet_class()
    rng = random.Random(0)
    W, L = 30, 60
    d = Shaped(10, 16, 20, 26)
    for _ in range(3000):
        a = rng.randrange(le.N_MOVES + len(le.SHAPES))
        d.move(a, W, L)
        h, w = d.size
        assert (h, w) == le.SHAPES[d.shape]
        assert 0 <= d.y_min and d.y_max < W and 0 <= d.x_min and d.x_max < L
        assert d.radius == le.R


def test_reshape_success_uses_new_footprint(mod):
    env = le.make_env(30, 60, 1, 0.0, seed=0)
    task = ([(15, 20)], [(15, 50)])
    le.set_task(env, task)
    le.enable_reshaping(env)
    env.m_health[:] = 1.0
    # wide 5 x 10 footprint around (15, 20) covers columns 16..25; kill its outer columns
    env.m_health[:, 16] = 0.0
    env.m_health[:, 25] = 0.0
    d = env.routing_manager.droplets[0]
    assert env.routing_manager.getMoveProb(d, env.m_health) == 1.0      # 7 x 7 is untouched
    k = le.SHAPES.index((5, 10))
    d.pending = k
    assert env.routing_manager.getMoveProb(d, env.m_health) == pytest.approx(0.8)
    d.pending = None
    maps = le.shape_prob_maps(env.m_health)
    assert maps[k, 15, 20] == pytest.approx(0.8) and maps[0, 15, 20] == 1.0
    # a reshape onto dead electrodes never succeeds; onto healthy ones always does
    env.m_health[:] = 0.0                    # 5 x 10 covers rows 13..17: all dead
    env.m_health[[12, 18], 17:24] = 1.0     # 7 x 7 (rows 12..18) keeps two live rows
    for _ in range(20):
        le.step_shaped(env, [le.N_MOVES + k])
        assert env.routing_manager.droplets[0].size == (7, 7)
    env.m_health[:] = 1.0
    le.step_shaped(env, [le.N_MOVES + k])
    assert env.routing_manager.droplets[0].size == (5, 10)
    assert (env.routing_manager.droplets[0].y_center, env.routing_manager.droplets[0].x_center) == (15, 20)


def test_prob_maps_match_their_move_probability(mod):
    env = le.make_env(30, 60, 1, 1.0, seed=3)
    rng = np.random.default_rng(0)
    env.m_health = rng.uniform(0.3, 1.0, (30, 60))
    maps = le.shape_prob_maps(env.m_health)
    Shaped = le.shaped_droplet_class()
    for _ in range(200):
        k = int(rng.integers(len(le.SHAPES)))
        yc, xc = int(rng.integers(3, 27)), int(rng.integers(3, 57))
        h, w = le.SHAPES[k]
        d = Shaped(*le.footprint(yc, xc, h, w, 30, 60))
        assert maps[k, yc, xc] == pytest.approx(env.routing_manager.getMoveProb(d, env.m_health))
    # 7 x 7 map agrees with the planner's own map inside the valid centre range
    assert np.allclose(maps[0, 3:27, 3:57], le.move_prob_map(env.m_health)[3:27, 3:57])


def _play(reshape, games=40):
    env = le.make_env(30, 60, 2, 1.0, seed=1)
    tasks = le.task_list(env, games, 1)
    random.seed(5)
    out = [le.run_episode(env, t, le.PlannerAgent(), reshape=reshape) for t in tasks]
    return out, env.m_usage.copy(), env.m_health.copy()


def test_no_change_when_reshaping_unused():
    """With reshaping enabled but only moves 0-7 chosen, games, wear and health are
    exactly those of their unchanged simulator."""
    a, ua, ha = _play(False)
    b, ub, hb = _play(True)
    assert a == b
    assert np.array_equal(ua, ub) and np.array_equal(ha, hb)


def test_shaped_cost_to_go_with_one_shape_equals_cost_to_go():
    """Experiment 52: over the 7 x 7 shape alone the (shape, centre) cost-to-go is the planner's own."""
    env = le.make_env(30, 60, 2, 1.0, seed=3)
    env.m_health = np.random.default_rng(0).uniform(0.2, 1.0, (30, 60))
    a = le.CostToGo(env.m_health, (12, 40))
    b = le.ShapedCostToGo(env.m_health, (12, 40), shapes=[0])
    fin = np.isfinite(a.V)
    assert np.array_equal(fin, np.isfinite(b.V[0]))
    assert np.allclose(a.V[fin], b.V[0][fin])
    c = le.ShapedCostToGo(env.m_health, (12, 40))
    assert np.all(c.V[0][fin] <= a.V[fin] + 1e-9)       # more actions never cost more


def test_shaped_planner_does_not_stall_by_reshaping():
    """Two droplets meeting head-on must not swap shapes in place until the step limit."""
    env = le.make_env(30, 60, 2, 0.5, seed=0)
    tasks = le.task_list(env, 100, 0)
    random.seed(5)
    out = [le.run_episode(env, t, le.ShapedPlannerAgent(), reshape=True) for t in tasks]
    assert np.mean([r["success"] for r in out]) >= 0.9


def test_windowed_planner_arrives_and_follows_their_rules():
    """Experiment 74: the windowed planner returns only their 8 moves and gets 2 droplets home on a fresh chip."""
    env = le.make_env(30, 60, 2, 0.5, seed=0)
    tasks = le.task_list(env, 30, 0)
    random.seed(5)
    pol = le.WindowedPlanner()
    seen = []

    class Spy:
        def reset(self, e):
            pol.reset(e)

        def act(self, e):
            a = pol.act(e)
            seen.extend(a)
            return a
    out = [le.run_episode(env, t, Spy()) for t in tasks]
    assert set(seen) <= set(range(8))
    assert np.mean([r["success"] for r in out]) >= 0.9
