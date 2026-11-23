"""Deterministic synthetic transaction and customer data generator."""

from __future__ import annotations

import pandas as pd
import numpy as np


COUNTRIES = ["CA", "US", "GB", "MX", "FR"]
CHANNELS = ["pos", "online", "atm", "transfer"]
MERCHANTS = ["grocery", "fuel", "travel", "electronics", "restaurant", "entertainment"]
REGIONS = ["North", "South", "East", "West"]


def generate_customers(customers: int, seed: int) -> pd.DataFrame:
    """Generate customer habits and a synthetic customer table.

    In plain English: creates a pretend population with spending habits.
    Inputs: number of customers and random seed.
    Outputs: customer DataFrame.
    """
    rng = np.random.default_rng(seed)
    ids = [f"C{number:07d}" for number in range(1, customers + 1)]
    return pd.DataFrame({
        "customer_id": ids,
        "typical_amount": rng.lognormal(np.log(75), 0.55, customers).clip(10, 800),
        "usual_country": rng.choice(COUNTRIES, customers, p=[0.76, 0.12, 0.06, 0.03, 0.03]),
        "usual_hour": rng.integers(7, 23, customers),
        "customer_segment": rng.choice(["A", "B", "C"], customers, p=[0.60, 0.25, 0.15]),
        "region": rng.choice(REGIONS, customers),
    })


def generate_synthetic_data(config: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Generate normal and injected-fraud synthetic transactions.

    In plain English: creates a pretend 90-day card and transfer history.
    Inputs: project configuration dictionary.
    Outputs: (transactions, customers).
    """
    seed = int(config["seed"])
    settings = config["synthetic"]
    rng = np.random.default_rng(seed)
    customers = generate_customers(int(settings["customers"]), seed)
    transactions = int(settings["transactions"])
    days = int(settings["days"])
    start = pd.Timestamp("2026-01-01", tz="UTC")

    customer_positions = rng.integers(0, len(customers), transactions)
    customer_rows = customers.iloc[customer_positions].reset_index(drop=True)
    offsets_seconds = rng.integers(0, days * 24 * 60 * 60, transactions)
    timestamps = start + pd.to_timedelta(offsets_seconds, unit="s")

    amounts = rng.lognormal(np.log(customer_rows["typical_amount"].to_numpy()), 0.65)
    amounts = np.clip(amounts, 1, float(settings["max_amount"]))
    channels = rng.choice(CHANNELS, transactions, p=[0.35, 0.35, 0.15, 0.15])
    merchants = rng.choice(MERCHANTS, transactions)
    countries = customer_rows["usual_country"].to_numpy().copy()
    foreign_mask = rng.random(transactions) < 0.08
    countries[foreign_mask] = rng.choice(["US", "GB", "MX", "FR"], foreign_mask.sum())

    devices = np.array([f"D{rng.integers(1, 5):03d}" for _ in range(transactions)])
    is_new_device = rng.random(transactions) < 0.04

    data = pd.DataFrame({
        "transaction_id": [f"T{number:09d}" for number in range(1, transactions + 1)],
        "customer_id": customer_rows["customer_id"].to_numpy(),
        "timestamp": timestamps,
        "amount": np.round(amounts, 2),
        "merchant_category": merchants,
        "channel": channels,
        "country": countries,
        "device_id": devices,
        "is_new_device": is_new_device,
        "customer_segment": customer_rows["customer_segment"].to_numpy(),
        "region": customer_rows["region"].to_numpy(),
    })

    data["is_fraud"] = 0
    data["is_suspicious_aml"] = 0

    fraud_count = int(transactions * float(settings["fraud_rate"]))
    fraud_indices = rng.choice(transactions, size=fraud_count, replace=False)

    testing = fraud_indices[: fraud_count // 4]
    takeover = fraud_indices[fraud_count // 4 : fraud_count // 2]
    odd_hour = fraud_indices[fraud_count // 2 : 3 * fraud_count // 4]
    merchant_shift = fraud_indices[3 * fraud_count // 4 :]

    data.loc[testing, "merchant_category"] = "entertainment"
    data.loc[testing, "channel"] = "online"
    data.loc[testing, "amount"] = rng.uniform(5, 40, len(testing)).round(2)

    data.loc[takeover, "is_new_device"] = True
    data.loc[takeover, "country"] = rng.choice(["MX", "FR", "GB"], len(takeover))
    data.loc[takeover, "amount"] = rng.lognormal(np.log(2500), 0.55, len(takeover)).round(2)

    odd_times = pd.DatetimeIndex(data.loc[odd_hour, "timestamp"])
    data.loc[odd_hour, "timestamp"] = odd_times + pd.to_timedelta(rng.integers(2, 6, len(odd_hour)), unit="h")
    data.loc[odd_hour, "amount"] = rng.lognormal(np.log(1800), 0.45, len(odd_hour)).round(2)

    data.loc[merchant_shift, "merchant_category"] = rng.choice(["travel", "electronics"], len(merchant_shift))

    data.loc[fraud_indices, "is_fraud"] = 1

    aml_count = max(100, transactions // 1000)
    aml_indices = rng.choice(transcripts_safe_indices(transactions), size=aml_count, replace=False)
    threshold = float(settings["aml_threshold"])
    data.loc[aml_indices, "channel"] = "transfer"
    data.loc[aml_indices, "amount"] = rng.uniform(threshold * 0.75, threshold * 0.995, len(aml_indices)).round(2)
    data.loc[aml_indices, "is_suspicious_aml"] = 1

    noise_count = int(fraud_count * float(settings["noise_rate"]))
    if noise_count:
        noise_indices = rng.choice(np.flatnonzero(data["is_fraud"].to_numpy() == 0), size=noise_count, replace=False)
        data.loc[noise_indices, "is_fraud"] = 1

    data["timestamp"] = pd.to_datetime(data["timestamp"], utc=True)
    data["is_new_device"] = data["is_new_device"].astype(bool)
    data["is_fraud"] = data["is_fraud"].astype(int)
    data["is_suspicious_aml"] = data["is_suspicious_aml"].astype(int)
    data = data.sort_values(["timestamp", "transaction_id"]).reset_index(drop=True)
    return data, customers


def transcripts_safe_indices(transactions: int) -> np.ndarray:
    """Return every row position for safe AML candidate selection.

    In plain English: makes a numbered list of transaction positions.
    Inputs: number of transactions.
    Outputs: NumPy array of positions.
    """
    return np.arange(transactions)
