"""SentinelGuard – Analytics & Fraud Pattern Trends."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from components.theme import apply_theme

apply_theme()
from components.api_client import get_api_client

st.set_page_config(page_title="Analytics & Trends | SentinelGuard", page_icon="📈", layout="wide")
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Analytics.")
    st.stop()

st.title("📈 Fraud Analytics & Behavioral Trends")
st.markdown("Monitor macro trends, channel vulnerabilities, and emerging fraud vectors.")

summary = api.get_analytics_summary()
trends = api.get_analytics_trends(days=30)
patterns = api.get_fraud_patterns()

if summary:
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Total Transactions", f"{summary.get('total_transactions', 0):,}")
    k2.metric("Critical / High Alerts", f"{summary.get('critical_alerts', 0) + summary.get('high_alerts', 0):,}")
    k3.metric("Fraud Rate", f"{summary.get('fraud_rate_pct', 0.0):.2f}%")
    k4.metric("Avg Fraud Score", f"{summary.get('avg_risk_score', 0.0):.2f}")

st.divider()

# ── Trend Chart ───────────────────────────────────────────────────────────────
st.subheader("📅 30-Day Risk Volume & Velocity")
if trends and len(trends) > 0:
    tdf = pd.DataFrame(trends)
    fig_trend = px.line(
        tdf,
        x="date",
        y=["total_transactions", "high_risk_count"],
        markers=True,
        labels={"value": "Volume", "date": "Date", "variable": "Metric"},
        title="Transaction Volume vs High-Risk Flagged",
    )
    st.plotly_chart(fig_trend, use_container_width=True)
else:
    st.info("No temporal trend data available yet.")

# ── Patterns Breakdown ────────────────────────────────────────────────────────
st.subheader("🎯 Fraud Vector Breakdown")
c1, c2 = st.columns(2)

with c1:
    st.markdown("##### By Channel")
    if patterns and "by_channel" in patterns:
        ch_df = pd.DataFrame(patterns["by_channel"])
        fig_ch = px.bar(
            ch_df,
            x="channel",
            y="fraud_count",
            color="channel",
            title="Flagged Fraud Volume by Channel",
        )
        st.plotly_chart(fig_ch, use_container_width=True)
    else:
        st.info("Channel pattern data empty.")

with c2:
    st.markdown("##### By Merchant Category")
    if patterns and "by_category" in patterns:
        cat_df = pd.DataFrame(patterns["by_category"])
        fig_cat = px.pie(
            cat_df,
            names="category",
            values="fraud_count",
            title="Fraud Share by Merchant Category",
            hole=0.4,
        )
        st.plotly_chart(fig_cat, use_container_width=True)
    else:
        st.info("Merchant category pattern data empty.")
