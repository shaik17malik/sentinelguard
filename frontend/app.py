"""SentinelGuard – fraud operations dashboard and secure sign-in."""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable, Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from components.api_client import get_api_client
from components.theme import apply_theme
from components.ui import page_header, render_sidebar, section_header, style_figure

st.set_page_config(
    page_title="SentinelGuard | Risk Overview",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_theme()
api = get_api_client()


def sign_in(email: str, password: str) -> None:
    """Authenticate and store the returned session in Streamlit state."""
    if not email.strip() or not password:
        st.warning("Enter your email address and password.")
        return

    with st.spinner("Connecting to SentinelGuard..."):
        result = api.login(email.strip(), password)

    if not result:
        return

    token = result.get("access_token") or result.get("token")
    if not token:
        message = result.get("detail") or result.get("message") or "The API did not return a login token."
        st.error(str(message))
        return

    st.session_state["token"] = token
    try:
        profile = api.me() or {}
    except Exception:
        profile = {}

    st.session_state["user"] = {
        "id": result.get("user_id") or profile.get("id"),
        "email": result.get("email") or email.strip(),
        "role": result.get("role") or profile.get("role") or "analyst",
        "full_name": profile.get("full_name") or result.get("full_name")
        or email.split("@")[0].replace(".", " ").title(),
    }
    st.rerun()


def render_login() -> None:
    """Show a full sign-in experience with real role-based demo entry points."""
    st.markdown(
        """
        <style>
          [data-testid="stSidebar"] {display:none}
          .block-container {max-width:1200px;padding-top:1.1rem}
          .sg-login-hero {
            min-height:500px; height:100%; padding:34px 34px 30px;
            border-radius:16px; color:#F7FAFD; background:
              radial-gradient(circle at 90% 8%, rgba(244,122,31,.22), transparent 31%),
              linear-gradient(145deg,#142232 0%,#1B2D40 55%,#24394E 100%);
            position:relative; overflow:hidden; display:flex; flex-direction:column;
            justify-content:space-between; border:1px solid #263B50;
          }
          .sg-hero-orbit {
            position:absolute; width:330px; height:330px; border-radius:50%;
            right:-105px; top:120px; border:1px solid rgba(255,255,255,.09);
            box-shadow:0 0 0 34px rgba(255,255,255,.025),0 0 0 72px rgba(255,255,255,.018);
          }
          .sg-hero-kicker {color:#F3A56F;font-size:10px;font-weight:800;letter-spacing:1.6px}
          .sg-hero-title {
            position:relative; max-width:520px; color:#fff; font:800 36px/1.17 Manrope,sans-serif;
            letter-spacing:-1.2px; margin:23px 0 13px;
          }
          .sg-hero-copy {position:relative;max-width:450px;color:#B7C4D1;font-size:13px;line-height:1.75}
          .sg-feature-list {position:relative;display:grid;gap:12px;margin-top:30px}
          .sg-feature {
            display:flex;gap:12px;align-items:center;color:#E7EDF3;
            font-size:12px;font-weight:600;padding:12px 13px;
            border:1px solid rgba(255,255,255,.09);border-radius:9px;
            background:rgba(255,255,255,.045)
          }
          .sg-feature-mark {
            display:grid;place-items:center;width:27px;height:27px;flex:0 0 27px;
            border-radius:7px;background:rgba(244,122,31,.16);color:#FFB37C;font-size:13px
          }
          .sg-hero-foot {position:relative;color:#91A1B2;font-size:10px;letter-spacing:.35px;margin-top:32px}
          .sg-login-heading {color:#172331;font:800 25px Manrope,sans-serif;letter-spacing:-.8px;margin:0}
          .sg-login-sub {color:#7B8795;font-size:12px;margin:7px 0 20px}
          .sg-demo-label {color:#8995A2;font-size:9px;font-weight:800;letter-spacing:1.4px}
          @media(max-width:800px) {
            .sg-login-hero {min-height:360px;padding:25px}
            .sg-hero-title {font-size:29px}
          }
        </style>
        """,
        unsafe_allow_html=True,
    )

    left, right = st.columns([1.08, 0.92], gap="large")
    with left:
        st.markdown(
            """
            <div class="sg-login-hero">
              <div class="sg-hero-orbit"></div>
              <div>
                <div class="sg-hero-kicker">BANKING FRAUD INTELLIGENCE</div>
                <div class="sg-hero-title">See the risk.<br>Understand the signal.<br>Act with confidence.</div>
                <div class="sg-hero-copy">
                  SentinelGuard brings transaction risk scoring, fraud alerts and
                  investigation workflows into one operations workspace.
                </div>
                <div class="sg-feature-list">
                  <div class="sg-feature"><span class="sg-feature-mark">↗</span>Live transaction risk scoring and explanations</div>
                  <div class="sg-feature"><span class="sg-feature-mark">!</span>Alert triage, prioritisation and case escalation</div>
                  <div class="sg-feature"><span class="sg-feature-mark">⌁</span>Fraud trends, model health and investigation tracking</div>
                </div>
              </div>
              <div class="sg-hero-foot">SENTINELGUARD · SECURE ANALYST WORKSPACE</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        st.write("")
        st.write("")
        with st.container(border=True):
            st.markdown('<div class="sg-login-heading">Welcome back</div>', unsafe_allow_html=True)
            st.markdown(
                '<div class="sg-login-sub">Sign in to access your fraud operations workspace.</div>',
                unsafe_allow_html=True,
            )
            with st.form("login_form", clear_on_submit=False):
                email = st.text_input("Email address", placeholder="name@organisation.com")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                submitted = st.form_submit_button("Sign in to workspace", type="primary", use_container_width=True)
            if submitted:
                sign_in(email, password)

            st.divider()
            st.markdown('<div class="sg-demo-label">QUICK DEMO ACCESS</div>', unsafe_allow_html=True)
            st.caption("Use a provisioned demo role to explore the application.")
            d1, d2, d3 = st.columns(3)
            if d1.button("Admin", use_container_width=True, key="demo_admin"):
                sign_in("admin@sentinelguard.demo", "Admin@123!")
            if d2.button("Analyst", use_container_width=True, key="demo_analyst"):
                sign_in("analyst@sentinelguard.demo", "Analyst@123!")
            if d3.button("Viewer", use_container_width=True, key="demo_viewer"):
                sign_in("viewer@sentinelguard.demo", "Viewer@123!")

        st.caption(
            "Demo accounts are intended for project evaluation. "
            "For a personal account, contact the system administrator."
        )


def safe_read(call: Callable[[], Any], fallback: Any) -> Any:
    try:
        value = call()
        return fallback if value is None else value
    except Exception:
        return fallback


def render_dashboard() -> None:
    """Render the operational overview using live backend data."""
    render_sidebar()
    page_header(
        "Risk Overview",
        "Monitor transaction activity, identify emerging fraud patterns and review priority incidents.",
        eyebrow="OPERATIONS / OVERVIEW",
        badge="LIVE MONITORING",
    )

    summary = safe_read(api.get_analytics_summary, {}) or {}
    trends = safe_read(lambda: api.get_analytics_trends(days=30), []) or []
    alerts = safe_read(lambda: api.get_alerts(page=1, page_size=6), []) or []
    transactions = safe_read(lambda: api.get_transactions(page=1, page_size=6), []) or []

    total = int(summary.get("total_transactions", 0) or 0)
    total_today = int(summary.get("total_today", 0) or 0)
    flagged = int(summary.get("flagged_total", 0) or 0)
    critical = int(summary.get("critical_alerts", 0) or 0)
    fraud_rate = float(summary.get("fraud_rate_pct", 0) or 0)

    k1, k2, k3, k4 = st.columns(4, gap="medium")
    k1.metric("Transactions monitored", f"{total:,}", help=f"{total_today:,} transactions recorded today")
    k2.metric("Flagged transactions", f"{flagged:,}", help="Transactions identified as high or critical risk")
    k3.metric("Critical alerts", f"{critical:,}", help="Critical alerts requiring priority review")
    k4.metric("Fraud rate", f"{fraud_rate:.2f}%", help="Fraud rate returned by the connected API")

    st.write("")
    risk_col, trend_col = st.columns([0.95, 1.55], gap="medium")

    with risk_col:
        with st.container(border=True):
            section_header("Risk health score", "Transaction risk distribution across monitored activity.")
            distribution = summary.get("risk_distribution") or {}
            risk_values = [
                int(distribution.get(tier, 0) or 0)
                for tier in ("LOW", "MEDIUM", "HIGH", "CRITICAL")
            ]
            avg_score = float(summary.get("avg_risk_score", 0) or 0)
            if sum(risk_values) > 0:
                fig = go.Figure(
                    go.Pie(
                        labels=["Low", "Medium", "High", "Critical"],
                        values=risk_values,
                        hole=0.76,
                        sort=False,
                        direction="clockwise",
                        marker=dict(colors=["#159B82", "#E3A13D", "#F47A1F", "#D94E52"]),
                        textinfo="none",
                        hovertemplate="%{label}: %{value:,}<extra></extra>",
                    )
                )
                fig.update_layout(
                    height=208, margin=dict(l=0, r=0, t=0, b=0),
                    showlegend=False, paper_bgcolor="#FFFFFF",
                    annotations=[{
                        "text": f"<b>{avg_score:.0f}</b><br><span style='font-size:9px;color:#84909D'>AVG RISK</span>",
                        "x": 0.5, "y": 0.5, "showarrow": False,
                        "font": {"size": 25, "color": "#172331"},
                    }],
                )
                chart_col, legend_col = st.columns([0.95, 1.05], gap="small")
                with chart_col:
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
                with legend_col:
                    colors = ["#159B82", "#E3A13D", "#F47A1F", "#D94E52"]
                    names = ["Low", "Medium", "High", "Critical"]
                    total_risk = max(sum(risk_values), 1)
                    for name, value, color in zip(names, risk_values, colors):
                        pct = value / total_risk * 100
                        st.markdown(
                            f"""
                            <div style="margin:9px 0 14px">
                              <div style="display:flex;justify-content:space-between;font-size:11px;color:#758190">
                                <span>{name}</span><b style="color:#253342">{value:,}</b>
                              </div>
                              <div style="height:6px;background:#EDF0F3;border-radius:20px;margin-top:6px">
                                <div style="height:6px;width:{pct:.1f}%;background:{color};border-radius:20px"></div>
                              </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
            else:
                st.markdown(
                    '<div class="sg-empty-state"><div class="sg-empty-title">Risk distribution is not available yet</div>'
                    '<div class="sg-empty-copy">Score transactions to populate the risk profile.</div></div>',
                    unsafe_allow_html=True,
                )

    with trend_col:
        with st.container(border=True):
            section_header("Risk trend timeline", "Daily transaction volume compared with flagged activity.")
            trend_df = pd.DataFrame(trends)
            if not trend_df.empty and {"date", "total", "flagged"}.issubset(trend_df.columns):
                fig = px.line(
                    trend_df,
                    x="date",
                    y=["total", "flagged"],
                    markers=True,
                    color_discrete_sequence=["#F47A1F", "#1D2C3A"],
                    labels={"value": "Transactions", "date": "", "variable": ""},
                )
                fig.update_traces(line=dict(width=2.8), marker=dict(size=5))
                fig = style_figure(fig, 270)
                fig.update_layout(legend=dict(orientation="h", y=-0.25, x=0.02))
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.markdown(
                    '<div class="sg-empty-state"><div class="sg-empty-title">No trend data yet</div>'
                    '<div class="sg-empty-copy">The timeline will appear after transaction activity is recorded.</div></div>',
                    unsafe_allow_html=True,
                )

    st.write("")
    with st.container(border=True):
        left_head, right_head = st.columns([3, 1])
        with left_head:
            section_header("Top alerts & incidents", "Latest alerts raised by the transaction monitoring service.")
        with right_head:
            st.page_link("pages/2_Alerts_Triage.py", label="View all alerts", icon=":material/arrow_forward:", use_container_width=True)
        if alerts:
            rows = []
            for item in alerts:
                rows.append({
                    "Severity": str(item.get("severity", "MEDIUM")).upper(),
                    "Alert": item.get("title", "Risk alert"),
                    "Transaction": str(item.get("transaction_id") or "N/A")[:16],
                    "Status": str(item.get("status", "OPEN")).replace("_", " ").title(),
                    "Assigned to": item.get("assigned_to") or "Unassigned",
                    "Created": str(item.get("created_at", ""))[:16].replace("T", " "),
                })
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.markdown(
                '<div class="sg-empty-state"><div class="sg-empty-title">No alerts to review</div>'
                '<div class="sg-empty-copy">New alerts will be listed here when the risk engine flags a transaction.</div></div>',
                unsafe_allow_html=True,
            )

    with st.container(border=True):
        left_head, right_head = st.columns([3, 1])
        with left_head:
            section_header("Recent transactions", "Latest transactions received by SentinelGuard.")
        with right_head:
            st.page_link("pages/1_Live_Scoring.py", label="Score transaction", icon=":material/bolt:", use_container_width=True)
        if transactions:
            rows = []
            for txn in transactions:
                scoring = txn.get("scoring") or {}
                amount = float(txn.get("amount") or 0)
                rows.append({
                    "Transaction ID": str(txn.get("transaction_id") or txn.get("id") or "N/A")[:18],
                    "Account": txn.get("account_id", "N/A"),
                    "Amount": f"{txn.get('currency', 'USD')} {amount:,.2f}",
                    "Channel": str(txn.get("channel") or "N/A").replace("_", " ").title(),
                    "Risk tier": scoring.get("risk_tier") or "Pending",
                    "Risk score": scoring.get("risk_score", "—"),
                })
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.markdown(
                '<div class="sg-empty-state"><div class="sg-empty-title">No transactions recorded</div>'
                '<div class="sg-empty-copy">Use Live Scoring or Batch Scoring to submit transactions for evaluation.</div></div>',
                unsafe_allow_html=True,
            )

    if total == 0 and str((st.session_state.get("user") or {}).get("role", "")).lower() == "admin":
        st.write("")
        with st.container(border=True):
            section_header("Prepare the demonstration workspace", "Create synthetic transactions through the existing demo endpoint.")
            if st.button("Generate demo activity", type="primary", key="generate_demo_activity"):
                with st.spinner("Generating synthetic demonstration activity..."):
                    generated = safe_read(lambda: api.generate_demo(count=30), None)
                if generated:
                    st.success("Demo activity generated.")
                    st.rerun()
                else:
                    st.error("Demo activity could not be generated. Check the backend demo endpoint and try again.")


if not st.session_state.get("token"):
    render_login()
    st.stop()

render_dashboard()
