import numpy as np

from fraudaml.threshold import select_cost_threshold


def test_threshold_selects_toy_cost_minimum():
    y = np.array([0, 0, 1, 1])
    scores = np.array([0.1, 0.2, 0.8, 0.9])
    amounts = np.array([100, 100, 100, 100])
    threshold, curve = select_cost_threshold(y, scores, amounts, 10, 0.05, 50)
    assert threshold in curve["threshold"].to_numpy()
    assert curve.loc[curve["cost"].idxmin(), "threshold"] == threshold
