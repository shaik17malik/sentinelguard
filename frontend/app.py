"""SentinelGuard – Main Streamlit Application."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
from components.theme import apply_theme

apply_theme()
from components.api_client import get_api_client

st.set_page_config(
    page_title="SentinelGuard | Fraud Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

api = get_api_client()

# ── Sidebar Authentication & Status ──────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🛡️ SentinelGuard")
    st.caption("Real-Time Banking Fraud Intelligence")

    backend_ok = api.connection_ok()
    if backend_ok:
        st.success("● API Online (Port 8000)")
    else:
        st.error("○ API Offline – Start backend on port 8000")

    st.divider()

    # User Auth State
    token = st.session_state.get("token")
    user = st.session_state.get("user")

    if token and user:
        st.markdown(f"**Logged in as:** {user.get('full_name', 'User')}")
        st.caption(f"Role: `{user.get('role', 'analyst')}` | {user.get('email', '')}")

        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.pop("token", None)
            st.session_state.pop("user", None)
            st.rerun()

        st.divider()
        st.markdown("#### ⚡ Quick Actions")
        if st.button("🎲 Generate 5 Demo Transactions", use_container_width=True):
            with st.spinner("Generating stream..."):
                res = api.generate_demo(count=5)
                if res:
                    st.success(f"Generated {res.get('generated', 5)} transactions!")
                    st.rerun()
    else:
        st.info("Please log in to access the system.")

# ── Main Content Area ─────────────────────────────────────────────────────────
if not st.session_state.get("token"):
    st.title("🛡️ SentinelGuard Fraud Intelligence")
    st.markdown("Enterprise AI-driven transaction monitoring, explainable risk scoring, and alert triage.")

    col1, col2 = st.columns([1.2, 1])

    with col1:
        st.subheader("Sign In")
        email_input = st.text_input("Work Email", value="", placeholder="e.g. analyst@sentinelguard.demo")
        pass_input = st.text_input("Password", type="password", placeholder="Enter your password")

        if st.button("Sign In", type="primary", use_container_width=True):
            if not email_input or not pass_input:
                st.warning("Please enter both email and password.")
            else:
                with st.spinner("Authenticating..."):
                    res = api.login(email_input, pass_input)
                    if res and "access_token" in res:
                        st.session_state["token"] = res["access_token"]
                        st.session_state["user"] = {
                            "email": res.get("email"),
                            "role": res.get("role"),
                            "full_name": email_input.split("@")[0].replace(".", " ").title(),
                            "id": res.get("user_id"),
                        }
                        st.success("Login successful!")
                        st.rerun()

    with col2:
        st.subheader("Demo Credentials")
        st.markdown("Click any preset below to quickly authenticate:")

        if st.button("👑 Admin User (`admin@sentinelguard.demo`)", use_container_width=True):
            with st.spinner("Authenticating Admin..."):
                res = api.login("admin@sentinelguard.demo", "Admin@123!")
                if res and "access_token" in res:
                    st.session_state["token"] = res["access_token"]
                    st.session_state["user"] = {"email": res.get("email"), "role": res.get("role"), "full_name": "Admin User", "id": res.get("user_id")}
                    st.rerun()

        if st.button("🔍 Fraud Analyst (`analyst@sentinelguard.demo`)", use_container_width=True):
            with st.spinner("Authenticating Analyst..."):
                res = api.login("analyst@sentinelguard.demo", "Analyst@123!")
                if res and "access_token" in res:
                    st.session_state["token"] = res["access_token"]
                    st.session_state["user"] = {"email": res.get("email"), "role": res.get("role"), "full_name": "Fraud Analyst", "id": res.get("user_id")}
                    st.rerun()

        if st.button("📊 Read-Only Viewer (`viewer@sentinelguard.demo`)", use_container_width=True):
            with st.spinner("Authenticating Viewer..."):
                res = api.login("viewer@sentinelguard.demo", "Viewer@123!")
                if res and "access_token" in res:
                    st.session_state["token"] = res["access_token"]
                    st.session_state["user"] = {"email": res.get("email"), "role": res.get("role"), "full_name": "Dashboard Viewer", "id": res.get("user_id")}
                    st.rerun()

else:
    # ── Authenticated Executive Dashboard ──────────────────────────────────────
    st.title("🛡️ Operational Overview")
    st.markdown("Live banking transaction risk posture, active alerts, and model operations.")

    summary = api.get_analytics_summary()
    if summary:
        kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
        kpi1.metric("Total Transactions", f"{summary.get('total_transactions', 0):,}")
        kpi2.metric("Critical Alerts", f"{summary.get('critical_alerts', 0):,}")
        kpi3.metric("High Alerts", f"{summary.get('high_alerts', 0):,}")
        kpi4.metric("Avg Risk Score", f"{summary.get('avg_risk_score', 0.0):.2f}")
        kpi5.metric("Fraud Rate", f"{summary.get('fraud_rate_pct', 0.0):.2f}%")
    else:
        st.info("No transaction data yet. Use the sidebar button to generate demo transactions or score live transactions.")

    st.divider()

    col_left, col_right = st.columns([1.5, 1])

    with col_left:
        st.subheader("🚨 Recent High-Risk Alerts")
        alerts = api.get_alerts(page=1, page_size=6)
        if alerts and len(alerts) > 0:
            for alert in alerts[:5]:
                severity = alert.get("severity", "MEDIUM")
                badge = "🔴" if severity == "CRITICAL" else ("🟠" if severity == "HIGH" else "🟡")
                with st.container(border=True):
                    c1, c2, c3 = st.columns([3, 1, 1])
                    c1.markdown(f"{badge} **Alert #{alert.get('id', '')[:8]}** – Account `{alert.get('account_id', 'N/A')}`")
                    c1.caption(f"Reason: {alert.get('reason', 'High fraud probability')} | Status: `{alert.get('status', 'OPEN')}`")
                    c2.markdown(f"**Score:** `{alert.get('risk_score', 0):.3f}`")
                    c3.markdown(f"**Amount:** `${alert.get('amount', 0):,.2f}`")
        else:
            st.write("No active alerts currently in queue.")

    with col_right:
        st.subheader("⚡ Quick Navigation")
        with st.container(border=True):
            st.markdown("""
            - **[1_Live_Scoring](1_Live_Scoring)**: Real-time fraud scoring with SHAP waterfall explanations.
            - **[2_Alerts_Triage](2_Alerts_Triage)**: Review, assign, escalate or dismiss flagged alerts.
            - **[3_Batch_Scoring](3_Batch_Scoring)**: Upload CSV files to score thousands of transactions.
            - **[4_Analytics_Trends](4_Analytics_Trends)**: Visual breakdown of risk patterns & temporal trends.
            - **[5_Model_Governance](5_Model_Governance)**: Confusion matrix, feature weights & PSI data drift.
            - **[6_Investigations](6_Investigations)**: Detailed forensic case files and investigator notes.
            """)

        model_info = api.get_model_info()
        if model_info:
            with st.container(border=True):
                st.markdown(f"**Active Model:** `{model_info.get('model_id', 'N/A')}`")
                st.caption(f"Type: {model_info.get('model_type', 'N/A')} | Threshold: {model_info.get('threshold', 0.5):.3f}")
