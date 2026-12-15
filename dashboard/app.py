"""Sentinel: interactive analyst workspace for simulated transaction risk."""
import json
import os
import time
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pandas as pd
import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
API_LINK_BASE = os.getenv("API_LINK_BASE", "http://localhost:8000").rstrip("/")
st.set_page_config(page_title="Sentinel | Risk Operations", page_icon="🛡️", layout="wide")

st.markdown("""
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
  .stApp { background: radial-gradient(ellipse at 7% 0%, #14253d 0, #0a101b 43%, #0a101b 100%); font-family: 'Manrope', sans-serif; }
  [data-testid="stHeader"] { background: transparent; }
  .block-container { max-width: 1500px; padding-top: 1.5rem; padding-bottom: 3rem; }
  [data-testid="stSidebar"] { background: #0e1725; border-right: 1px solid #24334a; }
  [data-testid="stMetric"] { background: linear-gradient(145deg,#17243a,#101a2a); border: 1px solid #2b3c56; padding: 1rem 1.1rem; border-radius: 15px; }
  [data-testid="stMetricLabel"] { color: #a9bad0; }
  [data-testid="stMetricValue"] { color: #f4f7fb; }
  [data-testid="stTabs"] button { font-weight: 650; }
  [data-testid="stAlert"] { border-radius: 12px; }
  div.stButton > button[kind="primary"] { background: linear-gradient(90deg,#0f9b8e,#20b8a6); border: 0; color: #061d21; font-weight: 800; border-radius: 10px; min-height: 2.8rem; }
  .eyebrow { color:#43d9c2; letter-spacing:.17em; font:500 11px 'DM Mono',monospace; }
  .hero { border:1px solid #263851; border-radius:20px; padding:24px 28px; background:linear-gradient(115deg,rgba(24,43,67,.94),rgba(15,27,44,.74)); margin:8px 0 18px; }
  .hero h1 { margin:.25rem 0 .45rem; font-size:2.1rem; letter-spacing:-.045em; }
  .hero p { color:#afbed0; margin:0; }
  .card { border:1px solid #263851; border-radius:16px; padding:18px 20px; background:rgba(17,29,46,.78); min-height:112px; }
  .card-label { color:#91a5bc; font-size:12px; letter-spacing:.08em; text-transform:uppercase; }
  .card-value { font-size:25px; font-weight:800; padding-top:9px; }
  .card-note { color:#91a5bc; font-size:12px; padding-top:2px; }
  .decision-card { min-height: 132px; }
  .decision-value { font-size: clamp(18px, 1.5vw, 25px); font-weight: 800; padding-top: 10px; overflow-wrap: anywhere; }
  .mono { font-family:'DM Mono',monospace; }
</style>
""", unsafe_allow_html=True)


def api_get(path, params=None):
    response = requests.get(f"{API_URL}{path}", params=params, timeout=8)
    response.raise_for_status()
    return response.json()


def api_link(path):
    return f"{API_LINK_BASE}{path}" if API_LINK_BASE else path


def fetch_workspace_data():
    try:
        return (api_get("/metrics"), api_get("/transactions", {"limit": 500}),
                api_get("/health"), api_get("/cases", {"limit": 500}), None)
    except (requests.RequestException, ValueError) as exc:
        return {}, [], {}, [], str(exc)


def score_transaction(customer, amount, merchant, distance, timestamp):
    payload = {"user_id": customer, "amount": amount, "merchant_category": merchant,
        "distance_from_home_km": distance, "timestamp": timestamp}
    request_started = time.perf_counter()
    response = requests.post(f"{API_URL}/predict", json=payload, timeout=30)
    response.raise_for_status()
    result = response.json()
    result["request_round_trip_ms"] = (time.perf_counter() - request_started) * 1000
    return result


def api_post(path, payload):
    response = requests.post(f"{API_URL}{path}", json=payload, timeout=30)
    response.raise_for_status()
    return response.json()


