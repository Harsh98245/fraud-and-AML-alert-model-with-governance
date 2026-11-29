"""Create a deliberately drifted synthetic dataset for monitoring demonstrations."""

import pandas as pd


def main() -> None:
    """Copy raw transactions and shift amounts and foreign-country mix."""
    frame = pd.read_parquet("data/raw/transactions.parquet").head(50000).copy()
    frame["amount"] = frame["amount"] * 2.5
    foreign = frame.sample(frac=0.35, random_state=42).index
    frame.loc[foreign, "country"] = "MX"
    frame.to_parquet("data/processed/drifted_transactions.parquet", index=False)


if __name__ == "__main__":
    main()
