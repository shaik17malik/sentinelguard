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
from components.api_client import get_api_client

st.set_page_config(page_title="Analytics & Trends | SentinelGuard", page_icon="📈", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Analytics.")
    st.stop()

st.title("Risk Analytics & Trends")
st.markdown("Explore transaction activity, channel exposure, and emerging fraud patterns.")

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
st.subheader("30-day transaction and risk trends")
if trends and len(trends) > 0:
    tdf = pd.DataFrame(trends)
    if {"date", "total", "flagged"}.issubset(tdf.columns):
        fig_trend = px.line(
            tdf,
            x="date",
            y=["total", "flagged"],
            markers=True,
            labels={"value": "Transactions", "date": "Date", "variable": "Series"},
            title="Transaction volume and high-risk activity",
            color_discrete_sequence=["#F47B20", "#159B82"],
        )
        fig_trend.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="#FFFFFF",
            font_color="#465160",
            legend_title_text="",
        )
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.info("Trend data is available, but the expected fields were not returned.")
else:
    st.info("No temporal trend data available yet.")

# ── Fraud Pattern Breakdown ────────────────────────────────────────────────────
st.subheader("Fraud pattern breakdown")
c1, c2 = st.columns(2)

with c1:
    st.markdown("##### High-risk merchant categories")
    merchant_rows = patterns.get("top_merchant_categories", []) if patterns else []
    if merchant_rows:
        merchant_df = pd.DataFrame(merchant_rows)
        merchant_df = merchant_df.dropna(subset=["category", "count"])
        fig_merchant = px.bar(
            merchant_df.sort_values("count", ascending=True),
            x="count",
            y="category",
            orientation="h",
            labels={"count": "Flagged transactions", "category": "Merchant category"},
            color_discrete_sequence=["#F47B20"],
        )
        fig_merchant.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FFFFFF", font_color="#465160")
        st.plotly_chart(fig_merchant, use_container_width=True)
    else:
        st.info("No high-risk merchant category data is available yet.")

with c2:
    st.markdown("##### High-risk transaction countries")
    country_rows = patterns.get("top_countries", []) if patterns else []
    if country_rows:
        country_df = pd.DataFrame(country_rows)
        country_df = country_df.dropna(subset=["country", "count"])
        fig_country = px.bar(
            country_df.sort_values("count", ascending=True),
            x="count",
            y="country",
            orientation="h",
            labels={"count": "Flagged transactions", "country": "Country"},
            color_discrete_sequence=["#159B82"],
        )
        fig_country.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="#FFFFFF", font_color="#465160")
        st.plotly_chart(fig_country, use_container_width=True)
    else:
        st.info("No high-risk country data is available yet.")
