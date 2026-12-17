"""Fraud analytics and transaction trends."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import plotly.express as px
import streamlit as st

from components.api_client import get_api_client
from components.theme import apply_theme
from components.ui import page_header, style_figure, render_sidebar

st.set_page_config(page_title="Analytics | SentinelGuard", page_icon="📈", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Sign in from the main page to access Analytics.")
    st.stop()

render_sidebar()

page_header("Analytics & Trends", "Review transaction volumes and patterns in high-risk activity.")

period_col, export_col = st.columns([1, 2])
with period_col:
    days = st.selectbox("Analysis period", [7, 30, 60, 90], index=1, format_func=lambda n: f"Last {n} days")
with export_col:
    st.write("")
    fmt = st.radio("Report format", ["csv", "pdf"], horizontal=True)
    if st.button("Export report"):
        report = api.export_report(fmt=fmt)
        if report:
            st.download_button(
                "Download report",
                data=report,
                file_name=f"sentinelguard_analytics.{fmt}",
                mime="text/csv" if fmt == "csv" else "application/pdf",
            )

summary = api.get_analytics_summary() or {}
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total transactions", f"{int(summary.get('total_transactions', 0) or 0):,}")
k2.metric("Today", f"{int(summary.get('total_today', 0) or 0):,}")
k3.metric("High-risk transactions", f"{int(summary.get('flagged_total', 0) or 0):,}")
k4.metric("Fraud rate", f"{float(summary.get('fraud_rate_pct', 0) or 0):.2f}%")

st.divider()
st.subheader("Transaction and risk trend")
trends = api.get_analytics_trends(days=days) or []
if trends:
    df = pd.DataFrame(trends)
    if {"date", "total", "flagged"}.issubset(df.columns):
        fig = px.line(
            df,
            x="date",
            y=["total", "flagged"],
            markers=True,
            color_discrete_sequence=["#F47B20", "#202A36"],
            labels={"value": "Transactions", "date": "Date", "variable": "Series"},
        )
        fig.update_traces(line=dict(width=3))
        fig = style_figure(fig, 350)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    else:
        st.info("The API did not return the expected trend fields.")
else:
    st.caption("No trend data is available for this period yet.")

st.divider()
patterns = api.get_fraud_patterns() or {}
left, right = st.columns(2)
with left:
    st.subheader("High-risk merchant categories")
    rows = patterns.get("top_merchant_categories") or []
    if rows:
        df = pd.DataFrame(rows)
        if {"category", "count"}.issubset(df.columns):
            df["count"] = pd.to_numeric(df["count"], errors="coerce").fillna(0)
            fig = px.bar(
                df.sort_values("count", ascending=True),
                x="count", y="category", orientation="h",
                color_discrete_sequence=["#F47B20"],
                labels={"count": "Transactions", "category": "Category"},
            )
            st.plotly_chart(style_figure(fig, 300), use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Merchant category data is incomplete.")
    else:
        st.caption("No merchant pattern data is available yet.")

with right:
    st.subheader("High-risk transaction countries")
    rows = patterns.get("top_countries") or []
    if rows:
        df = pd.DataFrame(rows)
        if {"country", "count"}.issubset(df.columns):
            df["count"] = pd.to_numeric(df["count"], errors="coerce").fillna(0)
            fig = px.bar(
                df.sort_values("count", ascending=True),
                x="count", y="country", orientation="h",
                color_discrete_sequence=["#159B82"],
                labels={"count": "Transactions", "country": "Country"},
            )
            st.plotly_chart(style_figure(fig, 300), use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Country data is incomplete.")
    else:
        st.caption("No country pattern data is available yet.")
