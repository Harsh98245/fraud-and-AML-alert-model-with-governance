"""FastAPI application for fraud and AML scoring."""

from __future__ import annotations

import hashlib
import json
import uuid
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from fraudaml.config import get_runtime_settings
from fraudaml.api.schemas import BatchScoreRequest, DecisionRequest, ScoreResponse, TransactionRequest
from fraudaml.api.storage import AlertStorage
from fraudaml.features import engineer_features
from fraudaml.registry import load_artifacts
from fraudaml.explain import top_reasons


settings = get_runtime_settings()
app = FastAPI(title="Fraud & AML Alert API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=list(settings.cors_origins), allow_methods=["*"], allow_headers=["*"])
storage = AlertStorage(settings.database_url)
model = None
calibrator = None
model_card = {"version": "not-trained", "threshold": 0.5, "training_date": "TODO", "metrics": {}}
if Path("artifacts/model.joblib").exists():
    model, calibrator, model_card = load_artifacts("artifacts")


def validate_incoming(transaction: TransactionRequest) -> None:
    """Run API-side categorical and value validation rules."""
    if transaction.channel not in {"pos", "online", "atm", "transfer"}:
        raise HTTPException(status_code=422, detail="channel is not in the allowed set")
    if transaction.merchant_category not in {"grocery", "fuel", "travel", "electronics", "restaurant", "entertainment"}:
        raise HTTPException(status_code=422, detail="merchant_category is not in the allowed set")
    if len(transaction.country) != 2:
        raise HTTPException(status_code=422, detail="country must be a two-letter code")


def score_one(transaction: TransactionRequest) -> tuple[float, list[str], str]:
    """Score one transaction and return its probability, reasons, and request id."""
    validate_incoming(transaction)
    request_id = str(uuid.uuid4())
    frame = pd.DataFrame([transaction.model_dump()])
    if model is not None:
        customers_path = Path("data/raw/customers.csv")
        if customers_path.exists():
            customers = pd.read_csv(customers_path)
        else:
            customers = pd.DataFrame({"customer_id": [transaction.customer_id], "typical_amount": [100.0], "usual_country": [transaction.country]})
        frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True, errors="coerce")
        if frame["timestamp"].isna().all():
            frame["timestamp"] = pd.Timestamp.now(tz="UTC")
        enriched = engineer_features(frame, customers, 10000)
        feature_columns = [column for column in ["amount_ratio", "amount_zscore", "txn_10m", "txn_1h", "txn_24h", "time_since_prev_min", "is_new_device", "is_foreign_country", "is_new_merchant_category", "hour", "day_of_week", "is_night", "structuring_amount_flag", "structuring_rule_flag"] if column in enriched]
        raw = float(model.predict_proba(enriched[feature_columns])[:, 1][0])
        score = float(calibrator.predict_proba([[raw]])[0, 1]) if calibrator is not None else raw
        reasons = top_reasons(feature_columns, [0.0] * len(feature_columns), enriched.iloc[0])
        if not reasons:
            reasons = ["The model found a combination of unusual transaction features"]
    else:
        score = 0.35 + (0.35 if transaction.is_new_device else 0) + (0.15 if transaction.amount > 1000 else 0)
        score = min(score, 0.99)
        reasons = ["Amount or device activity was unusual" if transaction.amount > 1000 or transaction.is_new_device else "No strong synthetic rule was triggered"]
    return score, reasons, request_id


@app.get("/health")
def health() -> dict:
    """Report API and model health without exposing secrets."""
    return {"status": "ok", "model_version": str(model_card.get("version", "not-trained"))}


@app.get("/model-info")
def model_info() -> dict:
    """Return the model card summary."""
    return model_card


@app.post("/score", response_model=ScoreResponse)
def score(transaction: TransactionRequest) -> ScoreResponse:
    """Score one transaction, write audit data, and optionally create an alert."""
    score_value, reasons, request_id = score_one(transaction)
    threshold = float(model_card.get("threshold", 0.5))
    is_alert = score_value >= threshold
    payload = transaction.model_dump()
    input_hash = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    storage.write_audit(request_id, str(model_card.get("version", "not-trained")), input_hash, score_value)
    if is_alert:
        storage.create_alert(request_id, score_value, threshold, payload)
    return ScoreResponse(score=score_value, is_alert=is_alert, threshold=threshold, top_reasons=reasons, model_version=str(model_card.get("version", "not-trained")), request_id=request_id)


@app.post("/score/batch")
def score_batch(request: BatchScoreRequest) -> list[ScoreResponse]:
    """Score multiple transactions using the same API rules."""
    return [score(transaction) for transaction in request.transactions]


@app.get("/alerts")
def alerts(status: str = "open") -> list[dict]:
    """Return alerts sorted by descending score."""
    return storage.get_alerts(status)


@app.post("/alerts/{alert_id}/decision")
def decision(alert_id: int, request: DecisionRequest) -> dict:
    """Store an analyst decision and close the alert."""
    if request.decision not in {"confirmed_fraud", "false_positive", "escalate"}:
        raise HTTPException(status_code=422, detail="Invalid analyst decision")
    storage.record_decision(alert_id, request.decision, request.note)
    return {"alert_id": alert_id, "decision": request.decision}


@app.get("/monitoring/summary")
def monitoring_summary() -> dict:
    """Return the latest available drift, fairness, and alert-rate snapshot."""
    drift = Path("artifacts/drift.json")
    fairness = Path("artifacts/fairness.json")
    alerts = storage.get_alerts()
    return {
        "drift": json.loads(drift.read_text()) if drift.exists() else {},
        "fairness": json.loads(fairness.read_text()) if fairness.exists() else {},
        "open_alert_count": len(alerts),
    }