def parse_reasons(value):
    if isinstance(value, list):
        return value
    try:
        return json.loads(value or "[]")
    except (TypeError, json.JSONDecodeError):
        return []


def display_action(value):
    return {"APPROVE": "Approve", "FLAG_FOR_OTP": "OTP review", "BLOCK": "Block"}.get(
        value, str(value).replace("_", " ").title())


def format_timestamp(value):
    parsed = pd.to_datetime(value, utc=True, errors="coerce")
    return value if pd.isna(parsed) else parsed.strftime("%d %b %Y · %H:%M UTC")


def launch_scenario():
    st.session_state["_pending_workspace_page"] = "Live simulator"
    st.session_state["launch_scenario"] = "Overnight · distant electronics"


def open_workspace_page(name):
    st.session_state["_pending_workspace_page"] = name


def start_guided_replay():
    st.session_state["_pending_workspace_page"] = "Incident replay"
    st.session_state["start_guided_replay"] = True


def action_counts(frame):
    order = ["APPROVE", "FLAG_FOR_OTP", "BLOCK"]
    counts = frame["action"].value_counts().reindex(order, fill_value=0)
    return counts.rename_axis("Decision").reset_index(name="Transactions")


if "_pending_workspace_page" in st.session_state:
    st.session_state["workspace_page"] = st.session_state.pop("_pending_workspace_page")

metrics, transactions, health, cases, api_error = fetch_workspace_data()
history = pd.DataFrame(transactions)
if "transaction_id" not in history.columns and "id" in history.columns:
    history = history.rename(columns={"id": "transaction_id"})

with st.sidebar:
    st.markdown("# 🛡️ Sentinel")
    st.markdown('<span class="eyebrow">RISK OPERATIONS CENTER</span>', unsafe_allow_html=True)
    st.markdown("\n")
    page = st.radio("WORKSPACE", ["Overview", "Live simulator", "Case desk", "Incident replay",
        "Transaction explorer", "Model lab", "System health"],
        label_visibility="collapsed", key="workspace_page")
    st.markdown("---")
    if health.get("model_loaded"):
        st.success("Scoring engine online")
    elif api_error:
        st.error("Scoring engine unavailable")
    else:
        st.warning("Risk model loading")
    st.markdown(f"[Open interactive API docs ↗]({api_link('/docs')})")
    st.markdown("---")
    st.caption("DEMO ENVIRONMENT")
    st.caption("Synthetic training data · no real card or customer data")


def hero(kicker, title, subtitle):
    st.markdown(f'<section class="hero"><div class="eyebrow">{kicker}</div><h1>{title}</h1><p>{subtitle}</p></section>',
        unsafe_allow_html=True)


def show_score(result):
    risk = result["risk_percent"]
    action = result["action"].replace("_", " ")
    st.markdown(f"### Decision · <span class='mono'>#{result['transaction_id']}</span>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Fraud risk", f"{risk:.1f}%", action)
    c2.metric("Scoring API round trip", f"{result['request_round_trip_ms']:.1f} ms",
        f"API {result['api_processing_ms']:.1f} ms · model {result['model_latency_ms']:.1f} ms",
        help="Measured by the dashboard backend from the API request through the JSON response. API processing includes behavioral features, model scoring, SHAP explanations, and SQLite logging; model time covers probability prediction only.")
    next_step = {"APPROVE": "Approve payment", "FLAG_FOR_OTP": "Request one-time passcode",
        "BLOCK": "Block payment"}.get(result["action"], action)
    c3.markdown(f'<div class="card decision-card"><div class="card-label">Suggested next step</div>'
        f'<div class="decision-value">{next_step}</div><div class="card-note">Policy recommendation · analyst review may apply</div></div>',
        unsafe_allow_html=True)
    st.progress(min(max(float(result["risk_score"]), 0), 1))
    left, right = st.columns([1, 1.35])
    with left:
        st.markdown("#### Why the model reacted")
        for reason in result.get("reasons", []):
            st.markdown(f"- {reason}")
        with st.expander("Inspect engineered behavior features"):
            st.json(result.get("features", {}))
    with right:
        st.markdown("#### Model contribution")
        st.caption("SHAP values are raw model-score units, not percentage points of the calibrated risk probability.")
        impacts = result.get("explanations", [])
        if impacts:
            impact_frame = pd.DataFrame(impacts)
            impact_frame["feature"] = impact_frame["feature"].str.replace("_", " ")
            st.bar_chart(impact_frame.set_index("feature")["contribution"], horizontal=True, color="#20b8a6")
        else:
            st.caption("No material SHAP contributions were returned for this transaction.")
    st.caption("SHAP explains this model output; it does not establish causation or regulatory compliance.")


