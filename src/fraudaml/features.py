"""Leakage-safe customer feature engineering."""

from __future__ import annotations

import numpy as np
import pandas as pd


FEATURE_COLUMNS = [
    "amount_ratio", "amount_zscore", "txn_10m", "txn_1h", "txn_24h",
    "time_since_prev_min", "is_new_device", "is_foreign_country",
    "is_new_merchant_category", "hour", "day_of_week", "is_night",
    "structuring_amount_flag", "structuring_rule_flag",
]


def engineer_features(transactions: pd.DataFrame, customers: pd.DataFrame, aml_threshold: float) -> pd.DataFrame:
    """Create strictly past-data features for each transaction.

    In plain English: turns each transaction into a small profile of what was unusual.
    """
    frame = transactions.merge(customers[["customer_id", "typical_amount", "usual_country"]], on="customer_id", how="left", validate="many_to_one")
    frame = frame.sort_values(["timestamp", "transaction_id"]).reset_index(drop=True)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)

    frame["amount_ratio"] = frame["amount"] / frame["typical_amount"].clip(lower=1)
    frame["amount_zscore"] = (frame["amount"] - frame["typical_amount"]) / frame["typical_amount"].clip(lower=1)
    frame["is_foreign_country"] = (frame["country"] != frame["usual_country"]).astype(int)
    frame["hour"] = frame["timestamp"].dt.hour
    frame["day_of_week"] = frame["timestamp"].dt.dayofweek
    frame["is_night"] = frame["hour"].isin([0, 1, 2, 3, 4, 5]).astype(int)

    prev = frame.groupby("customer_id", sort=False)["timestamp"].shift(1)
    frame["time_since_prev_min"] = (frame["timestamp"] - prev).dt.total_seconds().div(60).fillna(-1)

    txn_10m = np.zeros(len(frame), dtype=int)
    txn_1h = np.zeros(len(frame), dtype=int)
    txn_24h = np.zeros(len(frame), dtype=int)
    new_merchant = np.zeros(len(frame), dtype=int)
    for _, indices in frame.groupby("customer_id", sort=False).groups.items():
        positions = frame.index.get_indexer(indices)
        times = frame.iloc[positions]["timestamp"]
        merchants = frame.iloc[positions]["merchant_category"]
        history = pd.Series(pd.DatetimeIndex(times).asi8 // 10**9, index=positions)
        values = history.to_numpy()
        for i, position in enumerate(positions):
            elapsed = (values[i] - values[:i])
            txn_10m[position] = int(np.sum(elapsed <= 600))
            txn_1h[position] = int(np.sum(elapsed <= 3600))
            txn_24h[position] = int(np.sum(elapsed <= 86400))
            previous_merchants = set(merchants.iloc[:i])
            new_merchant[position] = int(merchants.iloc[i] not in previous_merchants)

    frame["txn_10m"] = txn_10m
    frame["txn_1h"] = txn_1h
    frame["txn_24h"] = txn_24h
    frame["is_new_merchant_category"] = new_merchant

    from fraudaml.rules import structuring_flags
    frame = structuring_flags(frame, aml_threshold)
    frame["is_new_device"] = frame["is_new_device"].astype(int)
    return frame
