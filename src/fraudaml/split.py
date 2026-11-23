"""Time-ordered train, validation, and test splitting."""

import pandas as pd


def time_split(transactions: pd.DataFrame, validation_days: int, test_days: int) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Split data chronologically into train, validation, and test periods.

    In plain English: gives the model old data to study and newer data to test.
    """
    frame = transactions.sort_values("timestamp").reset_index(drop=True)
    end = frame["timestamp"].max()
    test_start = end - pd.Timedelta(days=test_days)
    validation_start = test_start - pd.Timedelta(days=validation_days)
    train = frame[frame["timestamp"] < validation_start]
    validation = frame[(frame["timestamp"] >= validation_start) & (frame["timestamp"] < test_start)]
    test = frame[frame["timestamp"] >= test_start]
    if train["timestamp"].max() >= validation["timestamp"].min():
        raise AssertionError("Train and validation time ranges overlap")
    if validation["timestamp"].max() >= test["timestamp"].min():
        raise AssertionError("Validation and test time ranges overlap")
    return train, validation, test
