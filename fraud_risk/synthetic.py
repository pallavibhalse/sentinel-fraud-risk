"""Deterministic synthetic transactions for a self-contained demo."""
import numpy as np
import pandas as pd

MERCHANTS = ["grocery", "fuel", "electronics", "travel", "dining", "digital_goods"]


def make_transactions(n: int = 60_000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    end = pd.Timestamp("2025-12-31 23:59:00", tz="UTC")
    timestamps = end - pd.to_timedelta(np.arange(n - 1, -1, -1) * 3, unit="min")
    amount = np.clip(rng.lognormal(3.35, 1.0, n), 1, 5000)
    # The model receives hour derived from timestamp at inference, so training
    # must use the same source. Randomly inventing hour values creates a severe
    # train/serve skew even though the timestamp itself is chronological.
    hour = timestamps.hour.to_numpy()
    merchant = rng.choice(MERCHANTS, n, p=[.28, .15, .12, .08, .25, .12])
    distance = np.clip(rng.gamma(1.4, 18, n), 0, 1000)
    velocity = rng.poisson(1.2, n)
    # Plant clear, low-rate risk patterns so the synthetic demo has enough
    # positive cases to learn from while staying strongly imbalanced.
    probability = (.0002 + .06 * (hour <= 4) + .15 * (distance > 120)
        + .025 * np.isin(merchant, ["electronics", "digital_goods"])
        + .35 * (velocity >= 4) + .10 * (amount > 1000))
    fraud = rng.binomial(1, probability)
    return pd.DataFrame({"timestamp": timestamps, "amount": amount.round(2), "hour": hour,
        "merchant_category": merchant, "distance_from_home_km": distance.round(2),
        "transactions_last_hour": velocity, "is_fraud": fraud})
