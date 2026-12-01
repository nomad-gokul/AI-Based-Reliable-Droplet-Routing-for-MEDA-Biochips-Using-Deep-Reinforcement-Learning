import numpy as np

from medaroute.multi import execute_joint
from medaroute.rl_multi import Task, run_episode, planner_policy, candidate_plans, plan_features, N_PFEAT


def test_planner_policy_reproduces_experiment13_executor():
    """With the planner's own choices the learned controller's executor is Experiment 13's."""
    seed = 7_000_000 + 100_000 * 2 + 1000 * 20 + 1
    T = Task(seed, 2, 0.2)
    for d in range(3):
        a = run_episode(T, np.random.default_rng(d), planner_policy)
        b = execute_joint(T.chip, T.S, T.G, T.paths, T.budget, np.random.default_rng(d))
        assert a[0] == b[0]


def test_candidate_plans_and_features():
    T = Task(7_000_000 + 100_000 * 2 + 1000 * 20 + 2, 2, 0.2)
    c = candidate_plans(T)
    assert "cbs" in c and len(c) >= 2
    f = plan_features(T, c["cbs"], True)
    assert f.shape == (N_PFEAT,) and np.isfinite(f).all()
