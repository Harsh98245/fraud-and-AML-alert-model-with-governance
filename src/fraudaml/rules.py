"""Simple transaction and AML rule flags."""

import pandas as pd


def structuring_flags(transactions: pd.DataFrame, threshold: float = 10000.0) -> pd.DataFrame:
    """Add simple short-window structuring flags.

    In plain English: marks transfers that repeatedly sit just below a reporting limit.
    """
    frame = transactions.copy().sort_values(["customer_id", "timestamp"])
    mask = (
        frame["channel"].eq("transfer")
        & frame["amount"].between(threshold * 0.75, threshold * 0.995)
    )
    frame["structuring_amount_flag"] = mask.astype(int)
    counts = frame.set_index("timestamp").groupby("customer_id")["structuring_amount_flag"] \
        .rolling("24h", closed="left").sum().reset_index(level=0, drop=True)
    frame["structuring_24h_count"] = counts.sort_index().to_numpy()
    frame["structuring_rule_flag"] = (frame["structuring_amount_flag"] * frame["structuring_24h_count"] >= 2).astype(int)
    return frame
