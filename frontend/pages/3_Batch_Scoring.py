"""CSV batch transaction scoring."""
from __future__ import annotations

import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

from components.api_client import get_api_client
from components.theme import apply_theme
from components.ui import page_header, render_sidebar

st.set_page_config(page_title="Batch Scoring | SentinelGuard", page_icon="📂", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Sign in from the main page to access Batch Scoring.")
    st.stop()

render_sidebar()

page_header("Batch Scoring", "Upload a CSV file to score many transactions in one operation.")

sample = pd.DataFrame([
    {
        "account_id": "ACC-10001",
        "amount": 45.50,
        "currency": "USD",
        "transaction_type": "purchase",
        "merchant_category": "groceries",
        "country": "US",
        "channel": "pos",
        "device_risk_score": 0.05,
        "ip_risk_score": 0.05,
        "customer_history": 520,
    },
    {
        "account_id": "ACC-10002",
        "amount": 2800.00,
        "currency": "USD",
        "transaction_type": "withdrawal",
        "merchant_category": "atm",
        "country": "RU",
        "channel": "atm",
        "device_risk_score": 0.85,
        "ip_risk_score": 0.90,
        "customer_history": 80,
    },
])
st.download_button(
    "Download sample CSV",
    data=sample.to_csv(index=False).encode("utf-8"),
    file_name="sentinelguard_batch_sample.csv",
    mime="text/csv",
)

uploaded = st.file_uploader("Choose transaction CSV", type=["csv"])
if uploaded:
    try:
        file_bytes = uploaded.getvalue()
        preview = pd.read_csv(io.BytesIO(file_bytes))
        if preview.empty:
            st.error("This CSV has no rows.")
        elif "amount" not in preview.columns:
            st.error("The CSV must contain an amount column.")
        elif len(preview) > 1000:
            st.error("The batch limit is 1,000 rows. Split the file and upload it again.")
        else:
            st.subheader("File preview")
            st.caption(f"{uploaded.name} · {len(preview):,} rows · {len(preview.columns)} columns")
            st.dataframe(preview.head(8), use_container_width=True, hide_index=True)
            if st.button("Run batch scoring", type="primary"):
                with st.spinner("Scoring transactions..."):
                    response = api.batch_score(file_bytes, uploaded.name)
                if response:
                    st.session_state["batch_result"] = response
                    st.session_state["batch_name"] = uploaded.name
                    st.rerun()
    except Exception as exc:
        st.error(f"Could not read this CSV: {exc}")

result = st.session_state.get("batch_result")
if result:
    st.divider()
    st.subheader("Scoring results")
    rows = result.get("results") or []
    errors = result.get("errors") or []
    total = int(result.get("row_count", 0) or 0)
    succeeded = int(result.get("success_count", len(rows)) or 0)
    failed = int(result.get("error_count", len(errors)) or 0)
    flagged = sum(1 for row in rows if str(row.get("risk_tier", "")).upper() in {"HIGH", "CRITICAL"})

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Rows uploaded", total)
    k2.metric("Successfully scored", succeeded)
    k3.metric("High / critical", flagged)
    k4.metric("Errors", failed)

    if rows:
        df = pd.DataFrame(rows)
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button(
            "Download scored CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name=f"scored_{st.session_state.get('batch_name', 'transactions.csv')}",
            mime="text/csv",
            type="primary",
        )
    if errors:
        with st.expander(f"Show {len(errors)} row errors"):
            st.dataframe(pd.DataFrame(errors), use_container_width=True, hide_index=True)
