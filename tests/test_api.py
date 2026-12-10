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
        {"feature": "amount", "contribution": 0.2},
        {"feature": "is_risky_merchant", "contribution": -0.1},
    ])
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
    assert any("synthetic training pattern" in reason for reason in payload["reasons"])
    assert all("raw model score" in reason for reason in payload["reasons"])


def test_case_review_is_logged_and_updates_queue(monkeypatch, tmp_path):
    monkeypatch.setattr(storage, "DB_PATH", str(tmp_path / "cases.db"))
    monkeypatch.setattr(api, "model", FakeModel())
    monkeypatch.setattr(api, "explain", lambda model, features: [
        {"feature": "amount", "contribution": 0.2}])
    storage.init_db()
    client = TestClient(api.app)
    scored = client.post("/predict", json={
        "user_id": "case-user", "amount": 850,
        "merchant_category": "electronics", "distance_from_home_km": 240,
    })
    transaction_id = scored.json()["transaction_id"]

    queue = client.get("/cases").json()
    assert queue[0]["transaction_id"] == transaction_id
    assert queue[0]["case_status"] == "OPEN"

    response = client.post(f"/transactions/{transaction_id}/review", json={
        "outcome": "CONFIRMED_FRAUD", "note": "  Customer confirmed this was not theirs.  ",
    })
    assert response.status_code == 200
    assert response.json()["note"] == "Customer confirmed this was not theirs."
    updated = client.get("/cases").json()[0]
    assert updated["case_status"] == "REVIEWED"
    assert updated["review_outcome"] == "CONFIRMED_FRAUD"

    second = client.post(f"/transactions/{transaction_id}/review", json={
        "outcome": "OTP_VERIFIED", "note": "Follow-up verified in the demo.",
    })
    assert second.status_code == 200
    audit = client.get(f"/transactions/{transaction_id}/reviews")
    assert audit.status_code == 200
    assert [event["outcome"] for event in audit.json()] == ["CONFIRMED_FRAUD", "OTP_VERIFIED"]
    assert audit.json()[0]["note"] == "Customer confirmed this was not theirs."

    missing = client.post("/transactions/9999/review", json={"outcome": "CLEARED"})
    assert missing.status_code == 404
    assert client.get("/transactions/9999/reviews").status_code == 404
