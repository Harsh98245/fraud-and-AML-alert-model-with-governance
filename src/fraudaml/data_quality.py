"""Data quality checks and reports."""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path
import pandas as pd


@dataclass
class RuleResult:
    """Result of one data quality rule."""

    name: str
    passed: bool
    bad_count: int
    examples: list[dict]


def completeness(transactions: pd.DataFrame) -> RuleResult:
    """Check required columns for null values."""
    required = ["transaction_id", "customer_id", "timestamp", "amount", "channel", "country"]
    missing = [column for column in required if column not in transactions.columns]
    bad = transactions[required].isna() if not missing else pd.DataFrame({"missing_column": missing})
    bad_mask = bad.isna().any(axis=1) if not missing else pd.Series([True] * len(bad))
    bad_rows = bad.loc[bad_mask] if not missing else bad
    return RuleResult("completeness", len(bad_rows) == 0, len(bad_rows), bad_rows.head(3).to_dict("records"))


def uniqueness(transactions: pd.DataFrame) -> RuleResult:
    """Check that transaction IDs are unique."""
    duplicated = transactions[transactions["transaction_id"].duplicated(keep=False)]
    return RuleResult("uniqueness", duplicated.empty, len(duplicated), duplicated.head(3).to_dict("records"))


def validity(transactions: pd.DataFrame, max_amount: float) -> RuleResult:
    """Check amounts and categorical values."""
    bad_mask = (transactions["amount"] <= 0) | (transactions["amount"] > max_amount)
    bad_mask |= ~transactions["channel"].isin(["pos", "online", "atm", "transfer"])
    bad_mask |= ~transactions["merchant_category"].isin(["grocery", "fuel", "travel", "electronics", "restaurant", "entertainment"])
    bad = transactions[bad_mask]
    return RuleResult("validity", bad.empty, len(bad), bad.head(3).to_dict("records"))


def consistency(transactions: pd.DataFrame) -> RuleResult:
    """Check country codes and customer ID format."""
    bad_mask = ~transactions["country"].str.fullmatch(r"[A-Z]{2}", na=False)
    bad_mask |= ~transactions["customer_id"].str.fullmatch(r"C\d{7}", na=False)
    bad = transactions[bad_mask]
    return RuleResult("consistency", bad.empty, len(bad), bad.head(3).to_dict("records"))


def timeliness(transactions: pd.DataFrame) -> RuleResult:
    """Check that no transaction is future-dated."""
    timestamps = pd.to_datetime(transactions["timestamp"], utc=True, errors="coerce")
    bad = transactions[(timestamps.isna()) | (timestamps > pd.Timestamp.now(tz="UTC"))]
    return RuleResult("timeliness", bad.empty, len(bad), bad.head(3).to_dict("records"))


def referential(transactions: pd.DataFrame, customers: pd.DataFrame) -> RuleResult:
    """Check that every transaction customer exists in the customer table."""
    bad = transactions[~transactions["customer_id"].isin(customers["customer_id"])]
    return RuleResult("referential", bad.empty, len(bad), bad.head(3).to_dict("records"))


def run_quality_checks(transactions: pd.DataFrame, customers: pd.DataFrame, max_amount: float) -> list[RuleResult]:
    """Run all data quality rules in one pass."""
    return [completeness(transactions), uniqueness(transactions), validity(transactions, max_amount), consistency(transactions), timeliness(transactions), referential(transactions, customers)]


def write_quality_report(results: list[RuleResult], output_dir: str = "data/processed") -> dict:
    """Write JSON and Markdown data quality reports."""
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    report = {"passed": all(result.passed for result in results), "rules": [asdict(result) for result in results]}
    (directory / "data_quality_report.json").write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    lines = ["# Data Quality Report", "", f"Overall passed: **{report['passed']}**", ""]
    for result in results:
        lines.append(f"- **{result.name}**: {'PASS' if result.passed else 'FAIL'} ({result.bad_count} bad rows)")
    (directory / "data_quality_report.md").write_text("\n".join(lines), encoding="utf-8")
    return report
