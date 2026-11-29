"""Database storage for alerts, decisions, and audit logs."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy import create_engine, text


class AlertStorage:
    """Store alerts and governance audit rows behind a SQLAlchemy engine."""

    def __init__(self, database_url: str):
        """Connect to SQLite or a SQLAlchemy-compatible database and create tables."""
        if database_url.startswith("sqlite"):
            parsed = database_url.replace("sqlite:///", "")
            if parsed and parsed != ":memory:" and "/" not in parsed:
                Path("data").mkdir(parents=True, exist_ok=True)
            elif parsed and parsed != ":memory:":
                Path(parsed).parent.mkdir(parents=True, exist_ok=True)
        self.engine = create_engine(database_url)
        self._create_tables()

    def _create_tables(self) -> None:
        """Create audit, alert, and decision tables if missing."""
        statements = [
            "CREATE TABLE IF NOT EXISTS alerts (id INTEGER PRIMARY KEY, request_id TEXT UNIQUE, timestamp TEXT, score REAL, threshold REAL, status TEXT, payload TEXT)",
            "CREATE TABLE IF NOT EXISTS decisions (id INTEGER PRIMARY KEY, alert_id INTEGER, decision TEXT, note TEXT, timestamp TEXT)",
            "CREATE TABLE IF NOT EXISTS audit_log (id INTEGER PRIMARY KEY, request_id TEXT, timestamp TEXT, model_version TEXT, input_hash TEXT, score REAL, decision TEXT)",
        ]
        with self.engine.begin() as connection:
            for statement in statements:
                connection.execute(text(statement))

    def write_audit(self, request_id: str, model_version: str, input_hash: str, score: float, decision: str | None = None) -> None:
        """Write one scoring or decision audit row."""
        with self.engine.begin() as connection:
            connection.execute(text("INSERT INTO audit_log(request_id,timestamp,model_version,input_hash,score,decision) VALUES (:request_id,:timestamp,:model_version,:input_hash,:score,:decision)"), {"request_id": request_id, "timestamp": datetime.now(timezone.utc).isoformat(), "model_version": model_version, "input_hash": input_hash, "score": score, "decision": decision})

    def create_alert(self, request_id: str, score: float, threshold: float, payload: dict) -> int:
        """Create an open alert record and return its database id."""
        with self.engine.begin() as connection:
            result = connection.execute(text("INSERT INTO alerts(request_id,timestamp,score,threshold,status,payload) VALUES (:request_id,:timestamp,:score,:threshold,'open',:payload)"), {"request_id": request_id, "timestamp": datetime.now(timezone.utc).isoformat(), "score": score, "threshold": threshold, "payload": json.dumps(payload)})
            return int(result.lastrowid)

    def get_alerts(self, status: str | None = None) -> list[dict]:
        """Get open or filtered alerts sorted by descending risk."""
        query = "SELECT * FROM alerts"
        params = {}
        if status:
            query += " WHERE status=:status"
            params["status"] = status
        query += " ORDER BY score DESC"
        with self.engine.connect() as connection:
            rows = connection.execute(text(query), params).mappings().all()
        return [dict(row) for row in rows]

    def record_decision(self, alert_id: int, decision: str, note: str | None) -> None:
        """Record an analyst decision and close the alert."""
        with self.engine.begin() as connection:
            connection.execute(text("UPDATE alerts SET status='closed' WHERE id=:id"), {"id": alert_id})
            connection.execute(text("INSERT INTO decisions(alert_id,decision,note,timestamp) VALUES (:id,:decision,:note,:timestamp)"), {"id": alert_id, "decision": decision, "note": note, "timestamp": datetime.now(timezone.utc).isoformat()})
