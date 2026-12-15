# Codex challenge evidence pack

## Project

**Sentinel — Real-Time Transaction Risk Scoring** is a portfolio demonstration that scores simulated payments, provides a review recommendation, explains model contributions, and records an event in a local dashboard workflow.

**Evidence last reviewed:** 2026-12-15. The working tree has uncommitted changes; release claims below identify the exact code state where available.

**Data boundary:** the training set and sample activity are synthetic. This project contains no real payment-card or customer data and makes no claim of real bank loss reduction or regulatory compliance.

## Lifecycle record

| Stage | Work completed | Evidence in repository | Status |
|---|---|---|---|
| Understand | Defined the fraud-risk workflow, users, class-imbalance concern, and synthetic-data boundary. | `README.md`, this record | Complete |
| Plan | Chose a Python API + model pipeline + analyst dashboard, chronological evaluation, local storage, and a deployable container. | `README.md` architecture diagram; `AGENTS.md` | Complete |
| Build | Implemented feature generation, XGBoost/SMOTENC pipeline, FastAPI scoring, SHAP explanations, SQLite logging, a seven-section dashboard, append-only analyst reviews, and synthetic incident replay through the live API. Added a judge-friendly replay-to-case path, full review history, accurate latency scopes, a one-click guided replay, test-set calibration evidence, and compact case/event summaries. | `fraud_risk/`, `dashboard/app.py` | 2026-12-15 working-tree improvements passed local lint and tests; they are not yet released |
| Test | Added API tests for health, scoring, case review, and error handling, plus CI for lint and tests. | `tests/`, [.github/workflows/ci.yml](https://github.com/pallavibhalse/sentinel-fraud-risk/blob/main/.github/workflows/ci.yml), [passing CI run for commit `6e0484c`](https://github.com/pallavibhalse/sentinel-fraud-risk/actions/runs/48371538291) | Existing CI evidence is for `6e0484c`; 2026-12-15 local Ruff and pytest checks are recorded below. |
| Review | Fixed training/serving hour consistency, dashboard navigation state handling, transaction history ID mapping, API link targets, and case-review persistence. Rechecked lint/tests after the latest changes. | Current source and test suite | Complete for reviewed issues; no independent security audit claimed |
| Document | Added setup, architecture, evaluation, limitations, deployment steps, and Codex instructions. | `README.md`, `AGENTS.md`, this file | Complete |
| Ship | Published the source and commit history to the public GitHub repository and deployed the Docker service on Render. | [Public repository](https://github.com/pallavibhalse/sentinel-fraud-risk), [Live dashboard](https://fraud-risk-analyst.onrender.com), [API health](https://fraud-risk-analyst.onrender.com/health), `Dockerfile`, `render.yaml`, `start.sh` | Render dashboard last reported service **Live** on `6e0484c` (2026-12-10). Dashboard and health loaded on 2026-12-15, but deployed SHA was not checked. Working-tree changes are not deployed. |
| Automate | Added GitHub Actions CI for lint and tests and published the workflow. | [.github/workflows/ci.yml](https://github.com/pallavibhalse/sentinel-fraud-risk/blob/main/.github/workflows/ci.yml), [passing CI run for deployed commit `6e0484c`](https://github.com/pallavibhalse/sentinel-fraud-risk/actions/runs/48371538291) | Workflow passed on the deployed commit |

## Engineering evidence

- Local automated tests on 2026-12-11 at repository commit `6a8c2b3`: **3 passed** (`.venv\Scripts\python.exe -m pytest -q`). Pytest emitted one Starlette/httpx deprecation warning from the installed test-client dependency.
- Lint on 2026-12-11 at repository commit `6a8c2b3`: **passed** (`.venv\Scripts\python.exe -m ruff check fraud_risk dashboard tests`).
- Local automated tests on 2026-12-15 with the current working-tree changes: **3 passed** (`.venv\Scripts\python.exe -m pytest -q`). Pytest emitted the same Starlette/httpx deprecation warning.
- Lint on 2026-12-15 with the current working-tree changes: **passed** (`.venv\Scripts\python.exe -m ruff check fraud_risk dashboard tests`).
- GitHub Actions: **passed** on deployed commit `6e0484c` ([run 48371538291](https://github.com/pallavibhalse/sentinel-fraud-risk/actions/runs/48371538291)).
- Python syntax compilation: passed for the dashboard after the reported bug fixes.
- Live Render dashboard loaded successfully after the free instance woke; live `/health` returned `{"status":"ok","model_loaded":true}`. The older local check also found `/docs`, `/health`, and `/metrics` returned HTTP 200.
- Synthetic chronological holdout metrics in the README: PR-AUC 0.260, F1 0.396, and recall at 1% FPR 0.226 at 3.0% synthetic fraud prevalence. These are demo metrics, not real-world performance.
- Docker image build has not been verified in this environment because Docker is unavailable.
- The 2026-12-15 working-tree changes to latency measurement, the guided replay entry, model calibration metrics, and compact dashboard tables passed local checks but have not been committed, pushed, or deployed.

## Codex capabilities and model record

Capabilities used during development included repository/file inspection, code editing, shell commands, local test/lint runs, browser-based review of the running dashboard, and publishing the project through GitHub. The app is deployed on Render; the public dashboard and `/health` endpoint were opened successfully during this review. The free instance needed to wake from inactivity before serving the dashboard.

The chat environment identifies the assistant as Codex based on GPT-6, but does not expose a verifiable exact model variant or reasoning-effort setting in this repository. Those values are intentionally marked **not exposed** rather than guessed. Keep past-session gaps explicit; for future challenge work, record the model and effort shown in the Codex client at the time of each major stage.

| Session/stage | Model | Reasoning effort | Evidence |
|---|---|---|---|
| Existing implementation and bug-fix sessions | GPT-6 family (session identity); exact variant not exposed | Not captured | Conversation/client metadata unavailable to this repo |
| 2026-12-10 submission-readiness review | GPT-6 family (session identity); exact variant not exposed | Not exposed in session metadata | Updated release evidence and public-facing deployment documentation; local checks recorded below |
| Future challenge stages | Record from Codex client | Record from Codex client | Add dated entries below as work happens |

### Future activity log

| Date | Stage/task | Codex capability | Model | Effort | Result / artifact |
|---|---|---|---|---|---|
| 2026-12-10 | Review and Document: submission-readiness pass | Repository inspection/editing, lint and test execution, live deployment browser check | GPT-6 family; exact variant not exposed | Not exposed in session metadata | README now links to live dashboard/API; evidence records Render release and verified local checks |
| 2026-12-10 | Build and Test: guided judge demo path | Dashboard code editing, lint and pytest | GPT-6 family; exact variant not exposed | Not exposed in session metadata | Overview now guides the judge from incident replay to case review; local tests and lint passed |
| 2026-12-10 | Build and Test: complete case audit history | API/storage/dashboard editing, Ruff, and pytest | GPT-6 family; exact variant not exposed | Not exposed in session metadata | Added chronological review-history endpoint and case desk timeline; Ruff passed and 3 API tests passed |
| 2026-12-15 | Build/Test/Document: timing, guided demo entry, calibration evidence, and table readability | Repository inspection, code/document editing, Ruff, pytest | GPT-6 family; exact variant not exposed | Not exposed in session metadata | Working-tree changes separate timing scopes, start replay from Overview, add a synthetic test calibration curve, and compact analyst tables; Ruff passed and 3 tests passed, not yet released |

## Release checklist

- [x] Review tracked files for secret-like patterns and verify Git ignore rules before publishing.
- [x] Create a public GitHub repository and push this source with a meaningful commit history.
- [x] Confirm the GitHub Actions workflow passes on the public repository.
- [x] Deploy the Render Blueprint and verify the service is reported Live at the public URL.
- [x] Add exact runnable release instructions and the hosted live URL.
- [x] Record the model information exposed by the Codex client and clearly mark unavailable past-session effort settings as not exposed; do not invent missing evidence.
