import pandas as pd
import pytest


@pytest.fixture
def toy_transactions():
    return pd.DataFrame({
        "transaction_id": ["T000000001", "T000000002"],
        "customer_id": ["C0000001", "C0000002"],
        "timestamp": ["2026-01-01T00:00:00Z", "2026-01-01T01:00:00Z"],
        "amount": [10.0, 20.0],
        "merchant_category": ["grocery", "fuel"],
        "channel": ["pos", "online"],
        "country": ["CA", "US"],
    })


@pytest.fixture
def toy_customers():
    return pd.DataFrame({"customer_id": ["C0000001", "C0000002"]})
