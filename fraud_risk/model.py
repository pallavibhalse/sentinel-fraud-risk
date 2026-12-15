"""Chronological training, evaluation, and local TreeSHAP explanations."""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTENC
from imblearn.pipeline import Pipeline
from sklearn.calibration import calibration_curve
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, f1_score, roc_curve
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

from .features import FEATURES
from .synthetic import make_transactions

NUMERIC = [name for name in FEATURES if name != "merchant_category"]
CATEGORICAL = ["merchant_category"]
_SHAP_EXPLAINERS = {}


class CalibratedRiskModel:
    """Sigmoid-calibrated wrapper around the fitted imbalanced-learn pipeline."""
    def __init__(self, pipeline, calibrator):
        self.pipeline = pipeline
        self.calibrator = calibrator

    def predict_proba(self, frame):
        raw = np.clip(self.pipeline.predict_proba(frame)[:, 1], 1e-6, 1 - 1e-6)
        logits = np.log(raw / (1 - raw)).reshape(-1, 1)
        positive = self.calibrator.predict_proba(logits)[:, 1]
        return np.column_stack((1 - positive, positive))


def make_pipeline(seed: int = 42) -> Pipeline:
    prep = ColumnTransformer([
        ("numeric", StandardScaler(), NUMERIC),
        ("merchant", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])
    return Pipeline([
        ("smote", SMOTENC(categorical_features=CATEGORICAL, sampling_strategy=.1,
                          random_state=seed, k_neighbors=3)),
        ("preprocess", prep),
        ("classifier", XGBClassifier(n_estimators=220, max_depth=4, learning_rate=.06,
            subsample=.85, colsample_bytree=.85, reg_lambda=2, eval_metric="logloss",
            random_state=seed, n_jobs=2)),
    ])


def _threshold_metrics(y: np.ndarray, p: np.ndarray, threshold: float) -> dict:
    pred = p >= threshold
    negatives = max(int((y == 0).sum()), 1)
    fp = int(((y == 0) & pred).sum())
    return {"threshold": float(threshold), "precision": float(((y == 1) & pred).sum() / max(int(pred.sum()), 1)),
            "recall": float(((y == 1) & pred).sum() / max(int((y == 1).sum()), 1)),
            "false_positive_rate": fp / negatives}


def evaluate(y: np.ndarray, p: np.ndarray, threshold: float) -> dict:
    fpr, tpr, _ = roc_curve(y, p)
    eligible = np.flatnonzero(fpr <= .01)
    observed_rate, mean_prediction = calibration_curve(y, p, n_bins=10, strategy="quantile")
    return {"pr_auc": float(average_precision_score(y, p)),
        "f1": float(f1_score(y, p >= threshold, zero_division=0)),
        "recall_at_1pct_fpr": float(tpr[eligible[-1]]) if len(eligible) else 0.0,
        "threshold": float(threshold), "fraud_rate": float(np.mean(y)),
        "random_baseline_pr_auc": float(np.mean(y)),
        "brier_score": float(brier_score_loss(y, p)),
        "calibration_curve": [{"mean_predicted_risk": float(predicted),
            "observed_fraud_rate": float(observed)}
            for observed, predicted in zip(observed_rate, mean_prediction)]}


def train(csv_path: str | None, output: str, seed: int = 42) -> dict:
    frame = pd.read_csv(csv_path) if csv_path else make_transactions(seed=seed)
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=True)
    frame = frame.sort_values("timestamp").reset_index(drop=True)
    defaults = {"hour": frame["timestamp"].dt.hour, "transactions_last_hour": 1,
        "amount_vs_7d_average": 1.0, "seconds_since_last_transaction": 86400.0}
    for name, value in defaults.items():
        if name not in frame:
            frame[name] = value
    frame["is_unusual_hour"] = (frame["hour"] <= 4).astype(int)
    frame["is_far_from_home"] = (frame["distance_from_home_km"] > 120).astype(int)
    frame["is_high_amount"] = (frame["amount"] > 1000).astype(int)
    frame["is_risky_merchant"] = frame["merchant_category"].isin(["electronics", "digital_goods"]).astype(int)
    frame["is_high_velocity"] = (frame["transactions_last_hour"] >= 4).astype(int)
    missing = set(FEATURES + ["is_fraud"]) - set(frame.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {sorted(missing)}")
    x, y = frame[FEATURES], frame["is_fraud"].astype(int).to_numpy()
    n = len(frame)
    train_end, valid_end = int(n * .70), int(n * .85)
    x_train, y_train = x.iloc[:train_end], y[:train_end]
    x_valid, y_valid = x.iloc[train_end:valid_end], y[train_end:valid_end]
    x_test, y_test = x.iloc[valid_end:], y[valid_end:]
    if min(len(np.unique(y_train)), len(np.unique(y_valid)), len(np.unique(y_test))) < 2:
        raise ValueError("Each chronological split must contain genuine and fraud examples")
    pipeline = make_pipeline(seed)
    pipeline.fit(x_train, y_train)
    raw_valid_p = np.clip(pipeline.predict_proba(x_valid)[:, 1], 1e-6, 1 - 1e-6)
    valid_logits = np.log(raw_valid_p / (1 - raw_valid_p)).reshape(-1, 1)
    calibrator = LogisticRegression(random_state=seed).fit(valid_logits, y_valid)
    model = CalibratedRiskModel(pipeline, calibrator)
    valid_p = model.predict_proba(x_valid)[:, 1]
    thresholds = np.unique(np.quantile(valid_p, np.linspace(0, 1, 101)))
    threshold_stats = [_threshold_metrics(y_valid, valid_p, float(t)) for t in thresholds]
    threshold = max(threshold_stats, key=lambda m: 2 * m["precision"] * m["recall"] /
                    max(m["precision"] + m["recall"], 1e-12))["threshold"]
    test_p = model.predict_proba(x_test)[:, 1]
    metrics = evaluate(y_test, test_p, threshold)
    metrics["validation_threshold_curve"] = threshold_stats
    out = Path(output)
    out.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, out / "model.joblib")
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    (out / "metadata.json").write_text(json.dumps({"features": FEATURES, "threshold": threshold}, indent=2), encoding="utf-8")
    return metrics


def explain(model: Pipeline, features: dict) -> list[dict]:
    """Return local TreeSHAP contributions grouped by original feature."""
    import shap
    row = pd.DataFrame([features])[FEATURES]
    pipeline = model.pipeline if isinstance(model, CalibratedRiskModel) else model
    transformed = pipeline.named_steps["preprocess"].transform(row)
    clf = pipeline.named_steps["classifier"]
    explainer = _SHAP_EXPLAINERS.get(id(clf))
    if explainer is None:
        explainer = shap.TreeExplainer(clf)
        _SHAP_EXPLAINERS[id(clf)] = explainer
    values = np.asarray(explainer.shap_values(transformed)).reshape(-1)
    names = pipeline.named_steps["preprocess"].get_feature_names_out()
    grouped = {}
    for name, value in zip(names, values):
        raw = str(name).split("__", 1)[-1]
        feature = "merchant_category" if raw.startswith("merchant_category_") else raw
        grouped[feature] = grouped.get(feature, 0.0) + float(value)
    return [{"feature": name, "contribution": value} for name, value in
            sorted(grouped.items(), key=lambda item: abs(item[1]), reverse=True)[:5]]
