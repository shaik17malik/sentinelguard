"""SentinelGuard – Enterprise banking fraud intelligence dashboard."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
import plotly.express as px
import streamlit as st

from components.api_client import get_api_client
from components.theme import apply_theme
from components.ui import empty_state, metric_grid, page_header, section_header, style_figure

st.set_page_config(
    page_title="SentinelGuard | Risk Overview",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_theme()
api = get_api_client()


def login(email: str, password: str) -> None:
    if not email.strip() or not password:
        st.warning("Enter your email and password to continue.")
        return
    with st.spinner("Verifying your secure session..."):
        result = api.login(email.strip(), password)
    if result and result.get("access_token"):
        st.session_state["token"] = result["access_token"]
        try:
            profile = api.me() or {}
        except Exception:
            profile = {}
        st.session_state["user"] = {
            "id": result.get("user_id") or profile.get("id"),
            "email": result.get("email", email.strip()),
            "role": result.get("role", "analyst"),
            "full_name": profile.get("full_name") or email.split("@")[0].replace(".", " ").title(),
        }
        st.rerun()


def render_login() -> None:
    left, right = st.columns([1.08, 0.92], gap="large")
    with left:
        st.markdown(
            """
            <div class="sg-auth-hero">
              <div class="sg-auth-chip">SECURITY OPERATIONS PLATFORM</div>
              <div class="sg-auth-shield">🛡️</div>
              <div class="sg-auth-title">See risk sooner.<br><span>Act with confidence.</span></div>
              <div class="sg-auth-copy">
                One workspace to monitor transaction activity, investigate suspicious behaviour
                and understand the signals behind every risk decision.
              </div>
              <div class="sg-auth-stats">
                <div><strong>24/7</strong><small>Risk monitoring</small></div>
                <div><strong>AI + Rules</strong><small>Layered detection</small></div>
                <div><strong>SHAP</strong><small>Explainable decisions</small></div>
              </div>
              <div class="sg-auth-orbit orbit-one"></div>
              <div class="sg-auth-orbit orbit-two"></div>
              <div class="sg-auth-foot">SENTINELGUARD · BANKING FRAUD INTELLIGENCE</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        st.markdown(
            """
            <div class="sg-auth-heading">
              <div class="sg-eyebrow">WELCOME TO SENTINELGUARD</div>
              <h2>Secure sign in</h2>
              <p>Enter your workspace credentials to continue.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with st.container(border=True):
            sign_in_tab, access_tab = st.tabs(["Sign in", "Request access"])
            with sign_in_tab:
                with st.form("login_form", clear_on_submit=False):
                    email = st.text_input("Work email", placeholder="name@company.com")
                    show_password = st.checkbox("Show password")
                    password = st.text_input(
                        "Password",
                        type="default" if show_password else "password",
                        placeholder="Enter your password",
                    )
                    submitted = st.form_submit_button(
                        "Sign in securely  →",
                        type="primary",
                        use_container_width=True,
                    )
                if submitted:
                    login(email, password)

                st.markdown(
                    "<div class='sg-auth-divider'><span>DEMO ACCESS</span></div>",
                    unsafe_allow_html=True,
                )
                c1, c2, c3 = st.columns(3)
                if c1.button("Admin", use_container_width=True):
                    login("admin@sentinelguard.demo", "Admin@123!")
                if c2.button("Analyst", use_container_width=True):
                    login("analyst@sentinelguard.demo", "Analyst@123!")
                if c3.button("Viewer", use_container_width=True):
                    login("viewer@sentinelguard.demo", "Viewer@123!")
                st.caption("Demo accounts are for synthetic coursework demonstrations only.")
            with access_tab:
                st.markdown("### Access is managed by your administrator")
                st.markdown(
                    """
                    <div class="sg-access-note">
                      <div class="sg-access-icon">✦</div>
                      <strong>Invitation-based workspace</strong>
                      <p>To protect investigation records and role permissions, accounts are
                      provisioned by the platform administrator. Request an account from your
                      project administrator, then sign in using the credentials provided.</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.info(
                    "Self-service registration is not enabled in the connected API. "
                    "This screen does not collect or store passwords for an account that cannot be created."
                )
        st.markdown(
            "<div class='sg-auth-trust'>Protected access&nbsp; · &nbsp;Role-based permissions&nbsp; · &nbsp;Audit-ready workflows</div>",
            unsafe_allow_html=True,
        )


def render_dashboard() -> None:
    user = st.session_state.get("user") or {}
    role = str(user.get("role", "analyst")).replace("_", " ").title()
    page_header(
        "Risk Overview",
        "Real-time monitoring of transaction risk, suspicious activity and fraud indicators.",
        eyebrow="OVERVIEW",
        badge=f"{role.upper()} WORKSPACE",
    )

    summary = api.get_analytics_summary() or {}
    total = int(summary.get("total_transactions", 0) or 0)
    high = int(summary.get("high_alerts", 0) or 0)
    critical = int(summary.get("critical_alerts", 0) or 0)
    fraud_rate = float(summary.get("fraud_rate_pct", 0) or 0)
    average_risk = float(summary.get("avg_risk_score", 0) or 0)

    metric_grid(
        [
            {"label": "Transactions monitored", "value": f"{total:,}", "help": "Total transactions stored in the connected workspace."},
            {"label": "Critical alerts", "value": f"{critical:,}", "delta": "Immediate attention" if critical else "No critical cases"},
            {"label": "High-risk alerts", "value": f"{high:,}", "delta": "Requires review" if high else "No high-risk alerts"},
            {"label": "Fraud rate", "value": f"{fraud_rate:.2f}%", "help": "High and critical model outcomes as a share of all transactions."},
        ],
        columns=4,
    )

    st.write("")
    health_col, trend_col = st.columns([1.0, 1.55], gap="large")
    with health_col:
        with st.container(border=True):
            section_header("Risk Health Score", "Portfolio risk indicators from the latest scoring data.")
            st.metric("Average risk score", f"{average_risk:.1f} / 100")
            distribution = summary.get("risk_distribution") or {}
            if distribution:
                total_dist = max(sum(int(v or 0) for v in distribution.values()), 1)
                for tier, colour in [("CRITICAL", "#D9534F"), ("HIGH", "#F47B20"), ("MEDIUM", "#E5A13A"), ("LOW", "#159B82")]:
                    value = int(distribution.get(tier, 0) or 0)
                    pct = value / total_dist * 100
                    st.markdown(
                        f"""
                        <div class="sg-progress-row">
                          <div><span>{tier.title()}</span><strong>{value:,}</strong></div>
                          <div class="sg-progress-track"><span style="width:{pct:.1f}%;background:{colour};"></span></div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                empty_state("No risk distribution yet", "Score a few sample transactions to populate the risk health panel.", "◌")

    with trend_col:
        with st.container(border=True):
            section_header("Risk Trend Timeline", "Daily transaction volume compared with high-risk activity · last 30 days.")
            trends = api.get_analytics_trends(days=30) or []
            if trends:
                trend_df = pd.DataFrame(trends)
                if {"date", "total", "flagged"}.issubset(trend_df.columns):
                    fig = px.line(
                        trend_df,
                        x="date",
                        y=["total", "flagged"],
                        markers=True,
                        labels={"value": "Transactions", "date": "Date", "variable": "Series"},
                        color_discrete_sequence=["#F47B20", "#18212D"],
                    )
                    fig = style_figure(fig, 300)
                    fig.update_traces(line=dict(width=3))
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    empty_state("Trend fields unavailable", "The API returned a response with an unexpected format.", "⌁")
            else:
                empty_state("No trend data yet", "Transaction activity will appear here after records are scored.", "⌁")

    st.write("")
    with st.container(border=True):
        section_header("Top Alerts & Incidents", "Latest alerts requiring monitoring, investigation or closure.")
        alerts = api.get_alerts(page=1, page_size=8) or []
        if alerts:
            alert_rows = []
            for alert in alerts:
                alert_rows.append(
                    {
                        "Severity": alert.get("severity", "MEDIUM"),
                        "Alert": alert.get("title", "Risk alert"),
                        "Transaction": alert.get("transaction_id", "N/A"),
                        "Status": alert.get("status", "OPEN"),
                        "Created": str(alert.get("created_at", ""))[:19].replace("T", " "),
                    }
                )
            st.dataframe(pd.DataFrame(alert_rows), use_container_width=True, hide_index=True)
        else:
            empty_state("No alerts to display", "High and critical alerts will appear here when the model flags a transaction.", "◇")

    st.write("")
    with st.container(border=True):
        section_header("Recent Transactions", "Latest records available in the workspace.")
        transactions = api.get_transactions(page=1, page_size=8) or []
        if transactions:
            rows = []
            for txn in transactions:
                scoring = txn.get("scoring") or {}
                rows.append(
                    {
                        "Transaction ID": txn.get("transaction_id", txn.get("id", "N/A")),
                        "Account": txn.get("account_id", "N/A"),
                        "Amount": f"{txn.get('currency', 'USD')} {float(txn.get('amount') or 0):,.2f}",
                        "Channel": txn.get("channel") or "N/A",
                        "Country": txn.get("country") or "N/A",
                        "Risk tier": scoring.get("risk_tier", "PENDING"),
                        "Risk score": scoring.get("risk_score", "—"),
                    }
                )
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            empty_state("No transaction records yet", "Use Live Scoring or Batch Scoring to add synthetic demonstration records.", "▤")


# ── Authentication and authenticated workspace ──────────────────────────────
if not st.session_state.get("token"):
    render_login()
    st.stop()

with st.sidebar:
    st.markdown("## 🛡️ SentinelGuard")
    st.caption("FRAUD INTELLIGENCE SUITE")
    st.divider()
    if api.connection_ok():
        st.success("API connected")
    else:
        st.warning("API connection unavailable")
    user = st.session_state.get("user") or {}
    st.markdown("**SIGNED IN AS**")
    st.markdown(f"**{user.get('full_name', 'Workspace user')}**")
    st.caption(f"{str(user.get('role', 'analyst')).replace('_', ' ').title()} · {user.get('email', '')}")
    st.divider()
    if st.button("↪ Sign out", use_container_width=True):
        st.session_state.pop("token", None)
        st.session_state.pop("user", None)
        st.rerun()
    st.caption("SYNTHETIC DATA · DEMO ENVIRONMENT")

render_dashboard()
