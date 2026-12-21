# Sentinel judge demo

## 90-second presentation

Open the [live dashboard](https://fraud-risk-analyst.onrender.com/) before presenting. The free instance may take a minute or more to wake. Expand the sidebar if it is collapsed.

| Time | What to show | What to say |
|---|---|---|
| 0–15 sec | Overview | “Sentinel is an educational workspace for reviewing simulated card payments. It combines a risk recommendation with an explanation and a human review workflow.” |
| 15–40 sec | Select **Start guided incident replay**. Wait for four events and point to the latest signal. | “This synthetic customer starts with everyday purchases. The later payments receive a verification recommendation in this example. The explanation shows which inputs moved the raw model score.” |
| 40–65 sec | Select **Continue to this customer's case desk**. Show the selected case, timeline, and audit form. | “The analyst can inspect the payment alongside the customer's activity and append a disposition to the audit trail. The review is recorded for the demo and does not retrain the model.” |
| 65–90 sec | Open **Model lab**. Show the metrics and move the review threshold slightly. | “The threshold workbench shows the validation trade-off between catching fraud and interrupting genuine payments. On the synthetic chronological test slice, PR-AUC was 0.262 against a 0.030 no-skill baseline. These results do not establish real bank performance.” |

Scores and recommendations may vary with the model and policy. SHAP values are raw model-score contributions, not changes in calibrated probability.

## Presenter preparation

1. Open the dashboard and wait for **Scoring engine online**.
2. Rehearse the replay and handoff once. Each replay creates synthetic events in the shared demo log.
3. Keep the [repository](https://github.com/pallavibhalse/sentinel-fraud-risk) and [evidence pack](CHALLENGE_EVIDENCE.md) ready as a fallback.
4. If the service is slow, show the saved evidence and architecture in the [README](../README.md). Avoid entering real customer data.

## Suggested screenshots

- Overview with the guided demo button.
- Completed replay with the latest signal and four-event timeline.
- Case desk with the model reasons, customer timeline, and audit form.
- Model lab with the test metrics, threshold workbench, and calibration chart.

Capture screenshots after the page finishes updating. Use synthetic demo data only. The screenshots are supporting evidence and the live demo remains the interactive walkthrough.
