"""Model artifact and model-card storage."""

from __future__ import annotations

import json
from pathlib import Path
import joblib


def save_artifacts(directory: str, model, calibrator, metadata: dict) -> None:
    """Save model, calibrator, and model-card JSON."""
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path / "model.joblib")
    joblib.dump(calibrator, path / "calibrator.joblib")
    (path / "model_card.json").write_text(json.dumps(metadata, indent=2, default=str), encoding="utf-8")


def load_artifacts(directory: str) -> tuple[object, object, dict]:
    """Load model, calibrator, and model-card JSON."""
    path = Path(directory)
    model = joblib.load(path / "model.joblib")
    calibrator = joblib.load(path / "calibrator.joblib")
    metadata = json.loads((path / "model_card.json").read_text(encoding="utf-8"))
    return model, calibrator, metadata
