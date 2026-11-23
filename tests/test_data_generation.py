import pandas as pd

from fraudaml.config import load_config
from fraudaml.data_generation import generate_synthetic_data


def test_synthetic_data_is_deterministic_and_has_expected_columns():
    config = load_config()
    first, customers = generate_synthetic_data(config)
    second, _ = generate_synthetic_data(config)
    assert first.equals(second)
    assert len(customers) == config["synthetic"]["customers"]
    assert len(first) == config["synthetic"]["transactions"]
    assert first["transaction_id"].is_unique
    assert first["timestamp"].is_monotonic_increasing


def test_fraud_and_aml_labels_exist():
    config = load_config()
    transactions, _ = generate_synthetic_data(config)
    assert transactions["is_fraud"].mean() > 0
    assert transactions["is_suspicious_aml"].sum() > 0
    assert set(transactions["channel"]) <= {"pos", "online", "atm", "transfer"}