if page == "Overview":
    hero("LIVE RISK INTELLIGENCE  /  ANALYST WORKSPACE", "Know the signal behind every swipe.",
        "A simulated payment journey from behavioral features to an explainable decision, with model trade-offs in view.")
    if api_error:
        st.warning(f"The scoring API could not be reached: {api_error}")
    st.info("Portfolio demonstration using synthetic transactions. All activity and performance figures below are generated demo data.", icon="ℹ️")
    st.markdown("### A 90-second guided demo")
    guide1, guide2, guide3 = st.columns(3)
    guide1.markdown("**1 · Replay**  \nSend four fictional payments through the live scoring API.")
    guide2.markdown("**2 · Explain**  \nWatch risk signals change and inspect the model's reasons.")
    guide3.markdown("**3 · Review**  \nOpen the case desk and append an analyst disposition.")
    replay_button, single_button = st.columns([1, 1])
    replay_button.button("▶ Start guided incident replay", type="primary", width="stretch",
        on_click=start_guided_replay)
    single_button.button("Try one suspicious payment", width="stretch", on_click=launch_scenario)
    count = len(history)
    flagged = int(history["action"].isin(["FLAG_FOR_OTP", "BLOCK"]).sum()) if count else 0
    blocked = int((history["action"] == "BLOCK").sum()) if count else 0
    avg_risk = float(history["risk_score"].mean()) if count else 0.0
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Scored in demo", f"{count:,}", "Recent event log")
    m2.metric("Sent to verification", f"{flagged:,}", f"{flagged/count:.0%} of shown" if count else "Awaiting first score")
    m3.metric("Block recommendations", f"{blocked:,}", "Model policy output")
    m4.metric("Mean demo risk", f"{avg_risk:.1%}" if count else "—", "Recent scored activity")
    st.markdown("\n")
    col_a, col_b = st.columns([1.15, .85])
    with col_a:
        st.markdown("### Decision stream")
        st.caption("Latest simulated transactions scored by this local demo.")
        if count:
            recent = history.head(12).copy()
            recent["risk_score"] = recent["risk_score"].map(lambda x: f"{x:.1%}")
            st.dataframe(recent[[c for c in ["transaction_id", "user_id", "amount", "merchant_category", "risk_score", "action"] if c in recent]],
                hide_index=True, width="stretch")
        else:
            st.markdown("No scored events yet. Open **Live simulator** and run a scenario to seed the event stream.")
    with col_b:
        st.markdown("### Decision mix")
        if count:
            st.bar_chart(action_counts(history).set_index("Decision"), horizontal=True, color="#20b8a6")
        else:
            st.caption("Approve, OTP, and block recommendations will appear as you score demo payments.")

