"""SentinelGuard – Real-Time Fraud Scoring & SHAP Explainability."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import uuid
import streamlit as st
from components.theme import apply_theme

apply_theme()
import plotly.graph_objects as go
from components.api_client import get_api_client

st.set_page_config(page_title="Live Scoring | SentinelGuard", page_icon="⚡", layout="wide")
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Live Scoring.")
    st.stop()

st.title("⚡ Real-Time Transaction Scoring & SHAP Explainer")
st.markdown("Submit a transaction payload to get real-time risk classification and explainable feature contributions.")

# ── Preset Buttons ─────────────────────────────────────────────────────────────
st.subheader("💡 Load Test Scenario Presets")
p1, p2, p3 = st.columns(3)

if p1.button("🟢 Normal Retail Purchase", use_container_width=True):
    st.session_state["p_amount"] = 45.50
    st.session_state["p_type"] = "purchase"
    st.session_state["p_cat"] = "groceries"
    st.session_state["p_chan"] = "pos"
    st.session_state["p_country"] = "US"
    st.session_state["p_new_dev"] = False
    st.session_state["p_dev_risk"] = 0.05
    st.session_state["p_ip_risk"] = 0.05
    st.session_state["p_velocity"] = 1
    st.session_state["p_failures"] = 0

if p2.button("🟡 High-Risk Foreign Withdrawal", use_container_width=True):
    st.session_state["p_amount"] = 2800.00
    st.session_state["p_type"] = "withdrawal"
    st.session_state["p_cat"] = "atm"
    st.session_state["p_chan"] = "atm"
    st.session_state["p_country"] = "RU"
    st.session_state["p_new_dev"] = True
    st.session_state["p_dev_risk"] = 0.85
    st.session_state["p_ip_risk"] = 0.90
    st.session_state["p_velocity"] = 5
    st.session_state["p_failures"] = 2

if p3.button("🔴 Account Takeover Large Transfer", use_container_width=True):
    st.session_state["p_amount"] = 9500.00
    st.session_state["p_type"] = "transfer"
    st.session_state["p_cat"] = "crypto"
    st.session_state["p_chan"] = "web"
    st.session_state["p_country"] = "NG"
    st.session_state["p_new_dev"] = True
    st.session_state["p_dev_risk"] = 0.95
    st.session_state["p_ip_risk"] = 0.92
    st.session_state["p_velocity"] = 8
    st.session_state["p_failures"] = 3

st.divider()

# ── Transaction Input Form ────────────────────────────────────────────────────
with st.form("scoring_form"):
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("##### 💳 Transaction Details")
        account_id = st.text_input("Account ID", value="ACC-998241")
        amount = st.number_input("Amount ($)", min_value=0.01, max_value=1_000_000.0, value=st.session_state.get("p_amount", 125.0), step=10.0)
        currency = st.selectbox("Currency", ["USD", "EUR", "GBP", "INR", "AUD", "CAD"], index=0)
        txn_type = st.selectbox("Transaction Type", ["purchase", "transfer", "withdrawal", "deposit", "refund"], index=["purchase", "transfer", "withdrawal", "deposit", "refund"].index(st.session_state.get("p_type", "purchase")))
        channel = st.selectbox("Channel", ["mobile", "web", "atm", "branch", "pos"], index=["mobile", "web", "atm", "branch", "pos"].index(st.session_state.get("p_chan", "mobile")))

    with col2:
        st.markdown("##### 📍 Location & Merchant")
        merchant_cat = st.selectbox("Merchant Category", ["groceries", "electronics", "travel", "gaming", "crypto", "clothing", "dining", "atm"], index=["groceries", "electronics", "travel", "gaming", "crypto", "clothing", "dining", "atm"].index(st.session_state.get("p_cat", "electronics")))
        country = st.selectbox("Transaction Country", ["US", "GB", "DE", "FR", "IN", "RU", "NG", "BR", "CA"], index=["US", "GB", "DE", "FR", "IN", "RU", "NG", "BR", "CA"].index(st.session_state.get("p_country", "US")))
        home_country = st.text_input("Home Country", value="US")
        customer_history = st.number_input("Account Age (Days)", min_value=0, max_value=5000, value=420)

    with col3:
        st.markdown("##### 📱 Device & Behavior Signals")
        is_new_device = st.checkbox("New Device Detected", value=st.session_state.get("p_new_dev", False))
        device_risk = st.slider("Device Risk Score (0-1)", 0.0, 1.0, float(st.session_state.get("p_dev_risk", 0.15)), step=0.05)
        ip_risk = st.slider("IP / Proxy Risk Score (0-1)", 0.0, 1.0, float(st.session_state.get("p_ip_risk", 0.10)), step=0.05)
        velocity_1h = st.number_input("Velocity (txns in last hour)", min_value=0, max_value=50, value=int(st.session_state.get("p_velocity", 1)))
        prior_failures = st.number_input("Prior PIN/Password Failures", min_value=0, max_value=10, value=int(st.session_state.get("p_failures", 0)))

    submit = st.form_submit_button("⚡ Evaluate Transaction Risk", type="primary", use_container_width=True)

# ── Scoring Output ────────────────────────────────────────────────────────────
if submit:
    payload = {
        "transaction_id": str(uuid.uuid4()),
        "account_id": account_id,
        "amount": float(amount),
        "currency": currency,
        "transaction_type": txn_type,
        "merchant_category": merchant_cat,
        "channel": channel,
        "country": country,
        "home_country": home_country,
        "is_new_device": is_new_device,
        "device_risk_score": float(device_risk),
        "ip_risk_score": float(ip_risk),
        "velocity_1h": int(velocity_1h),
        "prior_failures": int(prior_failures),
        "customer_history": int(customer_history),
    }

    with st.spinner("Executing ML Model + SHAP Explainer + Heuristic Rules..."):
        res = api.score_transaction(payload)

    if res:
        st.divider()
        st.subheader("🎯 Risk Evaluation Results")

        tier = res.get("risk_tier", "LOW").upper()
        prob = res.get("fraud_probability", 0.0)
        score = res.get("risk_score", 0)
        rec = res.get("recommended_action", "APPROVE")
        latency = res.get("processing_ms", 0.0)

        # Decision Header
        color_map = {
            "LOW": ("#d4edda", "#155724", "🟢 ALLOW / APPROVE"),
            "MEDIUM": ("#fff3cd", "#856404", "🟡 STEP-UP MFA / REVIEW"),
            "HIGH": ("#f8d7da", "#721c24", "🟠 SUSPEND / INVESTIGATE"),
            "CRITICAL": ("#f5c6cb", "#721c24", "🔴 IMMEDIATE BLOCK"),
        }
        bg, fg, title = color_map.get(tier, ("#e2e3e5", "#383d41", "INCONCLUSIVE"))

        st.markdown(
            f"""
            <div style="background-color: {bg}; color: {fg}; padding: 18px; border-radius: 8px; margin-bottom: 20px;">
                <h3 style="margin: 0;">{title} – Tier: {tier}</h3>
                <p style="margin: 5px 0 0 0; font-size: 16px;">Recommended Action: <b>{rec}</b> | Decision Time: <b>{latency:.1f}ms</b> | Policy: <b>{res.get('policy_version')}</b></p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Risk Score", f"{score} / 100")
        c2.metric("Fraud Probability", f"{prob * 100:.2f}%")
        c3.metric("Decision Latency", f"{latency:.1f} ms")
        c4.metric("Model ID", res.get("model_id", "N/A"))

        # Explanation & Rules
        col_shap, col_rules = st.columns([1.4, 1])

        with col_shap:
            st.markdown("#### 🔬 SHAP Feature Contributions")
            shap_items = res.get("top_shap_features", [])
            if shap_items:
                features = [item["feature"] for item in reversed(shap_items)]
                values = [item["shap_value"] for item in reversed(shap_items)]
                colors = ["#d9534f" if v > 0 else "#5cb85c" for v in values]

                fig = go.Figure(
                    go.Bar(
                        x=values,
                        y=features,
                        orientation="h",
                        marker_color=colors,
                        text=[f"{v:+.3f}" for v in values],
                        textposition="auto",
                    )
                )
                fig.update_layout(
                    title="Top Factors Influencing Model Output (+ Increases Risk, - Reduces Risk)",
                    xaxis_title="SHAP Value (Impact on Log-Odds)",
                    height=360,
                    margin=dict(l=10, r=10, t=35, b=20),
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Feature importance data not returned.")

        with col_rules:
            st.markdown("#### 📋 Policy & Rule Findings")
            st.info(f"**Narrative:** {res.get('explanation_text', 'No narrative available.')}")

            rules = res.get("rule_findings", [])
            if rules:
                for r in rules:
                    sev = r.get("severity", "MEDIUM")
                    badge = "🔴" if sev in ("HIGH", "CRITICAL") else "🟡"
                    st.markdown(f"- {badge} **{r.get('rule_name')}** (+{r.get('score_contribution')} pts): {r.get('description')}")
            else:
                st.success("✓ No heuristic rule violations triggered.")
