"""FastAPI service for real-time transaction risk scoring."""
import json
import os
import time
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

from .features import FEATURES, build_features
from .model import explain, train
from .storage import (
    init_db,
    log_transaction,
    open_cases,
    recent_for_user,
    recent_transactions,
    record_review,
    review_history,
)

MODEL_PATH = Path(os.getenv("FRAUD_MODEL_PATH", "models/model.joblib"))
METRICS_PATH = MODEL_PATH.parent / "metrics.json"
model = None
metrics = {}
otp_threshold = float(os.getenv("OTP_THRESHOLD", ".03"))
block_threshold = float(os.getenv("BLOCK_THRESHOLD", ".08"))


class Transaction(BaseModel):
    user_id: str = Field(min_length=1, max_length=100)
    amount: float = Field(gt=0, le=1_000_000)
    merchant_category: str = Field(min_length=1, max_length=80)
    distance_from_home_km: float = Field(ge=0, le=50_000)
    timestamp: datetime | None = None


class AnalystReview(BaseModel):
    outcome: Literal["CONFIRMED_FRAUD", "CLEARED", "OTP_VERIFIED"]
    note: str = Field(default="", max_length=500)


@asynccontextmanager
async def lifespan(_app):
    global model, metrics
    init_db()
    if not MODEL_PATH.exists():
        train(None, str(MODEL_PATH.parent))
    model = joblib.load(MODEL_PATH)
    if METRICS_PATH.exists():
        metrics = json.loads(METRICS_PATH.read_text(encoding="utf-8"))
    warm_features = build_features({"amount": 100.0, "merchant_category": "grocery",
        "distance_from_home_km": 2.0})
    model.predict_proba(pd.DataFrame([warm_features])[FEATURES])
    explain(model, warm_features)
    yield


app = FastAPI(title="Transaction Risk Scoring API", version="0.1.0", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None}


@app.get("/metrics")
def get_metrics():
    return metrics


@app.get("/transactions")
def get_transactions(limit: int = Query(default=50, ge=1, le=500)):
    return recent_transactions(limit)


@app.get("/cases")
def get_cases(limit: int = Query(default=100, ge=1, le=500)):
    return open_cases(limit)


@app.post("/transactions/{transaction_id}/review")
def review_transaction(transaction_id: int, review: AnalystReview):
    try:
        return record_review(transaction_id, review.outcome, review.note.strip())
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.get("/transactions/{transaction_id}/reviews")
def get_review_history(transaction_id: int):
    try:
        return review_history(transaction_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.post("/predict")
def predict(tx: Transaction):
    if model is None:
        raise HTTPException(status_code=503, detail="Model is not loaded")
    request_started = time.perf_counter()
    timestamp = tx.timestamp or datetime.now(UTC)
    data = tx.model_dump()
    data["timestamp"] = timestamp.isoformat()
    since = (timestamp - timedelta(days=7)).isoformat()
    features = build_features(data, recent_for_user(tx.user_id, since))
    row = pd.DataFrame([{key: features[key] for key in FEATURES}])
    model_started = time.perf_counter()
    risk = float(model.predict_proba(row)[0, 1])
    model_ms = (time.perf_counter() - model_started) * 1000
    action = "BLOCK" if risk >= block_threshold else "FLAG_FOR_OTP" if risk >= otp_threshold else "APPROVE"
    impacts = []
    try:
        impacts = explain(model, features)
        reasons = []
        for item in impacts:
            if abs(item["contribution"]) <= 1e-5:
                continue
            feature = item["feature"]
            if feature == "hour":
                detail = f"Transaction time was {features['hour']:02d}:00 UTC"
            elif feature == "amount":
                detail = f"Transaction amount was {features['amount']:,.2f}"
            elif feature == "merchant_category":
                detail = f"Merchant category was {features['merchant_category'].replace('_', ' ')}"
            elif feature == "distance_from_home_km":
                detail = f"Merchant was {features['distance_from_home_km']:,.0f} km from home"
            elif feature == "transactions_last_hour":
                detail = f"{features['transactions_last_hour']} previous transactions in the last hour"
            elif feature == "amount_vs_7d_average":
                detail = f"Amount was {features['amount_vs_7d_average']:.1f}x the 7-day average"
            elif feature == "is_risky_merchant":
                detail = "Merchant category is marked higher-risk in the synthetic training pattern"
            else:
                detail = feature.replace("_", " ")
            direction = "increased" if item["contribution"] > 0 else "reduced"
            reasons.append(f"{detail} moved the raw model score {direction} (SHAP {item['contribution']:+.3f})")
            if len(reasons) == 3:
                break
    except (ImportError, ValueError, RuntimeError, AttributeError) as exc:
        reasons = ["SHAP explanation unavailable: " + type(exc).__name__]
    item = {**data, "risk_score": risk, "action": action, "reasons": json.dumps(reasons)}
    transaction_id = log_transaction(item)
    api_processing_ms = (time.perf_counter() - request_started) * 1000
    return {"transaction_id": transaction_id, "risk_score": risk, "risk_percent": round(risk * 100, 1),
        "action": action, "reasons": reasons, "explanations": impacts, "features": features,
        "model_latency_ms": round(model_ms, 2), "api_processing_ms": round(api_processing_ms, 2),
        "latency_ms": round(api_processing_ms, 2)}
