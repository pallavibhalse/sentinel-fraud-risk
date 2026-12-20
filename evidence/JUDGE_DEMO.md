# Sentinel judge demo

## 90-second walkthrough

Open the [live dashboard](https://fraud-risk-analyst.onrender.com) before presenting. The free Render instance may take a minute or more to wake.

**0–15 seconds** — “Sentinel is a portfolio demo of how a payment risk analyst can review simulated transactions. It scores a payment, recommends an action, and shows the model's contributing signals.”

**15–40 seconds** — On Overview, select **Start guided incident replay**. Point out the two ordinary payments and the two sent for OTP review in the recorded example. Scores and recommendations depend on the current model and policy.

**40–65 seconds** — Select **Continue to this customer's case desk**. Open a flagged case and show the customer timeline, model reasons, and disposition form. Explain that analyst reviews are appended to the demo audit trail.

**65–90 seconds** — Open **Model lab**. Explain that the threshold slider explores validation trade-offs between catching fraud and interrupting genuine payments. The recorded synthetic test results were PR-AUC 0.262, F1 0.393, and recall at 1% false-positive rate 0.226.

## Close

“The project includes a reproducible local setup, automated checks, and a public deployment. The data is synthetic and the results do not establish real bank performance.”

## If the live service is slow

Open the dashboard ahead of the demo. If it is unavailable, use the [README](../README.md) for the architecture and local setup, and the [challenge evidence pack](CHALLENGE_EVIDENCE.md) for the dated verification record. The local setup requires Python 3.11 or newer.
