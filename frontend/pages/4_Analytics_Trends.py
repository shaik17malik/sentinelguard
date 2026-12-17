"""Risk analytics with trend timelines, risk distribution and fraud-pattern breakdowns."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import plotly.express as px
import streamlit as st

from components.api_client import get_api_client
from components.theme import apply_theme
from components.ui import empty_state, metric_grid, page_header, section_header, style_figure

st.set_page_config(page_title="Risk Analytics | SentinelGuard", page_icon="📈", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Risk Analytics.")
    st.stop()

page_header(
    "Risk Analytics & Trends",
    "Explore portfolio exposure, transaction velocity and patterns across high-risk activity.",
    eyebrow="INTELLIGENCE & REPORTING",
)

summary = api.get_analytics_summary() or {}
days_col, export_col = st.columns([1, 1], vertical_alignment="bottom")
with days_col:
    days = st.selectbox("Analysis period", [7, 30, 60, 90], index=1, format_func=lambda value: f"Last {value} days")
with export_col:
    export_format = st.radio("Report format", ["csv", "pdf"], horizontal=True)
    if st.button("Prepare risk report", use_container_width=True):
        report = api.export_report(fmt=export_format)
        if report:
            st.download_button(
                "Download report",
                data=report,
                file_name=f"sentinelguard_analytics.{export_format}",
                mime="text/csv" if export_format == "csv" else "application/pdf",
                use_container_width=True,
            )

metric_grid(
    [
        {"label": "Total transactions", "value": f"{int(summary.get('total_transactions', 0) or 0):,}"},
        {"label": "Transactions today", "value": f"{int(summary.get('total_today', 0) or 0):,}"},
        {"label": "Flagged transactions", "value": f"{int(summary.get('flagged_total', 0) or 0):,}"},
        {"label": "Fraud rate", "value": f"{float(summary.get('fraud_rate_pct', 0) or 0):.2f}%"},
    ],
    columns=4,
)

st.write("")
trends = api.get_analytics_trends(days=days) or []
patterns = api.get_fraud_patterns() or {}
risk_distribution = summary.get("risk_distribution") or {}

trend_col, distribution_col = st.columns([1.55, 1], gap="large")
with trend_col:
    with st.container(border=True):
        section_header("Transaction & risk timeline", f"Daily transaction volume and high-risk outcomes · {days} days.")
        if trends:
            trend_df = pd.DataFrame(trends)
            if {"date", "total", "flagged"}.issubset(trend_df.columns):
                fig = px.line(
                    trend_df,
                    x="date",
                    y=["total", "flagged"],
                    markers=True,
                    color_discrete_sequence=["#F47B20", "#202A36"],
                    labels={"value": "Transactions", "date": "Date", "variable": "Metric"},
                )
                fig.update_traces(line=dict(width=3))
                fig = style_figure(fig, 340)
                st.plotly_chart(fig, use_container_width=True)
            else:
                empty_state("Trend data format not recognised", "The API did not return the expected daily transaction fields.", "⌁")
        else:
            empty_state("No activity in this period", "Transaction trends will appear after scoring records are saved.", "⌁")

with distribution_col:
    with st.container(border=True):
        section_header("Risk distribution", "Share of transactions by model risk tier.")
        if risk_distribution:
            dist_df = pd.DataFrame(
                [{"Risk tier": str(key), "Transactions": int(value or 0)} for key, value in risk_distribution.items()]
            )
            dist_df = dist_df[dist_df["Transactions"] > 0]
            if not dist_df.empty:
                fig = px.pie(
                    dist_df,
                    names="Risk tier",
                    values="Transactions",
                    hole=0.62,
                    color="Risk tier",
                    color_discrete_map={
                        "LOW": "#159B82", "MEDIUM": "#E5A13A",
                        "HIGH": "#F47B20", "CRITICAL": "#D9534F",
                    },
                )
                fig.update_traces(textposition="inside", textinfo="percent")
                fig = style_figure(fig, 300)
                fig.update_layout(showlegend=True, legend=dict(orientation="h", y=-0.13, x=0))
                st.plotly_chart(fig, use_container_width=True)
            else:
                empty_state("No risk tiers recorded", "The model distribution will display once transactions are scored.", "◌")
        else:
            empty_state("No distribution data", "Risk-tier distribution will appear once transactions are available.", "◌")

st.write("")
merchant_col, country_col = st.columns(2, gap="large")
with merchant_col:
    with st.container(border=True):
        section_header("High-risk merchant categories", "Categories associated with high and critical model outcomes.")
        rows = patterns.get("top_merchant_categories", []) if patterns else []
        if rows:
            chart_df = pd.DataFrame(rows)
            if {"category", "count"}.issubset(chart_df.columns):
                chart_df["count"] = pd.to_numeric(chart_df["count"], errors="coerce").fillna(0)
                chart_df = chart_df.sort_values("count", ascending=True)
                fig = px.bar(
                    chart_df,
                    x="count",
                    y="category",
                    orientation="h",
                    color_discrete_sequence=["#F47B20"],
                    labels={"count": "Flagged transactions", "category": "Merchant category"},
                )
                fig = style_figure(fig, max(250, len(chart_df) * 38))
                st.plotly_chart(fig, use_container_width=True)
            else:
                empty_state("Merchant fields unavailable", "The backend did not return category and count values.", "▤")
        else:
            empty_state("No merchant patterns yet", "Merchant exposure will appear after high-risk records are scored.", "▤")
with country_col:
    with st.container(border=True):
        section_header("High-risk transaction countries", "Countries associated with high and critical model outcomes.")
        rows = patterns.get("top_countries", []) if patterns else []
        if rows:
            chart_df = pd.DataFrame(rows)
            if {"country", "count"}.issubset(chart_df.columns):
                chart_df["count"] = pd.to_numeric(chart_df["count"], errors="coerce").fillna(0)
                chart_df = chart_df.sort_values("count", ascending=True)
                fig = px.bar(
                    chart_df,
                    x="count",
                    y="country",
                    orientation="h",
                    color_discrete_sequence=["#159B82"],
                    labels={"count": "Flagged transactions", "country": "Country"},
                )
                fig = style_figure(fig, max(250, len(chart_df) * 38))
                st.plotly_chart(fig, use_container_width=True)
            else:
                empty_state("Country fields unavailable", "The backend did not return country and count values.", "⌖")
        else:
            empty_state("No country patterns yet", "Country exposure will appear after high-risk records are scored.", "⌖")
