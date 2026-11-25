"""Cost-based alert threshold selection."""

from __future__ import annotations

import numpy as np
import pandas as pd


def sweep_thresholds(y_true: np.ndarray, scores: np.ndarray, amounts: np.ndarray, review_cost: float, missed_fraction: float, fixed_cost: float) -> pd.DataFrame:
    """Calculate expected cost for many thresholds."""
    rows = []
    thresholds = np.unique(np.clip(scores, 1e-9, 1 - 1e-9))[::max(1, len(scores) // 500)]
    thresholds = np.unique(np.concatenate([[0.0], thresholds, [1.0]]))
    for threshold in thresholds:
        predicted = scores >= threshold
        false_alert = predicted & (y_true == 0)
        missed = (~predicted) & (y_true == 1)
        cost = false_alert.sum() * review_cost + missed.sum() * (amounts[missed] * missed_fraction + fixed_cost).sum()
        true_alert = predicted & (y_true == 1)
        cost += true_alert.sum() * review_cost
        rows.append({"threshold": float(threshold), "cost": float(cost), "alert_count": int(predicted.sum()), "alert_rate": float(predicted.mean())})
    return pd.DataFrame(rows)


def select_cost_threshold(y_true: np.ndarray, scores: np.ndarray, amounts: np.ndarray, review_cost: float, missed_fraction: float, fixed_cost: float) -> tuple[float, pd.DataFrame]:
    """Choose the threshold with the minimum swept cost."""
    curve = sweep_thresholds(y_true, scores, amounts, review_cost, missed_fraction, fixed_cost)
    chosen = curve.loc[curve["cost"].idxmin()]
    return float(chosen["threshold"]), curve


def apply_capacity_constraint(y_true: np.ndarray, scores: np.ndarray, amounts: np.ndarray, review_cost: float, missed_fraction: float, fixed_cost: float, capacity_per_day: int, days: int) -> tuple[float, pd.DataFrame]:
    """Choose the lowest-cost threshold while respecting an alert capacity."""
    curve = sweep_thresholds(y_true, scores, amounts, review_cost, missed_fraction, fixed_cost)
    max_alerts = capacity_per_day * max(days, 1)
    feasible = curve[curve["alert_count"] <= max_alerts]
    if feasible.empty:
        feasible = curve.nsmallest(1, "alert_count")
    chosen = feasible.loc[feasible["cost"].idxmin()]
    return float(chosen["threshold"]), curve