elif page == "Live simulator":
    hero("PAYMENT PLAYGROUND", "Simulate a card payment.",
        "Change the behavioral signals, score instantly, then inspect the recommendation and the reasons that shaped it.")
    scenarios = {
        "Everyday grocery": ("demo-grocery", 42.0, "grocery", 3.0, datetime.now(UTC)),
        "Overnight · distant electronics": ("demo-overnight", 1480.0, "electronics", 420.0,
            datetime.now(UTC).replace(hour=3, minute=17, second=0, microsecond=0) - timedelta(days=1)),
        "Travel · foreign merchant": ("demo-traveler", 760.0, "travel", 2800.0, datetime.now(UTC).replace(hour=1, minute=35, second=0, microsecond=0)),
        "Digital burst": ("demo-digital", 390.0, "digital_goods", 90.0, datetime.now(UTC).replace(minute=2, second=0, microsecond=0)),
    }
    scenario_names = list(scenarios)
    initial = st.session_state.pop("launch_scenario", scenario_names[0])
    if initial not in scenarios:
        initial = scenario_names[0]
    selected = st.selectbox("Choose a starting scenario", scenario_names, index=scenario_names.index(initial))
    customer0, amount0, merchant0, distance0, time0 = scenarios[selected]
    with st.form("transaction_form"):
        st.markdown("#### Transaction details")
        x1, x2, x3 = st.columns(3)
        customer = x1.text_input("Demo customer ID", value=customer0)
        amount = x2.number_input("Amount", min_value=1.0, max_value=100000.0, value=float(amount0), step=10.0)
        merchant = x3.selectbox("Merchant category", ["grocery", "fuel", "electronics", "travel", "dining", "digital_goods", "other"],
            index=["grocery", "fuel", "electronics", "travel", "dining", "digital_goods", "other"].index(merchant0))
        x4, x5 = st.columns(2)
        distance = x4.number_input("Distance from home (km)", min_value=0.0, max_value=50000.0, value=float(distance0), step=1.0)
        event_time = x5.datetime_input("Transaction time (UTC)", value=time0.replace(tzinfo=None))
        submitted = st.form_submit_button("Score this payment", type="primary", width="stretch")
    if submitted:
        try:
            result = score_transaction(customer, amount, merchant, distance, event_time.replace(tzinfo=UTC).isoformat())
            st.session_state["last_score"] = result
        except requests.RequestException as exc:
            st.error(f"Could not reach the scoring API: {exc}")
    if st.session_state.get("last_score"):
        st.markdown("---")
        show_score(st.session_state["last_score"])
    else:
        st.caption("Tip: the overnight or digital burst scenarios are designed to demonstrate unusual behavior signals.")

