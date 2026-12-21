# Codex challenge evidence pack

## Latest verified walkthrough · 2026-12-21

Render reported commit `3e45e19` live. The public walkthrough confirmed the overview, four-event synthetic replay, case handoff, simulator scoring, transaction explorer, Model Lab charts and threshold control, and System health (API OK, model loaded). The audit form was visible; no new review was submitted.

Local Ruff checks passed. Pytest reported 3 passed and 1 Starlette/httpx deprecation warning. The [timed presentation](JUDGE_DEMO.md) and [submission checklist](SUBMISSION_CHECKLIST.md) cover the next steps.


## Project

**Sentinel — Real-Time Transaction Risk Scoring** is a portfolio demonstration that scores simulated payments, provides a review recommendation, explains model contributions, and records an event in a local dashboard workflow.

**Evidence documentation reviewed:** 2026-12-20. Release claims identify the exact verified commit where available. Live verification recorded below took place on 2026-12-15.

**Data boundary:** the training set and sample activity are synthetic. This project contains no real payment-card or customer data and makes no claim of real bank loss reduction or regulatory compliance.

## Judging guide

| Criterion | Weight | Evidence to open |
|---|---:|---|
| Lifecycle coverage and depth | 30 | The eight stages below, dated activity log, and repository history |
| Codex capability use and fit | 25 | Activity log showing where editing, command execution, and browser review were used |
| Model and reasoning effort discipline | 20 | Model record below. Historical settings that were unavailable are explicitly marked |
| Working result and engineering craft | 15 | [Live demo](https://fraud-risk-analyst.onrender.com), [README](../README.md), and test results below |
| Problem worth solving and originality | 10 | The guided payment replay and analyst review show how a risk recommendation becomes a reviewable case |

The live service can take time to wake on the free plan. Start with the guided incident replay on the overview page, then continue to the case desk to inspect a recommendation and its explanation.

## Lifecycle record

| Stage | Work completed | Evidence in repository | Status |
|---|---|---|---|
| Understand | Defined the fraud-risk workflow, users, class-imbalance concern, and synthetic-data boundary. | `README.md`, this record | Complete |
| Plan | Chose a Python API + model pipeline + analyst dashboard, chronological evaluation, local storage, and a deployable container. | `README.md` architecture diagram; `AGENTS.md` | Complete |
| Build | Implemented feature generation, XGBoost/SMOTENC pipeline, FastAPI scoring, SHAP explanations, SQLite logging, a seven-section dashboard, append-only analyst reviews, and synthetic incident replay through the live API. Added a judge-friendly replay-to-case path, full review history, accurate latency scopes, a one-click guided replay, test-set calibration evidence, and compact case/event summaries. | `fraud_risk/`, `dashboard/app.py` | Commit `347975d` is live; narrow-screen table refinement verified in the public app |
| Test | Added API tests for health, scoring, case review, and error handling, plus CI for lint and tests. | `tests/`, [.github/workflows/ci.yml](https://github.com/pallavibhalse/sentinel-fraud-risk/blob/main/.github/workflows/ci.yml), [passing CI run for commit `6e0484c`](https://github.com/pallavibhalse/sentinel-fraud-risk/actions/runs/48371538291) | Existing CI evidence is for `6e0484c`; 2026-12-15 local Ruff and pytest checks are recorded below. |
| Review | Fixed training/serving hour consistency, dashboard navigation state handling, transaction history ID mapping, API link targets, and case-review persistence. Rechecked lint/tests after the latest changes. | Current source and test suite | Complete for reviewed issues; no independent security audit claimed |
| Document | Added setup, architecture, evaluation, limitations, deployment steps, and Codex instructions. | `README.md`, `AGENTS.md`, this file | Complete |
| Ship | Published the source and commit history to the public GitHub repository and deployed the Docker service on Render. | [Public repository](https://github.com/pallavibhalse/sentinel-fraud-risk), [Live dashboard](https://fraud-risk-analyst.onrender.com), [API health](https://fraud-risk-analyst.onrender.com/health), `Dockerfile`, `render.yaml`, `start.sh` | Render reports commit `347975d` **Live** (2026-12-15); dashboard, narrow case workflow, and `/health` loaded successfully. |
| Automate | Added GitHub Actions CI for lint and tests and published the workflow. | [.github/workflows/ci.yml](https://github.com/pallavibhalse/sentinel-fraud-risk/blob/main/.github/workflows/ci.yml), [passing CI run for deployed commit `6e0484c`](https://github.com/pallavibhalse/sentinel-fraud-risk/actions/runs/48371538291) | Workflow passed on the deployed commit |

## Engineering evidence

- Local automated tests on 2026-12-11 at repository commit `6a8c2b3`: **3 passed** (`.venv\Scripts\python.exe -m pytest -q`). Pytest emitted one Starlette/httpx deprecation warning from the installed test-client dependency.
- Lint on 2026-12-11 at repository commit `6a8c2b3`: **passed** (`.venv\Scripts\python.exe -m ruff check fraud_risk dashboard tests`).
- Local automated tests on 2026-12-15 with the current working-tree changes: **3 passed** (`.venv\Scripts\python.exe -m pytest -q`). Pytest emitted the same Starlette/httpx deprecation warning.
- Lint on 2026-12-15 with the current working-tree changes: **passed** (`.venv\Scripts\python.exe -m ruff check fraud_risk dashboard tests`).
- GitHub Actions: **passed** on deployed commit `6e0484c` ([run 48371538291](https://github.com/pallavibhalse/sentinel-fraud-risk/actions/runs/48371538291)).
- Python syntax compilation: passed for the dashboard after the reported bug fixes.
- Live Render dashboard loaded successfully after the free instance woke; live `/health` returned `{"status":"ok","model_loaded":true}`. The older local check also found `/docs`, `/health`, and `/metrics` returned HTTP 200.
- The README reports the synthetic chronological holdout results rounded to PR-AUC 0.262, F1 0.393, and recall at 1% FPR 0.226 at 3.0% synthetic fraud prevalence. These are demo metrics with no measured real-world impact.
- Docker image build has not been verified in this environment because Docker is unavailable.
- Render rebuilt the model for commit `8ae73f8`; `/metrics` reported PR-AUC 0.2618, F1 0.3926, recall at 1% FPR 0.2259, no-skill PR-AUC 0.03, and Brier score 0.0246. These are synthetic data results.
- Render reports commit `347975d` **Live**. After deployment, the public health endpoint returned `{"status":"ok","model_loaded":true}`; the guided replay scored four synthetic payments (two approved, two sent for OTP); the compact case queue and customer timeline fit the narrow browser viewport; and the case desk showed the selected payment's model reasons and audit controls.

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
| 2026-12-15 | Build/Test/Document/Ship: timing, guided demo entry, calibration evidence, and table readability | Repository inspection, code/document editing, Ruff, pytest, GitHub push, Render deploy, browser review | GPT-6 family; exact variant not exposed | Not exposed in session metadata | Commit `347975d` is live on Render; health and model loading verified; guided replay returned four scored events and handed off to two OTP cases; compact case queue and timeline visually fit the narrow viewport |

## Release checklist

- [x] Review tracked files for secret-like patterns and verify Git ignore rules before publishing.
- [x] Create a public GitHub repository and push this source with a meaningful commit history.
- [x] Confirm the GitHub Actions workflow passes on the public repository.
- [x] Deploy the Render Blueprint and verify the service is reported Live at the public URL.
- [x] Add exact runnable release instructions and the hosted live URL.
- [x] Record the model information exposed by the Codex client and clearly mark unavailable past-session effort settings as not exposed; do not invent missing evidence.
