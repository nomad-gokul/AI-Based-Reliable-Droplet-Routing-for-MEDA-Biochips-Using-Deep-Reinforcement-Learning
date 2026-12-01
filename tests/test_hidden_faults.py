import numpy as np

from medaroute.shapes import shape_library
from medaroute.sensing import lambda_bins
from medaroute.hidden_faults import HiddenChip, DefectRouter


def test_hidden_defects_read_as_healthy_but_are_dead():
    chip = HiddenChip(12, np.random.default_rng(0), hidden=0.1, fault_rate=0)
    assert chip.hidden.sum() > 0
    D = chip.D()
    assert np.all(D[chip.hidden] == 0)
    q = chip.read(chip.hidden, bits=2)
    assert np.all(q == 3)                      # fresh electrodes read as fully healthy


def test_failures_raise_defect_belief_only_on_the_frontier():
    shapes = shape_library(12)
    s = shapes.index((3, 4))
    r = DefectRouter("ours", 12, shapes, lambda_bins(K=8, samples=20_000), 0.0, 2, prior=0.05)
    chip = HiddenChip(12, np.random.default_rng(1), hidden=0.0, fault_rate=0)
    u, v = (4, 4, s), (4, 5, s)                # move right: frontier = column 8, rows 4-6
    for _ in range(5):
        r.after_attempt(chip, u, v, 4, False)
    assert np.all(r.pd[4:7, 8] > 0.3)
    mask = np.ones_like(r.pd, bool); mask[4:7, 8] = False
    assert np.allclose(r.pd[mask], 0.05)
    for _ in range(10):
        r.after_attempt(chip, u, v, 4, True)
    assert np.all(r.pd[4:7, 8] < 0.05)
