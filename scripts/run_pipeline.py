"""Small command-line entry point for data and model pipeline steps."""

import argparse
from pathlib import Path

from fraudaml.config import load_config
from fraudaml.data_generation import generate_synthetic_data


def main() -> None:
    """Run the requested pipeline step.

    In plain English: chooses whether to make data or train a model.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--step", choices=["data", "train"], required=True)
    args = parser.parse_args()
    config = load_config()
    if args.step == "data":
        transactions, customers = generate_synthetic_data(config)
        Path("data/raw").mkdir(parents=True, exist_ok=True)
        transactions.to_parquet("data/raw/transactions.parquet", index=False)
        customers.to_csv("data/raw/customers.csv", index=False)


if __name__ == "__main__":
    main()
