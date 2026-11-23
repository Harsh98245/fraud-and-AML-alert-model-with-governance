"""Generate raw synthetic data and run quality checks."""

from fraudaml.config import load_config
from fraudaml.data_generation import generate_synthetic_data
from fraudaml.data_quality import run_quality_checks, write_quality_report


def main() -> None:
    """Generate data and stop with an error if a critical check fails."""
    config = load_config()
    transactions, customers = generate_synthetic_data(config)
    results = run_quality_checks(transactions, customers, config["synthetic"]["max_amount"])
    write_quality_report(results)
    if not all(result.passed for result in results):
        raise RuntimeError("Critical data quality failure")
    transactions.to_parquet("data/raw/transactions.parquet", index=False)
    customers.to_csv("data/raw/customers.csv", index=False)


if __name__ == "__main__":
    main()
