"""SentinelGuard – simple fraud risk overview and secure sign-in."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from components.api_client import get_api_client
from components.theme import apply_theme
from components.ui import page_header, section_header, style_figure

st.set_page_config(
    page_title="SentinelGuard | Risk Overview",
    page_icon="🛡",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_theme()
api = get_api_client()


def sign_in(email: str, password: str) -> None:
    if not email.strip() or not password:
        st.warning("Enter your email and password.")
        return
    with st.spinner("Signing in..."):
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
    st.markdown(
        "<style>[data-testid='stSidebar']{display:none}.block-container{max-width:560px;padding-top:3rem}</style>",
        unsafe_allow_html=True,
    )
    st.write("")
    st.write("")
    with st.container(border=True):
        st.markdown("### Sign in to SentinelGuard")
        st.caption("Banking fraud intelligence and transaction risk monitoring.")
        with st.form("login_form"):
            email = st.text_input("Email address", placeholder="name@example.com")
            show_password = st.checkbox("Show password")
            password = st.text_input(
                "Password",
                type="default" if show_password else "password",
                placeholder="Enter your password",
            )
            submit = st.form_submit_button("Sign in", type="primary", use_container_width=True)
        if submit:
            sign_in(email, password)

        st.divider()
        st.caption("DEMO ACCOUNTS")
        d1, d2, d3 = st.columns(3)
        if d1.button("Admin", use_container_width=True):
            sign_in("admin@sentinelguard.demo", "Admin@123!")
        if d2.button("Analyst", use_container_width=True):
            sign_in("analyst@sentinelguard.demo", "Analyst@123!")
        if d3.button("Viewer", use_container_width=True):
            sign_in("viewer@sentinelguard.demo", "Viewer@123!")

    st.caption(
        "Need an account? Contact the project administrator. "
        "Self-service registration is not available in the connected backend."
    )


def render_dashboard() -> None:
    page_header(
        "Risk Overview",
        "Real-time monitoring of transaction risk and suspicious activity.",
    )

    summary = api.get_analytics_summary() or {}
    distribution = summary.get("risk_distribution") or {}
    trends = api.get_analytics_trends(days=30) or []

    risk_col, trend_col = st.columns([1.0, 1.55], gap="medium")

    with risk_col:
        with st.container(border=True):
            section_header("Risk Health Score")
            avg_score = float(summary.get("avg_risk_score", 0) or 0)
            pie_values = [
                int(distribution.get(tier, 0) or 0)
                for tier in ("LOW", "MEDIUM", "HIGH", "CRITICAL")
            ]
            if sum(pie_values) > 0:
                fig = go.Figure(
                    go.Pie(
                        labels=["Low", "Medium", "High", "Critical"],
                        values=pie_values,
                        hole=0.72,
                        sort=False,
                        marker=dict(colors=["#159B82", "#E3A03B", "#F47B20", "#D9534F"]),
                        textinfo="none",
                        hovertemplate="%{label}: %{value}<extra></extra>",
                    )
                )
                fig.update_layout(
                    height=220,
                    margin=dict(l=0, r=0, t=4, b=4),
                    showlegend=False,
                    paper_bgcolor="#FFFFFF",
                    annotations=[
                        dict(
                            text=f"<b>{avg_score:.0f}</b><br><span style='font-size:10px;color:#7B8794'>AVG RISK</span>",
                            x=0.5, y=0.5, showarrow=False,
                            font=dict(size=25, color="#171D26"),
                        )
                    ],
                )
                left, right = st.columns([0.85, 1.15], vertical_alignment="center")
                with left:
                    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
                with right:
                    labels = [
                        ("Low", pie_values[0], "#159B82"),
                        ("Medium", pie_values[1], "#E3A03B"),
                        ("High", pie_values[2], "#F47B20"),
                        ("Critical", pie_values[3], "#D9534F"),
                    ]
                    total = max(sum(pie_values), 1)
                    for label, value, colour in labels:
                        pct = value / total * 100
                        st.markdown(
                            f"""
                            <div style="margin:9px 0 13px">
                              <div style="display:flex;justify-content:space-between;font-size:12px;color:#5D6876">
                                <span>{label}</span><b style="color:#25303D">{value:,}</b>
                              </div>
                              <div style="height:6px;background:#EEF1F4;border-radius:20px;margin-top:5px">
                                <div style="height:6px;width:{pct:.1f}%;background:{colour};border-radius:20px"></div>
                              </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
            else:
                st.metric("Average risk score", f"{avg_score:.1f} / 100")
                st.caption("Risk distribution will appear after transactions have been scored.")

    with trend_col:
        with st.container(border=True):
            section_header("Risk Trend Timeline")
            if trends and {"date", "total", "flagged"}.issubset(pd.DataFrame(trends).columns):
                trend_df = pd.DataFrame(trends)
                fig = px.line(
                    trend_df,
                    x="date",
                    y=["total", "flagged"],
                    markers=False,
                    color_discrete_sequence=["#F47B20", "#202A36"],
                    labels={"value": "Transactions", "date": "", "variable": ""},
                )
                fig.update_traces(line=dict(width=3))
                fig = style_figure(fig, 275)
                fig.update_layout(legend=dict(orientation="h", y=-0.2, x=0))
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.caption("Trend data will appear after transactions have been scored.")

    st.write("")
    with st.container(border=True):
        section_header("Top Alerts & Incidents")
        alerts = api.get_alerts(page=1, page_size=5) or []
        if alerts:
            rows = []
            for item in alerts:
                rows.append(
                    {
                        "Severity": item.get("severity", "MEDIUM"),
                        "Alert": item.get("title", "Risk alert"),
                        "Transaction": str(item.get("transaction_id") or "N/A")[:14],
                        "Started": str(item.get("created_at", ""))[:16].replace("T", " "),
                        "Status": item.get("status", "OPEN"),
                        "Owner": item.get("assigned_to") or "Unassigned",
                    }
                )
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.caption("No alerts have been created yet.")

    st.write("")
    with st.container(border=True):
        section_header("Recent Transactions")
        transactions = api.get_transactions(page=1, page_size=5) or []
        if transactions:
            rows = []
            for txn in transactions:
                scoring = txn.get("scoring") or {}
                rows.append(
                    {
                        "Transaction ID": str(txn.get("transaction_id") or txn.get("id") or "N/A")[:16],
                        "Account": txn.get("account_id", "N/A"),
                        "Amount": f"{txn.get('currency', 'USD')} {float(txn.get('amount') or 0):,.2f}",
                        "Channel": txn.get("channel") or "N/A",
                        "Risk": scoring.get("risk_tier") or "Pending",
                        "Score": scoring.get("risk_score", "—"),
                    }
                )
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.caption("No transaction records are available yet.")


if not st.session_state.get("token"):
    render_login()
    st.stop()

with st.sidebar:
    st.markdown("### SentinelGuard")
    st.caption("FRAUD INTELLIGENCE")
    st.divider()
    user = st.session_state.get("user") or {}
    st.markdown(f"**{user.get('full_name', 'Workspace user')}**")
    st.caption(f"{str(user.get('role', 'analyst')).replace('_', ' ').title()} · {user.get('email', '')}")
    st.divider()
    if st.button("Sign out", use_container_width=True):
        st.session_state.pop("token", None)
        st.session_state.pop("user", None)
        st.rerun()

render_dashboard()
