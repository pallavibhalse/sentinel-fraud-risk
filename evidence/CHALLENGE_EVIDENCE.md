# Codex challenge evidence pack

## Project

**Sentinel — Real-Time Transaction Risk Scoring** is a portfolio demonstration that scores simulated payments, provides a review recommendation, explains model contributions, and records an event in a local dashboard workflow.

**Data boundary:** the training set and sample activity are synthetic. This project contains no real payment-card or customer data and makes no claim of real bank loss reduction or regulatory compliance.

## Lifecycle record

| Stage | Work completed | Evidence in repository | Status |
|---|---|---|---|
| Understand | Defined the fraud-risk workflow, users, class-imbalance concern, and synthetic-data boundary. | `README.md`, this record | Complete |
| Plan | Chose a Python API + model pipeline + analyst dashboard, chronological evaluation, local storage, and a deployable container. | `README.md` architecture diagram; `AGENTS.md` | Complete |
| Build | Implemented feature generation, XGBoost/SMOTENC pipeline, FastAPI scoring, SHAP explanations, SQLite logging, a seven-section dashboard, append-only analyst reviews, and synthetic incident replay through the live API. | `fraud_risk/`, `dashboard/app.py` | Complete |
| Test | Added API tests and CI; current local run: 3 tests passed. Lint also passed after the case workflow and replay changes. | `tests/`, [.github/workflows/ci.yml](https://github.com/pallavibhalse/sentinel-fraud-risk/blob/main/.github/workflows/ci.yml), [CI run for the feature commit](https://github.com/pallavibhalse/sentinel-fraud-risk/actions/runs/48359837584) | Local checks passed; GitHub Actions passed for the feature commit |
| Review | Fixed training/serving hour consistency, dashboard navigation state handling, transaction history ID mapping, API link targets, and case-review persistence. Rechecked lint/tests after the latest changes. | Current source and test suite | Complete for reviewed issues; no independent security audit claimed |
| Document | Added setup, architecture, evaluation, limitations, deployment steps, and Codex instructions. | `README.md`, `AGENTS.md`, this file | Complete |
| Ship | Published the source and its commit history to the public GitHub repository. The README contains reproducible local setup instructions; no hosted app URL is configured yet. | [Public repository](https://github.com/pallavibhalse/sentinel-fraud-risk), `README.md`, `Dockerfile`, `render.yaml`, `start.sh` | Repository and runnable instructions verified; hosted deployment remains optional follow-up |
| Automate | Added GitHub Actions CI for lint and tests and published the workflow. | [.github/workflows/ci.yml](https://github.com/pallavibhalse/sentinel-fraud-risk/blob/main/.github/workflows/ci.yml), [CI run for the feature commit](https://github.com/pallavibhalse/sentinel-fraud-risk/actions/runs/48359837584) | Published and passing for the feature commit |

## Engineering evidence

- Local automated tests: **3 passed** after the analyst-review API and case-queue changes.
- Lint: **ruff passed** on the latest recorded run.
- GitHub Actions: **passed** for the published analyst-review and incident-replay feature commit.
- Python syntax compilation: passed for the dashboard after the reported bug fixes.
- API endpoints checked from the project machine: `/docs`, `/health`, and `/metrics` returned HTTP 200.
- Synthetic chronological holdout metrics in the README: PR-AUC 0.260, F1 0.396, and recall at 1% FPR 0.226 at 3.0% synthetic fraud prevalence. These are demo metrics, not real-world performance.
- Docker image build has not been verified in this environment because Docker is unavailable.

## Codex capabilities and model record

Capabilities used during development included repository/file inspection, code editing, shell commands, local test/lint runs, browser-based review of the running dashboard, and publishing the project through GitHub. A hosted app deployment has not been completed.

The chat environment identifies the assistant as Codex based on GPT-6, but does not expose a verifiable exact model variant or reasoning-effort setting in this repository. Those values are intentionally marked **not captured** rather than guessed. For future challenge work, record the model and effort shown in the Codex client at the time of each major stage.

| Session/stage | Model | Reasoning effort | Evidence |
|---|---|---|---|
| Existing implementation and bug-fix sessions | GPT-6 family (session identity); exact variant not exposed | Not captured | Conversation/client metadata unavailable to this repo |
| Future challenge stages | Record from Codex client | Record from Codex client | Add dated entries below as work happens |

### Future activity log

| Date | Stage/task | Codex capability | Model | Effort | Result / artifact |
|---|---|---|---|---|---|
|  |  |  |  |  |  |

## Release checklist

- [x] Review tracked files for secret-like patterns and verify Git ignore rules before publishing.
- [x] Create a public GitHub repository and push this source with a meaningful commit history.
- [x] Confirm the GitHub Actions workflow passes on the public repository.
- [ ] Build and run the Docker release, or deploy the Render Blueprint.
- [x] Add exact runnable release instructions; a hosted live URL remains a follow-up.
- [ ] Record the actual model/effort and final release evidence; do not invent missing evidence.
