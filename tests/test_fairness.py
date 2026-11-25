import pandas as pd

from fraudaml.fairness import fairness_metrics


def test_fairness_ratios_are_computed():
    frame = pd.DataFrame({
        "group": ["A", "A", "B", "B", "B", "B"],
        "is_fraud": [1, 0, 1, 0, 0, 0],
        "alert": [1, 0, 1, 0, 1, 0],
    })
    metrics = fairness_metrics(frame, "group", "is_fraud", "alert")
    assert set(metrics["group"]) == {"A", "B"}
    assert (metrics["alert_rate"] >= 0).all()
