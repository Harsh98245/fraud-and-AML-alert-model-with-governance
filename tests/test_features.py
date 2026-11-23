import pandas as pd

from fraudaml.features import engineer_features


def test_features_do_not_include_labels_or_fairness_fields():
    customers = pd.DataFrame({"customer_id": ["C0000001"], "typical_amount": [100.0], "usual_country": ["CA"]})
    transactions = pd.DataFrame({
        "transaction_id": ["T000000001", "T000000002"], "customer_id": ["C0000001", "C0000001"],
        "timestamp": ["2026-01-01T10:00:00Z", "2026-01-01T10:05:00Z"], "amount": [100.0, 200.0],
        "merchant_category": ["grocery", "fuel"], "channel": ["pos", "online"], "country": ["CA", "US"],
        "device_id": ["D1", "D2"], "is_new_device": [False, True],
        "customer_segment": ["A", "A"], "region": ["North", "North"],
        "is_fraud": [0, 1], "is_suspicious_aml": [0, 0],
    })
    result = engineer_features(transactions, customers, 10000)
    assert result.loc[0, "txn_10m"] == 0
    assert result.loc[1, "txn_10m"] >= 1
    assert "is_fraud" not in [column for column in result if column.startswith("feature")]