elif page == "Case desk":
    hero("HUMAN-IN-THE-LOOP REVIEW", "Turn risk signals into a case decision.",
        "Investigate flagged demo events, follow the customer timeline, and append an analyst disposition to the audit trail.")
    if api_error:
        st.error(f"The case service could not be reached: {api_error}")
    elif not cases:
        st.info("No flagged cases yet. Score a high-risk payment or run Incident replay to create a demo case.")
    else:
        queue_choice = st.selectbox("Case queue", ["Open cases", "All cases", "Reviewed cases"])
        if queue_choice == "Open cases":
            visible_cases = [case for case in cases if case.get("case_status") == "OPEN"]
        elif queue_choice == "Reviewed cases":
            visible_cases = [case for case in cases if case.get("case_status") == "REVIEWED"]
        else:
            visible_cases = cases
        if not visible_cases:
            st.success("There are no cases in this queue.")
        else:
            case_view = pd.DataFrame([{
                "Case": f"#{case['id']}",
                "Time (UTC)": format_timestamp(case["timestamp"]),
                "Customer": case["user_id"],
                "Payment": f"{case['amount']:,.2f} · {case['merchant_category'].replace('_', ' ')}",
                "Risk": f"{float(case['risk_score']):.1%}",
                "Decision": display_action(case["action"]),
                "Status": case.get("case_status", "OPEN").title(),
            } for case in visible_cases])
            st.dataframe(case_view, width="stretch", hide_index=True, column_config={
                "Case": st.column_config.TextColumn(width="small"),
                "Time (UTC)": st.column_config.TextColumn(width="medium"),
                "Customer": st.column_config.TextColumn(width="medium"),
                "Payment": st.column_config.TextColumn(width="medium"),
                "Risk": st.column_config.TextColumn(width="small"),
                "Decision": st.column_config.TextColumn(width="small"),
                "Status": st.column_config.TextColumn(width="small"),
            })
            case_by_id = {str(case["id"]): case for case in visible_cases}
            selected_case_id = st.selectbox("Investigate case", list(case_by_id),
                format_func=lambda value: f"#{value} · {case_by_id[value]['action']} · {case_by_id[value]['merchant_category']}")
            case = case_by_id[selected_case_id]
            st.markdown(f"### Case #{selected_case_id} · {case['action'].replace('_', ' ')}")
            left, right = st.columns([.9, 1.1])
            with left:
                st.metric("Model risk", f"{float(case['risk_score']):.1%}")
                st.write(f"**Customer:** `{case['user_id']}`")
                st.write(f"**Payment:** {case['amount']:,.2f} · {case['merchant_category'].replace('_', ' ')}")
                st.write(f"**Distance from home:** {case['distance_from_home_km']:,.1f} km")
                st.write(f"**Transaction time:** {format_timestamp(case['timestamp'])}")
                st.markdown("**Model reasons**")
                for reason in parse_reasons(case.get("reasons")):
                    st.markdown(f"- {reason}")
            with right:
                st.markdown("#### Customer activity timeline")
                customer_events = history[history["user_id"] == case["user_id"]].copy() if "user_id" in history else pd.DataFrame()
                if not customer_events.empty:
                    customer_events = customer_events.sort_values("timestamp")
                    customer_events["timestamp"] = customer_events["timestamp"].map(format_timestamp)
                    customer_events["risk_score"] = customer_events["risk_score"].map(lambda value: f"{value:.1%}")
                    timeline = pd.DataFrame({
                        "Time (UTC)": customer_events["timestamp"],
                        "Payment": customer_events.apply(lambda row: f"{row['amount']:,.2f} · {row['merchant_category'].replace('_', ' ')}", axis=1),
                        "Risk": customer_events["risk_score"],
                        "Decision": customer_events["action"].map(display_action),
                    })
                    st.dataframe(timeline, width="stretch", hide_index=True, column_config={
                        "Time (UTC)": st.column_config.TextColumn(width="medium"),
                        "Payment": st.column_config.TextColumn(width="medium"),
                        "Risk": st.column_config.TextColumn(width="small"),
                        "Decision": st.column_config.TextColumn(width="small"),
                    })
                else:
                    st.caption("No nearby activity is available for this demo customer.")
            st.markdown("#### Decision audit trail")
            st.caption("Model recommendation and explanation are shown above; analyst reviews are appended below in time order.")
            try:
                audit_events = api_get(f"/transactions/{case['id']}/reviews")
                if audit_events:
                    for audit_event in audit_events:
                        st.markdown(f"**{audit_event['outcome'].replace('_', ' ').title()}** · {audit_event['created_at']}")
                        st.write(audit_event.get("note") or "No analyst note added.")
                else:
                    st.info("No analyst dispositions recorded yet.")
            except (requests.RequestException, ValueError):
                st.warning("The analyst review history could not be loaded.")
            with st.form(f"review_case_{selected_case_id}"):
                st.markdown("#### Record an analyst disposition")
                outcome = st.selectbox("Disposition", ["CONFIRMED_FRAUD", "CLEARED", "OTP_VERIFIED"],
                    format_func=lambda value: value.replace("_", " ").title())
                note = st.text_area("Case note (demo only)", max_chars=500,
                    placeholder="What did the analyst observe or verify?")
                save_review = st.form_submit_button("Add to audit trail", type="primary", width="stretch")
            if save_review:
                try:
                    api_post(f"/transactions/{case['id']}/review", {"outcome": outcome, "note": note})
                    st.success("Disposition saved to the local demo audit trail.")
                    st.rerun()
                except requests.RequestException as exc:
                    st.error(f"Could not save the review: {exc}")
    st.caption("Analyst dispositions are append-only demo records. They do not retrain the model or represent a real bank investigation.")

