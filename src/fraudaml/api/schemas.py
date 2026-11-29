"""Pydantic request and response schemas for the API."""

from pydantic import BaseModel, Field


class TransactionRequest(BaseModel):
    """One synthetic transaction sent for scoring."""

    transaction_id: str
    customer_id: str
    timestamp: str
    amount: float = Field(gt=0)
    merchant_category: str
    channel: str
    country: str
    device_id: str
    is_new_device: bool
    customer_segment: str = "A"
    region: str = "North"


class ScoreResponse(BaseModel):
    """One scored transaction response."""

    score: float
    is_alert: bool
    threshold: float
    top_reasons: list[str]
    model_version: str
    request_id: str


class BatchScoreRequest(BaseModel):
    """A list of transactions for batch scoring."""

    transactions: list[TransactionRequest]


class DecisionRequest(BaseModel):
    """Analyst decision submitted for an alert."""

    decision: str
    note: str | None = None
