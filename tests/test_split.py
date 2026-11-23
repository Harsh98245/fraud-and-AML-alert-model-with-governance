import pandas as pd

from fraudaml.split import time_split


def test_time_split_never_overlaps():
    frame = pd.DataFrame({"timestamp": pd.date_range("2026-01-01", periods=90, freq="D")})
    train, validation, test = time_split(frame, 15, 15)
    assert train["timestamp"].max() < validation["timestamp"].min()
    assert validation["timestamp"].max() < test["timestamp"].min()
    assert len(train) > len(validation) > 0
