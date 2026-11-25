import pandas as pd

from fraudaml.explain import translate_feature


def test_plain_feature_translation():
    text = translate_feature("amount_ratio", {"amount_ratio": 8.0, "txn_10m": 6})
    assert "8" in text


def test_unknown_feature_is_safe():
    assert translate_feature("unknown_feature", {}) != ""
