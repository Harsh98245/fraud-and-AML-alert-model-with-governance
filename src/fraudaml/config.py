"""Configuration loading and validation utilities."""

from dataclasses import dataclass
import os
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class RuntimeSettings:
    """Deployment settings read exclusively from environment variables."""

    host: str
    port: int
    database_url: str
    dashboard_api_url: str
    cors_origins: tuple[str, ...]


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


def get_runtime_settings() -> RuntimeSettings:
    """Read deployment settings from environment variables.

    In plain English: reads the project's external setting slips.
    Inputs: process environment; no secrets are stored in source.
    Outputs: validated host, port, database, API URL, and CORS settings.
    """
    cors = os.getenv("CORS_ORIGINS", "http://localhost:8501")
    return RuntimeSettings(
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000")),
        database_url=os.getenv("DATABASE_URL", "sqlite:///data/alerts.db"),
        dashboard_api_url=os.getenv("DASHBOARD_API_URL", "http://localhost:8000"),
        cors_origins=tuple(origin.strip() for origin in cors.split(",") if origin.strip()),
    )