elif page == "Incident replay":
    hero("REPLAYABLE FRAUD SCENARIO", "Watch a customer journey unfold.",
        "A synthetic timeline sends each payment through the live scoring API so you can see normal behavior turn into a suspicious burst.")
    st.info("This replay creates four synthetic events for a new demo customer. It writes to the local demo log and can be investigated in Case desk.", icon="ℹ️")
    start_from_overview = st.session_state.pop("start_guided_replay", False)
    if st.button("▶ Replay overnight incident", type="primary", width="stretch") or start_from_overview:
        replay_user = f"replay-{uuid4().hex[:8]}"
        first_time = datetime.now(UTC).replace(hour=20, minute=45, second=0, microsecond=0) - timedelta(days=1)
        scenario = [
            ("Everyday grocery", 28.40, "grocery", 3.2, first_time),
            ("Evening dining", 19.80, "dining", 4.1, first_time + timedelta(minutes=12)),
            ("Overnight digital purchase", 220.00, "digital_goods", 42.0, first_time + timedelta(hours=6, minutes=24)),
            ("Distant electronics purchase", 1620.00, "electronics", 930.0, first_time + timedelta(hours=6, minutes=31)),
        ]
        replay_rows = []
        progress = st.progress(0, text="Starting synthetic transaction stream…")
        stream = st.empty()
        try:
            for index, (label, amount_value, merchant, distance_value, event_time) in enumerate(scenario, start=1):
                scored = score_transaction(replay_user, amount_value, merchant, distance_value, event_time.isoformat())
                replay_rows.append({"event": label, "time": event_time.strftime("%d %b · %H:%M UTC"),
                    "amount": amount_value, "merchant": merchant.replace("_", " "),
                    "risk": scored["risk_percent"], "decision": scored["action"].replace("_", " "),
                    "id": scored["transaction_id"], "reasons": scored.get("reasons", [])})
                progress.progress(index / len(scenario), text=f"Scored event {index} of {len(scenario)} · {label}")
                with stream.container():
                    st.dataframe(pd.DataFrame([{**row, "risk": f"{row['risk']:.1f}%"} for row in replay_rows])[
                        ["event", "time", "amount", "merchant", "risk", "decision"]],
                        width="stretch", hide_index=True)
                    current = replay_rows[-1]
                    st.markdown(f"**Latest signal:** {current['event']} → **{current['decision']}** ({current['risk']:.1f}% risk)")
                    for reason in current["reasons"][:2]:
                        st.markdown(f"- {reason}")
                time.sleep(.45)
            st.session_state["last_incident_replay"] = {"user_id": replay_user, "events": replay_rows}
            st.success("Replay complete. Open Case desk and search the flagged events for this customer.")
            st.caption(f"Replay customer ID: `{replay_user}`")
            st.button("Continue to this customer's case desk →", type="primary", width="stretch",
                on_click=open_workspace_page, args=("Case desk",))
        except requests.RequestException as exc:
            st.error(f"The replay stopped because the scoring API could not be reached: {exc}")
    elif st.session_state.get("last_incident_replay"):
        prior = st.session_state["last_incident_replay"]
        st.caption(f"Latest replay customer: `{prior['user_id']}` · {len(prior['events'])} scored events. Re-run to create a fresh customer timeline.")
        replay_frame = pd.DataFrame([{**row, "risk": f"{row['risk']:.1f}%"} for row in prior["events"]])
        st.dataframe(replay_frame[["event", "time", "amount", "merchant", "risk", "decision"]],
            width="stretch", hide_index=True)
        st.button("Continue to this customer's case desk →", type="primary", width="stretch",
            on_click=open_workspace_page, args=("Case desk",))

