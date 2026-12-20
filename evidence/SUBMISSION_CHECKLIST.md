# Sentinel submission checklist

## Submission details

- **Project name** — Sentinel — Real-Time Transaction Risk Scoring
- **Repository** — https://github.com/pallavibhalse/sentinel-fraud-risk
- **Live demo** — https://fraud-risk-analyst.onrender.com
- **Evidence pack** — [Challenge evidence](CHALLENGE_EVIDENCE.md)
- **Presentation** — [90-second demo script](JUDGE_DEMO.md)
- **Project guidance** — [AGENTS.md](../AGENTS.md)

## Project description

Sentinel is an educational transaction risk workspace that scores simulated payments, explains model contributions, and lets an analyst review flagged cases. A guided incident replay connects the scoring, explanation, and case review workflow. The project includes a FastAPI service, Streamlit dashboard, chronological model evaluation, automated checks, and a Render deployment. All transaction data is synthetic.

## Before submitting

- [x] Public repository and commit history published.
- [x] AGENTS.md and tests included in the repository.
- [x] Eight lifecycle stages documented in the evidence pack.
- [x] Live URL and local setup documented in the README.
- [x] Dated local lint and test results recorded in the evidence pack.
- [x] Model and reasoning settings recorded where available, with historical gaps identified.
- [ ] Open the live demo before submitting and allow the free instance to wake.
- [ ] Check the latest GitHub Actions run for the submitted commit. The evidence pack identifies the earlier run it verified.
- [ ] Copy the model and reasoning effort shown in your Codex client into the evidence pack if the challenge requires those details for the current session.
- [ ] Review the challenge form for any additional required fields and submit within the challenge window.

## Demo order

Start on Overview, run the guided incident replay, and continue to Case desk. Show the model reasons and the review form, then open Model lab for the evaluation results. The [demo script](JUDGE_DEMO.md) includes a timed version.
