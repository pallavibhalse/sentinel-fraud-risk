"""Transaction input validation and behavioral feature construction."""
from datetime import UTC, datetime

FEATURES = ["amount", "hour", "merchant_category", "distance_from_home_km",
            "transactions_last_hour", "amount_vs_7d_average", "seconds_since_last_transaction",
            "is_unusual_hour", "is_far_from_home", "is_high_amount",
            "is_risky_merchant", "is_high_velocity"]


def _parse_time(value):
    parsed = datetime.fromisoformat(str(value))
    return parsed.replace(tzinfo=UTC) if parsed.tzinfo is None else parsed


def build_features(tx: dict, recent: list[dict] | None = None) -> dict:
    recent = recent or []
    timestamp = tx.get("timestamp") or datetime.now(UTC).isoformat()
    now = _parse_time(timestamp)
    prior = [(float(row["amount"]), _parse_time(row["timestamp"])) for row in recent]
    seven_day = [(amount, stamp) for amount, stamp in prior if 0 <= (now - stamp).total_seconds() <= 7 * 86400]
    avg = sum(amount for amount, _ in seven_day) / len(seven_day) if seven_day else float(tx["amount"])
    last = max((stamp for _, stamp in prior if stamp <= now), default=None)
    result = {"amount": float(tx["amount"]), "hour": int(now.hour),
        "merchant_category": tx["merchant_category"], "distance_from_home_km": float(tx["distance_from_home_km"]),
        "transactions_last_hour": sum(1 for _, stamp in prior if 0 <= (now - stamp).total_seconds() <= 3600),
        "amount_vs_7d_average": float(tx["amount"]) / max(avg, 1.0),
        "seconds_since_last_transaction": (now - last).total_seconds() if last else 86400.0}
    result.update({
        "is_unusual_hour": int(now.hour <= 4),
        "is_far_from_home": int(result["distance_from_home_km"] > 120),
        "is_high_amount": int(result["amount"] > 1000),
        "is_risky_merchant": int(result["merchant_category"] in {"electronics", "digital_goods"}),
        "is_high_velocity": int(result["transactions_last_hour"] >= 4),
    })
    return result
