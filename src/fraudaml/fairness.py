"""Group-level fairness metrics and ratio checks."""

from __future__ import annotations

import pandas as pd


def fairness_metrics(frame: pd.DataFrame, group_column: str, label_column: str, alert_column: str) -> pd.DataFrame:
    """Calculate alert rate, FPR, TPR, and ratios for each group."""
    rows = []
    for group, subset in frame.groupby(group_column, dropna=False):
        positives = subset[label_column] == 1
        negatives = subset[label_column] == 0
        alert_rate = subset[alert_column].mean()
        tpr = subset.loc[positives, alert_column].mean() if positives.any() else 0.0
        fpr = subset.loc[negatives, alert_column].mean() if negatives.any() else 0.0
        rows.append({"group": str(group), "alert_rate": float(alert_rate), "false_positive_rate": float(fpr), "true_positive_rate": float(tpr)})
    metrics = pd.DataFrame(rows)
    for column in ["alert_rate", "false_positive_rate", "true_positive_rate"]:
        best = metrics[column].max()
        metrics[column + "_ratio"] = metrics[column] / best if best else 0.0
    return metrics


def flag_fairness(metrics: pd.DataFrame, minimum: float = 0.8, maximum: float = 1.25) -> pd.DataFrame:
    """Add a flag where a fairness ratio leaves the accepted band."""
    ratio_columns = [column for column in metrics.columns if column.endswith("_ratio")]
    metrics = metrics.copy()
    metrics["flagged"] = metrics[ratio_columns].apply(lambda row: any((row < minimum) | (row > maximum)), axis=1)
    return metrics


def plain_finding(metrics: pd.DataFrame) -> str:
    """Write a short plain-English fairness finding."""
    flagged = metrics[metrics.get("flagged", pd.Series(False, index=metrics.index))] if "flagged" in metrics else pd.DataFrame()
    if flagged.empty:
        return "No synthetic group ratio falls outside the configured band."
    names = ", ".join(flagged["group"].astype(str))
    return f"Synthetic review: ratios outside the band were found for {names}."
