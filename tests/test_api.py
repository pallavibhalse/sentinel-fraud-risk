from fastapi.testclient import TestClient

from fraud_risk import api, storage


class FakeModel:
    def predict_proba(self, frame):
        import numpy as np
        return np.array([[0.1, 0.9]])


def test_health_returns_http_200_and_json():
    response = TestClient(api.app).get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_predict_returns_risk_action_and_explanation(monkeypatch, tmp_path):
    monkeypatch.setattr(storage, "DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setattr(api, "model", FakeModel())
    monkeypatch.setattr(api, "explain", lambda model, features: [
        {"feature": "amount", "contribution": 0.2}])
    storage.init_db()
    response = TestClient(api.app).post("/predict", json={
        "user_id": "test-user", "amount": 500,
        "merchant_category": "electronics", "distance_from_home_km": 220,
    })
    assert response.status_code == 200
    payload = response.json()
    assert 0 <= payload["risk_score"] <= 1
    assert payload["action"] in {"APPROVE", "FLAG_FOR_OTP", "BLOCK"}
    assert payload["reasons"]