elif page == "Transaction explorer":
    hero("EVENT INVESTIGATION", "Explore the decision trail.",
        "Filter scored demo activity, inspect a payment, and export the current view for further analysis.")
    if history.empty:
        st.info("No activity to inspect yet. Score a transaction in Live simulator to create the first event.")
    else:
        f1, f2, f3 = st.columns(3)
        actions = sorted(history["action"].dropna().unique().tolist())
        merchants = sorted(history["merchant_category"].dropna().unique().tolist())
        chosen_actions = f1.multiselect("Decision", actions, default=actions)
        chosen_merchants = f2.multiselect("Merchant", merchants, default=merchants)
        min_risk = f3.slider("Minimum risk score", 0.0, 1.0, 0.0, .01, format="%.0f%%")
        filtered = history[history["action"].isin(chosen_actions) & history["merchant_category"].isin(chosen_merchants) & (history["risk_score"] >= min_risk)].copy()
        a, b, c = st.columns(3)
        a.metric("Matching events", len(filtered))
        b.metric("Mean risk", f"{filtered['risk_score'].mean():.1%}" if len(filtered) else "—")
        c.metric("OTP or block", int(filtered["action"].isin(["FLAG_FOR_OTP", "BLOCK"]).sum()))
        if not filtered.empty:
            event_view = pd.DataFrame({
                "Event": filtered["transaction_id"].map(lambda value: f"#{value}"),
                "Time (UTC)": filtered["timestamp"].map(format_timestamp),
                "Customer": filtered["user_id"],
                "Payment": filtered.apply(lambda row: f"{row['amount']:,.2f} · {row['merchant_category'].replace('_', ' ')}", axis=1),
                "Risk": filtered["risk_score"].map(lambda value: f"{value:.1%}"),
                "Decision": filtered["action"].map(display_action),
            })
            st.dataframe(event_view, width="stretch", hide_index=True, column_config={
                "Event": st.column_config.TextColumn(width="small"),
                "Time (UTC)": st.column_config.TextColumn(width="medium"),
                "Customer": st.column_config.TextColumn(width="medium"),
                "Payment": st.column_config.TextColumn(width="medium"),
                "Risk": st.column_config.TextColumn(width="small"),
                "Decision": st.column_config.TextColumn(width="small"),
            })
            options = filtered["transaction_id"].astype(str).tolist()
            selected_id = st.selectbox("Open an event", options)
            event = filtered[filtered["transaction_id"].astype(str) == selected_id].iloc[0]
            with st.expander(f"Transaction #{selected_id} · {event.get('action', '')}", expanded=True):
                l, r = st.columns(2)
                l.json({key: event.get(key) for key in ["user_id", "amount", "merchant_category", "timestamp", "distance_from_home_km", "risk_score", "action"]})
                r.markdown("**Stored decision reasons**")
                for reason in parse_reasons(event.get("reasons")):
                    r.markdown(f"- {reason}")
            st.download_button("Export filtered events as CSV", filtered.to_csv(index=False),
                file_name="sentinel-filtered-events.csv", mime="text/csv")
        else:
            st.warning("No demo events match these filters.")

