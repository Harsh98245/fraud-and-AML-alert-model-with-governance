from fraudaml.data_quality import completeness, consistency, referential, timeliness, uniqueness, validity


def test_quality_rules_pass_good_toy_data(toy_transactions, toy_customers):
    assert completeness(toy_transactions).passed
    assert uniqueness(toy_transactions).passed
    assert validity(toy_transactions, 100000).passed
    assert consistency(toy_transactions).passed
    assert timeliness(toy_transactions).passed
    assert referential(toy_transactions, toy_customers).passed


def test_quality_rules_detect_bad_rows(toy_transactions):
    bad = toy_transactions.copy()
    bad.loc[0, "amount"] = -1
    bad.loc[1, "transaction_id"] = bad.loc[0, "transaction_id"]
    assert not validity(bad, 100000).passed
    assert not uniqueness(bad).passed
