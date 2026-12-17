"""Live transaction scoring."""
from __future__ import annotations

import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import plotly.express as px
import streamlit as st

from components.api_client import get_api_client
from components.theme import apply_theme
from components.ui import page_header, style_figure, render_sidebar

st.set_page_config(page_title="Live Scoring | SentinelGuard", page_icon="⚡", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Sign in from the main page to access Live Scoring.")
    st.stop()

render_sidebar()

page_header("Live Transaction Scoring", "Enter transaction details and evaluate the fraud risk.")

with st.form("live_scoring_form"):
    left, right = st.columns(2)
    with left:
        st.subheader("Payment details")
        account_id = st.text_input("Account ID", value="ACC-10001")
        amount = st.number_input("Amount", min_value=0.01, max_value=1_000_000.0, value=250.0, step=10.0)
        currency = st.selectbox("Currency", ["USD", "EUR", "GBP", "INR", "AUD", "CAD"])
        transaction_type = st.selectbox("Transaction type", ["purchase", "transfer", "withdrawal", "deposit", "refund"])
        channel = st.selectbox("Channel", ["mobile", "web", "atm", "branch", "pos"])
    with right:
        st.subheader("Merchant and location")
        merchant_category = st.selectbox(
            "Merchant category",
            ["groceries", "electronics", "travel", "gaming", "crypto", "clothing", "dining", "atm"],
        )
        country_options = ["US", "GB", "DE", "FR", "IN", "RU", "NG", "BR", "CA"]
        country = st.selectbox("Transaction country", country_options, index=0)
        home_country = st.selectbox("Customer home country", country_options, index=0)
        customer_history = st.number_input("Account age (days)", min_value=0, max_value=5000, value=420)

    with st.expander("Additional risk signals"):
        a, b, c = st.columns(3)
        with a:
            is_new_device = st.checkbox("New device")
            device_risk_score = st.slider("Device risk", 0.0, 1.0, 0.1, 0.05)
        with b:
            ip_risk_score = st.slider("IP risk", 0.0, 1.0, 0.1, 0.05)
            velocity_1h = st.number_input("Transactions in last hour", 0, 50, 1)
        with c:
            prior_failures = st.number_input("Previous login/PIN failures", 0, 10, 0)
            shared_device_accounts = st.number_input("Accounts on this device", 1, 50, 1)

    submitted = st.form_submit_button("Score transaction", type="primary", use_container_width=True)

if submitted:
    payload = {
        "transaction_id": str(uuid.uuid4()),
        "account_id": account_id.strip(),
        "amount": float(amount),
        "currency": currency,
        "transaction_type": transaction_type,
        "merchant_category": merchant_category,
        "channel": channel,
        "country": country,
        "home_country": home_country,
        "customer_history": int(customer_history),
        "is_new_device": bool(is_new_device),
        "device_risk_score": float(device_risk_score),
        "ip_risk_score": float(ip_risk_score),
        "velocity_1h": int(velocity_1h),
        "prior_failures": int(prior_failures),
        "shared_device_accounts": int(shared_device_accounts),
    }
    with st.spinner("Scoring transaction..."):
        response = api.score_transaction(payload)
    if response:
        st.session_state["last_scoring_result"] = response

result = st.session_state.get("last_scoring_result")
if result:
    st.divider()
    tier = str(result.get("risk_tier", "LOW")).upper()
    score = int(result.get("risk_score", 0) or 0)
    probability = float(result.get("fraud_probability", 0) or 0) * 100

    if tier in {"HIGH", "CRITICAL"}:
        st.error(f"{tier} RISK · Risk score {score}/100")
    elif tier == "MEDIUM":
        st.warning(f"MEDIUM RISK · Risk score {score}/100")
    else:
        st.success(f"LOW RISK · Risk score {score}/100")

    k1, k2, k3 = st.columns(3)
    k1.metric("Fraud probability", f"{probability:.2f}%")
    k2.metric("Risk score", f"{score}/100")
    k3.metric("Processing time", f"{float(result.get('processing_ms', 0) or 0):.1f} ms")

    st.subheader("Model explanation")
    st.write(result.get("explanation_text") or "No explanation was returned.")
    st.markdown(f"**Recommended action:** {result.get('recommended_action', 'Review')}")

    features = result.get("top_shap_features") or []
    findings = result.get("rule_findings") or []
    feature_col, rules_col = st.columns(2)
    with feature_col:
        st.subheader("Important risk signals")
        if features:
            df = pd.DataFrame(features)
            if "shap_value" in df and "feature" in df:
                df = df.sort_values("shap_value", key=lambda s: s.abs(), ascending=True).tail(10)
                fig = px.bar(
                    df, x="shap_value", y="feature", orientation="h",
                    color="shap_value", color_continuous_scale=["#159B82", "#F47B20"],
                    labels={"shap_value": "Contribution", "feature": "Signal"},
                )
                st.plotly_chart(style_figure(fig, max(250, 30 * len(df))), use_container_width=True)
            else:
                st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.caption("Feature-level explanation is not available.")
    with rules_col:
        st.subheader("Triggered rules")
        if findings:
            for item in findings:
                st.markdown(
                    f"**{item.get('rule_name', 'Risk rule')}** · "
                    f"{item.get('severity', 'MEDIUM')} · "
                    f"+{item.get('score_contribution', 0)} points"
                )
                st.caption(item.get("description") or "")
        else:
            st.caption("No rule findings were returned.")
else:
    st.caption("The scoring result will appear here after you submit a transaction.")
