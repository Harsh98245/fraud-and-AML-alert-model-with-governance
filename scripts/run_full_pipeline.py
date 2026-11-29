"""Run the complete synthetic data, training, evaluation, and monitoring pipeline."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from fraudaml.config import load_config
from fraudaml.data_generation import generate_synthetic_data
from fraudaml.data_quality import run_quality_checks, write_quality_report
from fraudaml.features import FEATURE_COLUMNS, engineer_features
from fraudaml.split import time_split
from fraudaml.train import train_baselines, calibrate, rules_only_score
from fraudaml.threshold import select_cost_threshold, apply_capacity_constraint
from fraudaml.evaluate import metrics_table, plot_pr_curve, plot_cost_curve
from fraudaml.registry import save_artifacts
from fraudaml.drift import feature_psi, status_for_psi
from fraudaml.fairness import fairness_metrics, flag_fairness, plain_finding


def main() -> None:
    """Generate data, train candidates, choose a threshold, and save real results."""
    config = load_config()
    transactions, customers = generate_synthetic_data(config)
    quality = run_quality_checks(transactions, customers, config["synthetic"]["max_amount"])
    write_quality_report(quality)
    if not all(rule.passed for rule in quality):
        raise RuntimeError("Training stopped: a critical data quality rule failed")

    Path("data/raw").mkdir(parents=True, exist_ok=True)
    transactions.to_parquet("data/raw/transactions.parquet", index=False)
    customers.to_csv("data/raw/customers.csv", index=False)

    frame = engineer_features(transactions, customers, config["synthetic"]["aml_threshold"])
    train, validation, test = time_split(frame, config["model"]["validation_days"], config["model"]["test_days"])

    feature_cols = [column for column in FEATURE_COLUMNS if column in train.columns]
    train_x, validation_x, test_x = train[feature_cols], validation[feature_cols], test[feature_cols]
    train_y, validation_y, test_y = train["is_fraud"], validation["is_fraud"], test["is_fraud"]

    candidates = train_baselines(train_x, train_y, validation_x, validation_y)
    chosen_name = "lightgbm"
    model, validation_scores = candidates[chosen_name]

    calibrator = calibrate(validation_scores, validation_y.to_numpy())
    test_raw = model.predict_proba(test_x)[:, 1]
    test_scores = calibrator.predict_proba(test_raw.reshape(-1, 1))[:, 1]

    validation_scores_calibrated = calibrator.predict_proba(validation_scores.reshape(-1, 1))[:, 1]
    threshold, cost_curve = select_cost_threshold(
        validation_y.to_numpy(), validation_scores_calibrated, validation["amount"].to_numpy(),
        config["model"]["review_cost"], config["model"]["missed_fraud_amount_fraction"], config["model"]["missed_fraud_fixed_cost"],
    )
    capacity_threshold, capacity_curve = apply_capacity_constraint(
        validation_y.to_numpy(), validation_scores_calibrated, validation["amount"].to_numpy(),
        config["model"]["review_cost"], config["model"]["missed_fraud_amount_fraction"], config["model"]["missed_fraud_fixed_cost"],
        config["model"]["alert_capacity_per_day"], config["model"]["test_days"],
    )

    lightgbm_metrics = metrics_table(test_y.to_numpy(), test_scores)
    rules_scores = rules_only_score(test)
    rules_metrics = metrics_table(test_y.to_numpy(), rules_scores)

    model_metrics = {
        "lightgbm_calibrated_test": lightgbm_metrics,
        "rules_baseline_test": rules_metrics,
    }

    metadata = {
        "name": "Fraud & AML Alert Model",
        "version": "0.1.0",
        "training_date": datetime.now(timezone.utc).isoformat(),
        "threshold": threshold,
        "capacity_threshold": capacity_threshold,
        "metrics": model_metrics,
        "feature_columns": feature_cols,
        "random_seed": config["seed"],
    }
    save_artifacts("artifacts", model, calibrator, metadata)

    Path("artifacts").mkdir(parents=True, exist_ok=True)
    plot_pr_curve(test_y, test_scores, "artifacts/pr_curve.png")
    plot_cost_curve(cost_curve, threshold, "artifacts/cost_curve.png")

    cost_rows = cost_curve.assign(cost_capacity_curve=False)
    cost_rows.to_csv("artifacts/threshold_curve.csv", index=False)
    pd.DataFrame([{"threshold": capacity_threshold, "curve": "capacity"}]).to_csv("artifacts/capacity_threshold.csv", index=False)

    monitor_features = ["amount_ratio", "txn_10m", "txn_1h", "is_foreign_country", "is_new_device"]
    psi = feature_psi(train, test, monitor_features, config["drift"]["psi_bins"])
    psi["status"] = psi["psi"].apply(lambda value: status_for_psi(value, config["drift"]["stable_threshold"], config["drift"]["alert_threshold"]))
    drift_payload = {"features": psi.to_dict("records"), "score_psi": 0.0, "alert_rate": float((test_scores >= threshold).mean())}
    (Path("artifacts") / "drift.json").write_text(json.dumps(drift_payload, indent=2), encoding="utf-8")

    test_alert = pd.DataFrame({"customer_segment": test["customer_segment"], "region": test["region"], "is_fraud": test_y, "alert": (test_scores >= threshold).astype(int)})
    segment_metrics = flag_fairness(fairness_metrics(test_alert, "customer_segment", "is_fraud", "alert"), config["fairness"]["acceptable_ratio_min"], config["fairness"]["acceptable_ratio_max"])
    region_metrics = flag_fairness(fairness_metrics(test_alert, "region", "is_fraud", "alert"), config["fairness"]["acceptable_ratio_min"], config["fairness"]["acceptable_ratio_max"])
    fairness_payload = {"customer_segment": segment_metrics.to_dict("records"), "region": region_metrics.to_dict("records"), "finding_segment": plain_finding(segment_metrics), "finding_region": plain_finding(region_metrics)}
    (Path("artifacts") / "fairness.json").write_text(json.dumps(fairness_payload, indent=2), encoding="utf-8")

    results = {"model_metrics": model_metrics, "threshold": threshold, "capacity_threshold": capacity_threshold, "cost_curve_points": len(cost_curve), "fairness": fairness_payload}
    (Path("artifacts") / "results.json").write_text(json.dumps(results, indent=2, default=str), encoding="utf-8")
    print(json.dumps(results, indent=2, default=str))


if __name__ == "__main__":
    main()
