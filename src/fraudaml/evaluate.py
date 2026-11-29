"""Model metrics and plot generation."""

from __future__ import annotations

import matplotlib.pyplot as plt
from sklearn.metrics import average_precision_score, precision_score, recall_score, roc_auc_score
import pandas as pd
import numpy as np


def metrics_table(y_true, scores) -> dict:
    """Calculate portfolio-safe ranking and alert metrics."""
    k = min(100, len(scores))
    cut = np.sort(np.asarray(scores))[::-1][k - 1] if k else 1.0
    return {
        "pr_auc": float(average_precision_score(y_true, scores)),
        "roc_auc": float(roc_auc_score(y_true, scores)),
        "precision_at_100": float(precision_score(y_true, np.asarray(scores) >= cut, zero_division=0)),
        "alert_recall_at_100": float(recall_score(y_true, np.asarray(scores) >= cut, zero_division=0)),
    }


def plot_pr_curve(y_true, scores, path: str) -> None:
    """Draw and save a precision-recall curve."""
    from sklearn.metrics import PrecisionRecallDisplay
    PrecisionRecallDisplay.from_predictions(y_true, scores)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def plot_cost_curve(curve: pd.DataFrame, chosen_threshold: float, path: str) -> None:
    """Draw and save the threshold cost curve."""
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(curve["threshold"], curve["cost"])
    chosen = curve.iloc[(curve["threshold"] - chosen_threshold).abs().argmin()] if len(curve) else None
    if chosen is not None:
        ax.scatter([chosen_threshold], [chosen["cost"]], color="red", zorder=5, label="chosen")
    ax.set_xlabel("Threshold")
    ax.set_ylabel("Expected cost")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
