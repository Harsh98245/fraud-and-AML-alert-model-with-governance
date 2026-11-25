"""Population stability and alert-rate drift monitoring."""

from __future__ import annotations

import numpy as np
import pandas as pd


def psi(reference: np.ndarray, current: np.ndarray, bins: int = 10) -> float:
    """Calculate Population Stability Index between two numeric samples."""
    reference = np.asarray(reference, dtype=float)
    current = np.asarray(current, dtype=float)
    reference = reference[np.isfinite(reference)]
    current = current[np.isfinite(current)]
    if len(reference) == 0 or len(current) == 0:
        return 0.0
    quantiles = np.linspace(0, 100, bins + 1)
    edges = np.unique(np.percentile(reference, quantiles))
    if len(edges) == 1:
        return 0.0
    edges = np.concatenate([[-np.inf], edges[1:-1], [np.inf]])
    expected = np.histogram(reference, bins=edges)[0].astype(float)
    actual = np.histogram(current, bins=edges)[0].astype(float)
    expected = np.clip(expected / max(expected.sum(), 1), 1e-6, None)
    actual = np.clip(actual / max(actual.sum(), 1), 1e-6, None)
    return float(np.sum((actual - expected) * np.log(actual / expected)))


def feature_psi(reference: pd.DataFrame, current: pd.DataFrame, features: list[str], bins: int = 10) -> pd.DataFrame:
    """Calculate PSI for every requested feature."""
    rows = []
    for feature in features:
        rows.append({"feature": feature, "psi": psi(reference[feature].to_numpy(), current[feature].to_numpy(), bins)})
    return pd.DataFrame(rows)


def status_for_psi(value: float, stable: float = 0.10, alert: float = 0.25) -> str:
    """Map a PSI value to green, amber, or red status."""
    if value < stable:
        return "green"
    if value < alert:
        return "amber"
    return "red"
