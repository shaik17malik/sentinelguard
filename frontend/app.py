"""SentinelGuard – Banking Fraud Intelligence Application."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st
from components.theme import apply_theme
from components.api_client import get_api_client

st.set_page_config(
    page_title="SentinelGuard | Banking Fraud Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_theme()
api = get_api_client()


def set_user(res, email: str) -> None:
    st.session_state["token"] = res["access_token"]
    st.session_state["user"] = {
        "email": res.get("email", email),
        "role": res.get("role", "analyst"),
        "full_name": email.split("@")[0].replace(".", " ").title(),
        "id": res.get("user_id"),
    }
    st.rerun()


def login(email: str, password: str) -> None:
    if not email.strip() or not password:
        st.warning("Enter your work email and password to continue.")
        return
    with st.spinner("Securing your session..."):
        res = api.login(email.strip(), password)
    if res and res.get("access_token"):
        set_user(res, email.strip())


# ── Authenticated sidebar ──────────────────────────────────────────────────────
token = st.session_state.get("token")
user = st.session_state.get("user") or {}

if token:
    with st.sidebar:
        st.markdown("## 🛡️ SentinelGuard")
        st.caption("BANKING FRAUD INTELLIGENCE")
        st.divider()
        backend_ok = api.connection_ok()
        st.markdown("**Platform status**")
        if backend_ok:
            st.success("API connected")
        else:
            st.warning("API connection unavailable")
        st.divider()
        st.markdown("**Signed in**")
        st.markdown(f"**{user.get('full_name', 'User')}**")
        st.caption(f"{user.get('role', 'analyst').title()} · {user.get('email', '')}")
        if st.button("↪ Sign out", use_container_width=True):
            st.session_state.pop("token", None)
            st.session_state.pop("user", None)
            st.rerun()
        st.divider()
        if st.button("＋ Generate demo transactions", use_container_width=True):
            with st.spinner("Generating sample activity..."):
                res = api.generate_demo(count=5)
            if res:
                st.success(f"Created {res.get('generated', 5)} demo transactions.")
                st.rerun()

# ── Public sign-in / registration entry ───────────────────────────────────────
if not token:
    st.markdown(
        """
        <div style="background:#fff;border:1px solid #E6EAF0;border-radius:16px;
                    padding:18px 24px;margin-bottom:22px;display:flex;
                    align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;">
          <div style="font-size:21px;font-weight:800;color:#17202D;">🛡️ Sentinel<span style="color:#F47B20">Guard</span></div>
          <div style="font-size:12px;font-weight:650;letter-spacing:.08em;color:#778191;">BANKING FRAUD INTELLIGENCE PLATFORM</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    left, center, right = st.columns([1, 1.35, 1])
    with center:
        st.markdown(
            """
            <div style="text-align:center;margin:14px 0 22px;">
              <div style="display:inline-block;background:#FFF1E6;color:#E66F17;border-radius:30px;
                          padding:7px 14px;font-size:12px;font-weight:700;letter-spacing:.04em;">
                SECURE ACCESS PORTAL
              </div>
              <h1 style="margin:14px 0 6px;font-size:30px;">Welcome back</h1>
              <p style="color:#778191;margin:0;">Sign in to monitor transactions and investigate fraud risks.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.container(border=True):
            sign_in_tab, register_tab = st.tabs(["Sign in", "Register"])
            with sign_in_tab:
                with st.form("login_form", clear_on_submit=False):
                    email = st.text_input("Work email", placeholder="name@company.com")
                    password = st.text_input("Password", type="password", placeholder="Enter your password")
                    remember = st.checkbox("Keep me signed in on this device", value=False)
                    submitted = st.form_submit_button("Sign in securely  →", type="primary", use_container_width=True)
                if submitted:
                    login(email, password)
                st.markdown("<div style='text-align:center;color:#9AA3AF;font-size:12px;margin:14px 0;'>DEMO ACCESS</div>", unsafe_allow_html=True)
                d1, d2, d3 = st.columns(3)
                if d1.button("Admin", use_container_width=True):
                    login("admin@sentinelguard.demo", "Admin@123!")
                if d2.button("Analyst", use_container_width=True):
                    login("analyst@sentinelguard.demo", "Analyst@123!")
                if d3.button("Viewer", use_container_width=True):
                    login("viewer@sentinelguard.demo", "Viewer@123!")
            with register_tab:
                st.markdown("#### Create your workspace account")
                st.caption("Account creation is currently managed by the platform administrator.")
                st.text_input("Full name", placeholder="Your full name", disabled=True)
                st.text_input("Work email", placeholder="you@company.com", disabled=True)
                st.text_input("Organization", placeholder="Bank or organization", disabled=True)
                st.selectbox("Access role", ["Fraud Analyst", "Read-only Viewer"], disabled=True)
                st.text_input("Create password", type="password", placeholder="Password requirements", disabled=True)
                st.button("Registration unavailable", disabled=True, use_container_width=True)
                st.info("The connected API currently provides sign-in but does not expose an account-registration endpoint. These fields are intentionally inactive so the page does not claim to create an account when it cannot.")
        st.markdown(
            "<div style='text-align:center;color:#9AA3AF;font-size:12px;margin-top:18px;'>Protected access · Role-based permissions · Audit-ready workflows</div>",
            unsafe_allow_html=True,
        )
    st.stop()

# ── Authenticated executive overview ──────────────────────────────────────────
st.markdown(
    """
    <div style="background:#fff;border:1px solid #E6EAF0;border-radius:13px;
                padding:12px 18px;margin-bottom:18px;display:flex;align-items:center;
                justify-content:space-between;gap:12px;flex-wrap:wrap;">
      <div style="font-size:18px;font-weight:800;color:#17202D;">🛡️ Sentinel<span style="color:#F47B20">Guard</span></div>
      <div style="font-size:12px;color:#778191;">REAL-TIME MONITORING&nbsp;&nbsp; · &nbsp;&nbsp;SECURE WORKSPACE</div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.title("Risk Overview")
st.caption("Real-time monitoring of transaction risk, suspicious activity, and fraud indicators.")

summary = api.get_analytics_summary()
if summary:
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Total transactions", f"{summary.get('total_transactions', 0):,}")
    k2.metric("Critical alerts", f"{summary.get('critical_alerts', 0):,}")
    k3.metric("High alerts", f"{summary.get('high_alerts', 0):,}")
    k4.metric("Average risk score", f"{summary.get('avg_risk_score', 0.0):.2f}")
    k5.metric("Fraud rate", f"{summary.get('fraud_rate_pct', 0.0):.2f}%")
else:
    st.info("No summary data is available. Confirm that the backend is connected and has transaction records.")

st.divider()
risk_col, trend_col = st.columns([1, 1.35])
with risk_col:
    st.subheader("Risk health")
    if summary:
        st.metric("Transactions monitored", f"{summary.get('total_transactions', 0):,}")
        st.metric("Fraud rate", f"{summary.get('fraud_rate_pct', 0.0):.2f}%")
        st.caption("Risk indicators update from the connected analytics API.")
    else:
        st.caption("Risk health metrics will appear when analytics data is available.")
with trend_col:
    st.subheader("Risk trend timeline")
    trends = api.get_analytics_trends(days=30)
    if trends:
        import pandas as pd
        import plotly.express as px
        df = pd.DataFrame(trends)
        if {"date", "total_transactions", "high_risk_count"}.issubset(df.columns):
            fig = px.line(df, x="date", y=["total_transactions", "high_risk_count"],
                          markers=True, labels={"value":"Transactions","date":"Date","variable":"Series"})
            fig.update_layout(height=300, margin=dict(l=12,r=12,t=12,b=12),
                              paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FFFFFF",
                              font_color="#465160", legend_title_text="")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Trend response does not contain the expected chart fields.")
    else:
        st.info("Trend data is not available yet.")

st.divider()
st.subheader("Top alerts & incidents")
alerts = api.get_alerts(page=1, page_size=8)
if alerts:
    import pandas as pd
    alert_rows = [{
        "Severity": a.get("severity", "MEDIUM"),
        "Alert": a.get("reason", "Risk event detected"),
        "Account": a.get("account_id", "N/A"),
        "Risk score": a.get("risk_score", 0),
        "Status": a.get("status", "OPEN"),
    } for a in alerts]
    st.dataframe(pd.DataFrame(alert_rows), use_container_width=True, hide_index=True)
else:
    st.info("No alerts are currently available.")

st.caption("Use the navigation panel to open Live Scoring, Alerts Triage, Batch Scoring, Analytics, Model Governance, and Investigations.")
