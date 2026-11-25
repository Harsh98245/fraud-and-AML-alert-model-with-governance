import numpy as np

from fraudaml.drift import psi


def test_psi_identical_is_near_zero():
    values = np.random.default_rng(1).normal(size=1000)
    assert psi(values, values) < 0.01


def test_psi_detects_shift():
    reference = np.random.default_rng(1).normal(size=10000)
    current = np.random.default_rng(2).normal(loc=3, size=10000)
    assert psi(reference, current) > 0.25
