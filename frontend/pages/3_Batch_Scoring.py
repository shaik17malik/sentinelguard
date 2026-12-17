"""Batch scoring workspace with CSV validation, preview and downloadable output."""
from __future__ import annotations

import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

from components.api_client import get_api_client
from components.theme import apply_theme
from components.ui import empty_state, metric_grid, page_header, section_header

st.set_page_config(page_title="Batch Scoring | SentinelGuard", page_icon="📂", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Batch Scoring.")
    st.stop()

page_header(
    "Batch Transaction Scoring",
    "Upload a CSV file to evaluate multiple transactions through the fraud detection pipeline.",
    eyebrow="BULK ANALYSIS",
)

sample = pd.DataFrame(
    [
        {"account_id": "ACC-10001", "amount": 45.50, "currency": "USD", "transaction_type": "purchase", "merchant_category": "groceries", "country": "US", "channel": "pos", "device_risk_score": 0.05, "ip_risk_score": 0.05, "customer_history": 520},
        {"account_id": "ACC-10002", "amount": 2800.00, "currency": "USD", "transaction_type": "withdrawal", "merchant_category": "atm", "country": "RU", "channel": "atm", "device_risk_score": 0.85, "ip_risk_score": 0.90, "customer_history": 80},
    ]
)
template_bytes = sample.to_csv(index=False).encode("utf-8")

metric_grid(
    [
        {"label": "Maximum file size", "value": "50 MB"},
        {"label": "Maximum rows", "value": "1,000"},
        {"label": "Accepted format", "value": "CSV"},
        {"label": "Output", "value": "CSV results"},
    ],
    columns=4,
)

st.write("")
upload_col, guide_col = st.columns([1.25, 0.75], gap="large")
with upload_col:
    with st.container(border=True):
        section_header("Upload transaction file", "Choose a CSV file from your device. A preview is shown before scoring.")
        uploaded_file = st.file_uploader("Choose CSV file", type=["csv"], key="batch_csv")
        if uploaded_file:
            st.caption(f"Selected file: {uploaded_file.name} · {uploaded_file.size / 1024:.1f} KB")
with guide_col:
    with st.container(border=True):
        section_header("CSV preparation guide", "Required and recommended fields.")
        st.markdown(
            """
            **Required**
            - `amount` — numeric transaction amount

            **Recommended**
            - `account_id`
            - `currency`
            - `transaction_type`
            - `merchant_category`
            - `country`
            - `channel`
            - `device_risk_score`
            - `ip_risk_score`

            The API supplies defaults for several optional fields.
            """
        )
        st.download_button(
            "↓ Download sample CSV",
            data=template_bytes,
            file_name="sentinelguard_batch_template.csv",
            mime="text/csv",
            use_container_width=True,
        )

if uploaded_file is not None:
    try:
        file_bytes = uploaded_file.getvalue()
        preview_df = pd.read_csv(io.BytesIO(file_bytes))
        if preview_df.empty:
            st.error("The uploaded CSV has no transaction rows.")
        elif "amount" not in preview_df.columns:
            st.error("The CSV must contain an amount column.")
        elif len(preview_df) > 1000:
            st.error("The API accepts up to 1,000 rows per batch. Split this file into smaller files.")
        else:
            st.write("")
            with st.container(border=True):
                section_header("File preview", f"{len(preview_df):,} rows · {len(preview_df.columns)} columns")
                st.dataframe(preview_df.head(8), use_container_width=True, hide_index=True)
                st.caption("Review the first eight rows before sending the file for scoring.")
                run_col, clear_col = st.columns([1, 1])
                with run_col:
                    run_batch = st.button("Run batch scoring  →", type="primary", use_container_width=True)
                with clear_col:
                    if st.button("Clear previous results", use_container_width=True):
                        st.session_state.pop("batch_result", None)
                        st.rerun()
            if run_batch:
                with st.spinner("Processing transactions through the scoring pipeline..."):
                    response = api.batch_score(file_bytes, uploaded_file.name)
                if response:
                    st.session_state["batch_result"] = response
                    st.session_state["batch_filename"] = uploaded_file.name
                    st.success("Batch scoring completed.")
    except Exception as exc:
        st.error(f"Unable to read this CSV file: {exc}")

batch = st.session_state.get("batch_result")
if batch:
    st.write("")
    st.divider()
    section_header("Batch scoring results", f"Batch ID: {batch.get('batch_id', 'N/A')}")
    rows = batch.get("results", []) or []
    errors = batch.get("errors", []) or []
    total = int(batch.get("row_count", len(rows) + len(errors)) or 0)
    successful = int(batch.get("success_count", len(rows)) or 0)
    failed = int(batch.get("error_count", len(errors)) or 0)
    flagged = sum(1 for row in rows if str(row.get("risk_tier", "")).upper() in {"HIGH", "CRITICAL"})
    metric_grid(
        [
            {"label": "Total rows", "value": f"{total:,}"},
            {"label": "Successfully scored", "value": f"{successful:,}"},
            {"label": "High / critical", "value": f"{flagged:,}"},
            {"label": "Processing errors", "value": f"{failed:,}"},
        ],
        columns=4,
    )
    st.caption(f"Processing time: {float(batch.get('processing_ms', 0) or 0):.1f} ms")

    if rows:
        result_df = pd.DataFrame(rows)
        result_df = result_df.rename(
            columns={
                "row_index": "Row",
                "transaction_id": "Transaction ID",
                "risk_tier": "Risk tier",
                "fraud_probability": "Fraud probability",
                "risk_score": "Risk score",
                "status": "Processing status",
            }
        )
        if "Fraud probability" in result_df.columns:
            result_df["Fraud probability"] = result_df["Fraud probability"].apply(
                lambda value: f"{float(value) * 100:.2f}%" if pd.notna(value) else "N/A"
            )
        with st.container(border=True):
            section_header("Scored transaction records", "Download the scored rows for review or reporting.")
            st.dataframe(result_df, use_container_width=True, hide_index=True)
            csv_out = result_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "↓ Download scored results",
                data=csv_out,
                file_name=f"scored_{st.session_state.get('batch_filename', 'transactions.csv')}",
                mime="text/csv",
                type="primary",
            )
    else:
        empty_state("No rows were successfully scored", "Review the row-level errors and correct the source CSV.", "!")
    if errors:
        with st.expander(f"View {len(errors)} row-level errors"):
            st.dataframe(pd.DataFrame(errors), use_container_width=True, hide_index=True)
