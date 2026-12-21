# Real-Time Credit Card Fraud & Transaction Risk Scoring

An end-to-end portfolio app that scores a simulated payment through a REST API, returns an approve / OTP / block recommendation, records the result, and shows local SHAP risk drivers in an analyst dashboard.

**Live demo:** [Open Sentinel on Render](https://fraud-risk-analyst.onrender.com) · [API health](https://fraud-risk-analyst.onrender.com/health) · [Interactive API docs](https://fraud-risk-analyst.onrender.com/docs)

**Business summary:** Sentinel demonstrates how a payment-risk team could triage suspicious activity. Analysts can score a simulated payment, replay a sequence of events, inspect model risk drivers, and record a case disposition. The model uses synthetic data; this project makes no claim of measured bank impact or production readiness.

## Architecture

```mermaid
flowchart LR
  A[Streamlit analyst app] -->|POST /predict| B[FastAPI scoring API]
  B --> C[Behavioral features]
  C --> D[Trained preprocessing + XGBoost]
  D --> E[Probability + SHAP reasons]
  B --> F[(SQLite demo transaction log)]
  G[Chronological history] --> H[Training with SMOTENC + evaluation]
  H --> D
```

## Judge walkthrough

For a timed presentation, see the [90-second judge demo script](evidence/JUDGE_DEMO.md).
The [submission checklist](evidence/SUBMISSION_CHECKLIST.md) includes a project description and remaining checks.

1. Open the [live dashboard](https://fraud-risk-analyst.onrender.com). The free instance may take a minute to wake.
2. On Overview, select **Start guided incident replay**. Watch four synthetic payments receive scores and recommendations.
3. Select **Continue to this customer's case desk**. Inspect the model reasons and customer timeline, then record a demo disposition if desired.
4. Open **Model lab** to explore validation thresholds and the held-out evaluation metrics.
5. Open the [interactive API docs](https://fraud-risk-analyst.onrender.com/docs) to explore the available endpoints.

Demo events are temporary and may be shared with other visitors. Avoid entering real customer information.

## Challenge evidence

The lifecycle record, Codex capability/model notes, verification evidence, and release checklist are in [`evidence/CHALLENGE_EVIDENCE.md`](evidence/CHALLENGE_EVIDENCE.md). Project-specific coding guidance is in [`AGENTS.md`](AGENTS.md).

## Run locally

Requires Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
python -m fraud_risk.train --output models
uvicorn fraud_risk.api:app --reload
```

In a second terminal, run `streamlit run dashboard/app.py`. The API is at `http://localhost:8000`; docs are at `/docs`. Set `API_URL` to change the dashboard's API address.

In VS Code, open the project folder and use **Terminal → Run Task** to start the API or dashboard from the saved project tasks. The project task file also includes a model-training task.

## Demo behavior

- `POST /predict` accepts a simulated transaction, derives behavioral fields from recent SQLite history, scores, explains, then logs it.
- `GET /health` reports service and model status. `GET /metrics` returns offline evaluation metrics. `GET /transactions` returns recent events. `GET /cases` returns flagged events and their latest analyst disposition. `GET /transactions/{id}/reviews` returns the full append-only analyst review history for a flagged event.
- Use **Live simulator** to choose a starting scenario, edit the payment details, and score a simulated transaction. Use **Transaction explorer** to filter recorded events.
- The Overview opens with a **90-second guided demo**: start an incident replay, inspect the evolving reasons, then use the replay's handoff button to open that customer's cases.
- **Incident replay** sends a four-event synthetic customer journey through the live scoring API, showing how the risk signal changes over an overnight sequence. After replay, a direct button opens **Case desk** for that customer. The replay writes to the demo event log and creates cases.
- **Case desk** shows flagged payments, the customer's recent event timeline, stored SHAP reasons, and a human review form. `POST /transactions/{id}/review` appends `CONFIRMED_FRAUD`, `CLEARED`, or `OTP_VERIFIED` with an optional note to the local SQLite audit trail; the complete review history is shown in time order. Analyst feedback does not retrain the model.
- The action policy is configurable with `OTP_THRESHOLD` and `BLOCK_THRESHOLD` (demo defaults: 0.03 and 0.08). Approve below the OTP threshold, request OTP up to the block threshold, then block. The dashboard slider shows validation-set threshold trade-offs; it does not change the server policy.
- SHAP values explain contributions to the tree model's raw score; they are not percentage-point changes in calibrated fraud probability, do not establish causation, and do not prove regulatory compliance.

## Data, training, and evaluation

By default, the project generates 60,000 reproducible synthetic transactions so the demo runs without a bank dataset. Synthetic labels are deliberately correlated with clear risk patterns for demonstrating the pipeline, and the generated hour is derived from the timestamp just as it is during live scoring. For a CSV, provide chronological rows with `timestamp`, `amount`, `merchant_category`, `distance_from_home_km`, and binary `is_fraud` fields:

```bash
python -m fraud_risk.train --csv path/to/transactions.csv --output models
```

Rows are sorted by timestamp and split chronologically: older rows train, the next slice fits probability calibration and selects a threshold, and newer rows are held out for final evaluation. Scaling, categorical encoding, and SMOTENC are fitted inside an imbalanced-learn pipeline on training data only; SMOTENC preserves merchant categories while resampling. The classifier uses XGBoost; sigmoid calibration maps its oversampled scores to demo probabilities using only the chronological validation slice.

Accuracy is misleading when fraud is rare: labeling every payment genuine can score highly while catching no fraud. We report PR-AUC (positive-class ranking under imbalance), F1 (precision/recall balance at a chosen threshold), and recall at a 1% false-positive rate (fraud caught under a fixed customer-friction budget). The validation slice fits calibration and selects the F1 threshold; final metrics use the untouched chronological test slice. The Render build for commit `8ae73f8` reported PR-AUC 0.262, F1 0.393, and recall at 1% FPR 0.226 on its synthetic chronological test split (3.0% synthetic fraud prevalence). These figures demonstrate software behavior only, not bank performance, and can vary with the installed library versions. Production use requires calibration on representative, chronologically held-out data.

The Model Lab compares test PR-AUC with a no-skill baseline equal to test fraud prevalence, and shows a probability-calibration curve plus Brier score on the held-out chronological test slice. Its interactive threshold curve uses validation data, keeping threshold exploration separate from final test evaluation.

## Deployment

### Run the whole app in Docker

`docker-compose.yml` starts the API and dashboard locally. For a single container, run `docker build -t fraud-risk-app .` then `docker run -p 8501:8501 fraud-risk-app` and open `http://localhost:8501`.

### Deploy on Render

The latest verified dashboard deployment is [`3e45e19`](https://github.com/pallavibhalse/sentinel-fraud-risk/commit/3e45e19a679b25a66f9209fa4cae75f3e3c6f6e2). Render reported it Live, and the 2026-12-21 walkthrough confirmed the replay, case handoff, simulator, explorer, Model Lab, and system status. The audit form was inspected without submitting a new review.

The deployment blueprint serves the dashboard at the site root and routes the FastAPI docs and scoring endpoints through the same public hostname. An Nginx gateway also forwards Streamlit's websocket connection to the dashboard.

The included [`render.yaml`](render.yaml) deploys the dashboard and API together as one Docker web service. The public dashboard is [fraud-risk-analyst.onrender.com](https://fraud-risk-analyst.onrender.com). Render reports commit `347975d` live as of 2026-12-15; the dashboard, mobile-width case workflow, and `/health` (`status: ok`, model loaded) were verified after deployment. The model metrics were checked on the preceding build, `8ae73f8`. The service uses manual deploys, so a GitHub push must be followed by a deploy from the Render dashboard. The free web service can sleep after inactivity, delaying the first request while it wakes. Its local SQLite history is temporary and can disappear after restarts, spin-downs, or deploys. This setup is for a shareable demo; a persistent database and always-on capacity need a separately configured paid service or external database.

The service scores transactions at `POST /predict` and exposes FastAPI's interactive API docs at `/docs` on the same host. The score view separates the dashboard-to-API round trip, API processing (behavioral features, model scoring, SHAP, and SQLite logging), and model prediction time. The API retains `latency_ms` as a compatibility alias for `api_processing_ms`. These measurements are diagnostic; the project does not claim a guaranteed sub-100ms end-to-end response.

## Limitations

This is an educational simulation, not a payment processor or production decision system. Synthetic patterns do not represent customer behavior. Real deployment needs approved data governance, calibration and drift monitoring, load and latency testing, security review, human escalation, and institution-specific compliance review. SHAP alone does not satisfy regulatory requirements.
