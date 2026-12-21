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
- [x] Public dashboard returned HTTP 200 and health reported the model loaded on 2026-12-20.
- [x] Live walkthrough on 2026-12-21 verified the replay, case handoff, simulator result, explorer, Model Lab and system status on the deployed dashboard.
- [x] Timed presentation script prepared in [JUDGE_DEMO.md](JUDGE_DEMO.md).
- [x] [GitHub Actions run](https://github.com/pallavibhalse/sentinel-fraud-risk/actions/runs/50657118630) passed for commit `5eab17e` on 2026-12-20.
- [ ] Copy the model and reasoning effort shown in your Codex client into the evidence pack if the challenge requires those details for the current session.
- [x] Capture the four suggested screenshots. Local copies are in `evidence/screenshots/`.
- [x] Build a captioned 90-second screenshot preview at `evidence/Sentinel-90-second-preview.avi`.
- [ ] Rehearse or record a narrated live walkthrough if the challenge requires one.
- [ ] Attach the screenshots and preview to the submission if required. They are currently local files.
- [ ] Review the challenge form for any additional required fields and submit within the challenge window.

## Demo order

Start on Overview, run the guided incident replay, and continue to Case desk. Show the model reasons and the review form, then open Model lab for the evaluation results. The [demo script](JUDGE_DEMO.md) includes a timed version.