elif page == "Model lab":
    hero("MODEL VALIDATION", "Tune the fraud and friction balance.",
        "Inspect chronological test metrics, compare ranking quality with a no-skill baseline, and explore threshold trade-offs on synthetic validation data.")
    if not metrics:
        st.warning("Model metrics are unavailable until the scoring API is ready.")
    else:
        p, baseline, f, r, prevalence = st.columns(5)
        p.metric("Chronological PR-AUC", f"{metrics.get('pr_auc', 0):.3f}")
        baseline.metric("No-skill PR-AUC", f"{metrics.get('random_baseline_pr_auc', metrics.get('fraud_rate', 0)):.3f}",
            help="For a no-skill ranking, expected PR-AUC equals the positive-class prevalence in the chronological test slice.")
        f.metric("F1 at selected threshold", f"{metrics.get('f1', 0):.3f}")
        r.metric("Recall at 1% FPR", f"{metrics.get('recall_at_1pct_fpr', 0):.3f}")
        prevalence.metric("Synthetic test fraud rate", f"{metrics.get('fraud_rate', 0):.2%}")
        st.markdown("### Threshold workbench")
        st.write("Moving the threshold changes how many payments are caught and how many genuine customers may be interrupted. These estimates come from the validation slice.")
        curve = metrics.get("validation_threshold_curve", [])
        if curve:
            default = float(metrics.get("threshold", .35))
            threshold = st.slider("Review threshold", .01, .99, min(.99, max(.01, default)), .01, key="lab_threshold")
            chosen = min(curve, key=lambda row: abs(row["threshold"] - threshold))
            t1, t2, t3, t4 = st.columns(4)
            t1.metric("Validation precision", f"{chosen['precision']:.1%}")
            t2.metric("Validation recall", f"{chosen['recall']:.1%}")
            t3.metric("False-positive rate", f"{chosen['false_positive_rate']:.1%}")
            t4.metric("Selected threshold", f"{chosen['threshold']:.0%}")
            curve_frame = pd.DataFrame(curve).set_index("threshold")[["precision", "recall", "false_positive_rate"]]
            st.line_chart(curve_frame)
            st.caption("The slider is an offline validation estimate. Live action thresholds are set by OTP_THRESHOLD and BLOCK_THRESHOLD on the API.")
        calibration = metrics.get("calibration_curve", [])
        if calibration:
            calibration_frame = pd.DataFrame(calibration).set_index("mean_predicted_risk")
            calibration_frame["Perfect calibration"] = calibration_frame.index
            st.markdown("### Probability calibration · chronological test slice")
            st.metric("Brier score", f"{metrics.get('brier_score', 0):.3f}",
                help="Mean squared error of predicted fraud probabilities; lower is better.")
            st.line_chart(calibration_frame)
            st.caption("Each point groups test transactions into a predicted-risk decile. The diagonal shows perfect calibration. All data is synthetic.")
        with st.expander("How to read these metrics"):
            st.markdown("- **PR-AUC** measures ranking quality for the rare positive class; compare it with the no-skill baseline, which equals test fraud prevalence.\n- **Recall at 1% FPR** asks how much fraud is caught when false positives are capped at 1% on the test slice.\n- **F1** summarizes precision and recall at one selected operating point.\n- **Brier score and calibration curve** show whether probability estimates align with observed outcomes on the held-out chronological test slice.\n- Every number here comes from synthetic data and is not evidence of bank performance.")

elif page == "System health":
    hero("SERVICE STATUS", "The demo stack, at a glance.",
        "Check the local scoring service, see how the application is wired, and open the API contract.")
    if api_error:
        st.error(f"API health request failed: {api_error}")
    else:
        h1, h2, h3 = st.columns(3)
        h1.metric("API status", health.get("status", "unknown").upper())
        h2.metric("Risk model", "Loaded" if health.get("model_loaded") else "Not loaded")
        h3.metric("Recent local events", len(history))
    st.markdown("### Service map")
    st.markdown("`Streamlit analyst workspace` → `FastAPI /predict` → `behavioral features` → `SMOTENC + XGBoost pipeline` → `risk probability + SHAP` → `SQLite event log`")
    st.markdown("### API links")
    st.markdown(f"- [Interactive API docs ↗]({api_link('/docs')})\n- [Health endpoint ↗]({api_link('/health')})\n- [Model metrics ↗]({api_link('/metrics')})")
    st.markdown("### Operational boundaries")
    st.markdown("This is a single-node portfolio demo. Local SQLite is intended for exploration. The model was trained on generated synthetic patterns; use representative governed data, calibration, monitoring, and institution-specific validation before any real decision use.")

st.markdown("---")
st.caption("SENTINEL · SIMULATED TRANSACTION RISK · Educational portfolio project")
