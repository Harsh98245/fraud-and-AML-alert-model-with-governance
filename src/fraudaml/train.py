"""Model training, calibration, and evaluation orchestration."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from fraudaml.features import FEATURE_COLUMNS
from fraudaml.evaluate import metrics_table


def train_baselines(train_x: pd.DataFrame, train_y: pd.Series, validation_x: pd.DataFrame, validation_y: pd.Series) -> dict:
    """Train logistic and LightGBM baseline candidates."""
    logistic = make_pipeline(StandardScaler(), LogisticRegression(class_weight="balanced", max_iter=300, random_state=42))
    logistic.fit(train_x, train_y)
    lightgbm = LGBMClassifier(n_estimators=300, learning_rate=0.05, num_leaves=31, class_weight="balanced", random_state=42, verbosity=-1)
    lightgbm.fit(train_x, train_y)
    return {
        "logistic": (logistic, logistic.predict_proba(validation_x)[:, 1]),
        "lightgbm": (lightgbm, lightgbm.predict_proba(validation_x)[:, 1]),
    }


def calibrate(scores: np.ndarray, y_true: np.ndarray) -> IsotonicRegression:
    """Fit isotonic calibration on validation probabilities."""
    calibrator = IsotonicRegression(out_of_bounds="clip")
    calibrator.fit(scores, y_true)
    return calibrator


def rules_only_score(frame: pd.DataFrame) -> np.ndarray:
    """Build a transparent simple-rule fraud score."""
    score = (
        frame["is_new_device"].astype(float) * 0.25
        + frame["is_foreign_country"].astype(float) * 0.20
        + (frame["amount_ratio"] > 5).astype(float) * 0.30
        + frame["structuring_rule_flag"].astype(float) * 0.25
    )
    return np.clip(score, 0, 1)
