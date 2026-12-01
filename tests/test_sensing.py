import numpy as np

from medaroute.sensing import Belief, TrueChip, Router, frontier_sets, lambda_bins, run_job
from medaroute.shapes import shape_library


def test_prior_bins_cover_published_range():
    lam = lambda_bins(K=16)
    assert np.all(np.diff(lam) > 0)
    assert -np.log(0.7) / 800 <= lam[0] and lam[-1] <= -np.log(0.5) / 500


def test_reads_charge_electrodes_and_shrink_uncertainty():
    rng = np.random.default_rng(1)
    chip = TrueChip(10, rng, fault_rate=0.0, omega=1.0)
    chip.n[:] = 900.0
    B = Belief(10, lambda_bins(), 0.0, bits=3)
    B.n[:] = 900.0
    sd0 = B.std().mean()
    m = np.zeros((10, 10), bool); m[2:5, 2:5] = True
    q = chip.read(m, 3)
    B.charge(*np.nonzero(m), 1.0)
    B.observe_read(m, q)
    assert chip.reads == 9 and np.all(chip.n[m] == 901.0)
    assert B.std()[m].mean() < 0.6 * sd0
    # posterior mean within one quantisation step of the truth
    assert np.all(np.abs(B.mean()[m] - chip.D()[m]) <= 1 / 8 + 1e-9)


def test_move_failures_lower_belief_of_frontier():
    B = Belief(8, lambda_bins(), 1e-4, bits=2)
    B.n[:] = 500.0
    before = B.mean()[2:5, 5].mean()
    sets = frontier_sets(shape_library(12), (2, 1, 1), (2, 2, 1))   # 3x4 droplet moving east
    for _ in range(4):
        B.observe_move(sets, False)
    assert B.mean()[2:5, 5].mean() < before
    assert abs(B.mean()[0, 0] - B.mean()[7, 7]) < 1e-12     # others untouched


def test_frontier_sets_match_shape_geometry():
    shapes = shape_library(12)
    (ys, xs), = frontier_sets(shapes, (0, 0, 1), (0, 1, 1))       # 3x4 east
    assert list(xs) == [4, 4, 4] and list(ys) == [0, 1, 2]
    assert len(frontier_sets(shapes, (2, 2, 1), (3, 3, 1))) == 2   # diagonal: two sets


def test_job_runs_for_every_policy():
    shapes = shape_library(12)
    for pol in ("oracle", "blind", "none", "full_step", "full_job", "periodic", "ours", "route_all", "random"):
        chip = TrueChip(16, np.random.default_rng(0), 5e-5, 1.0)
        r = Router(pol, 16, shapes, lambda_bins(), 5e-5, 2)
        met, got, t = run_job(r, chip, (0, 0, 1), (12, 11, 1), 40, 400, np.random.default_rng(0))
        assert got and t > 0
        if pol in ("full_job", "full_step"):
            assert chip.reads >= 256
        if pol in ("oracle", "blind", "none"):
            assert chip.reads == 0
