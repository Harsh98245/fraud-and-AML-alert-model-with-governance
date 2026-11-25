"""Plain-English SHAP and feature contribution explanations."""

from __future__ import annotations

import pandas as pd


def translate_feature(feature: str, values: dict) -> str:
    """Translate a feature name and value into a short analyst sentence."""
    value = values.get(feature)
    translations = {
        "amount_ratio": f"Amount is {value:.1f}x the customer's usual amount" if isinstance(value, (int, float)) else "Amount differs from the customer's usual amount",
        "is_new_device": "This transaction used a new device",
        "is_foreign_country": "The transaction occurred outside the customer's usual country",
        "txn_10m": f"There were {value:.0f} transactions in the last 10 minutes" if isinstance(value, (int, float)) else "Transaction velocity was unusually high",
        "txn_1h": f"There were {value:.0f} transactions in the last hour" if isinstance(value, (int, float)) else "Transaction velocity was unusually high",
        "is_new_merchant_category": "This is a new merchant category for the customer",
        "structuring_rule_flag": "The transfer matches a possible structuring pattern",
        "is_night": "The transaction occurred during an unusual night-time period",
    }
    return translations.get(feature, "A model feature for this transaction contributed to the alert")


def top_reasons(feature_names: list[str], contributions: list[float], row: pd.Series, limit: int = 5) -> list[str]:
    """Return the top positive feature explanations for one alert."""
    ranked = sorted(zip(feature_names, contributions), key=lambda pair: abs(pair[1]), reverse=True)
    reasons = []
    values = row.to_dict()
    for feature, _ in ranked:
        if len(reasons) >= limit:
            break
        if values.get(feature, 0) != 0:
            reasons.append(translate_feature(feature, values))
    return reasons
