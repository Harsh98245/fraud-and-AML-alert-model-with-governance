"""Configuration loading and validation utilities."""

from pathlib import Path
from typing import Any

import yaml


def load_config(path: str | Path = "configs/config.yaml") -> dict[str, Any]:
    """Load a YAML configuration file.

    In plain English: reads the project's settings card.
    Inputs: path to a YAML file.
    Outputs: nested Python dictionary.
    """
    with Path(path).open("r", encoding="utf-8") as handle:
        config = yaml.safe_load(handle)
    validate_config(config)
    return config


def validate_config(config: dict[str, Any]) -> None:
    """Validate required configuration values.

    In plain English: checks that important knobs contain safe values.
    """
    required = [("seed", int), ("synthetic", dict), ("model", dict), ("drift", dict)]
    for key, expected in required:
        if key not in config or not isinstance(config[key], expected):
            raise ValueError(f"Invalid or missing config key: {key}")
    if not 0 < config["synthetic"]["fraud_rate"] < 1:
        raise ValueError("fraud_rate must be between 0 and 1")
