# Sentinel project guidance

## Purpose and boundaries

Sentinel is an educational, synthetic-data transaction-risk demonstration. It is not a payment processor, a bank fraud model, or a production decision service. Never add real cardholder data, confidential employer code, credentials, API keys, or claims of measured bank impact.

## Project map

- `fraud_risk/features.py`: transaction feature engineering shared by serving and training.
- `fraud_risk/model.py`: chronological model training, pipeline, evaluation, and SHAP.
- `fraud_risk/api.py`: FastAPI health, metrics, transaction history, and prediction routes.
- `fraud_risk/storage.py`: local SQLite demo history.
- `dashboard/app.py`: Streamlit analyst workspace and simulator.
- `tests/`: API and behavior checks.
- `render.yaml`, `Dockerfile`, `docker-compose.yml`, `start.sh`: deployment and local container setup.

## Engineering rules

- Keep feature names and transformations consistent between training and live scoring.
- Preserve chronological train/validation/test separation. Fit resampling and preprocessing only inside training folds; do not leak validation or test data.
- Evaluate imbalanced fraud detection with PR-AUC, F1, and recall at a stated false-positive rate. Do not use accuracy as the main success metric.
- Keep demo metrics explicitly labeled synthetic. SHAP describes model contributions; it does not establish causality or regulatory compliance.
- Validate request fields and keep scoring explanations readable and tied to the features actually used.
- Keep the dashboard usable on narrow screens and avoid exposing raw card details (the demo has none).
- Treat local SQLite as disposable demo storage; do not represent it as durable production storage.

## Working agreement

- Read the relevant files before changing interfaces or model behavior.
- Prefer small, reviewable changes and add or update tests for behavior changes.
- Before shipping, run `ruff check fraud_risk dashboard tests` and `pytest -q` in the project virtual environment.
- Update `README.md` and `evidence/CHALLENGE_EVIDENCE.md` when setup, architecture, metrics, lifecycle stages, or release status changes.
- Never claim a public deployment, live URL, commit, or test result unless it has actually been completed and verified.
