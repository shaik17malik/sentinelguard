"""SentinelGuard – Batch Transaction Risk Scoring."""
from __future__ import annotations

import io
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st
from components.theme import apply_theme

apply_theme()
from components.api_client import get_api_client

st.set_page_config(page_title="Batch Scoring | SentinelGuard", page_icon="📂", layout="wide")
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Batch Scoring.")
    st.stop()

st.title("📂 Batch Transaction File Scoring")
st.markdown("Upload a CSV file containing transactions to perform offline/bulk fraud risk evaluation.")

uploaded_file = st.file_uploader("Select CSV File", type=["csv"])

if uploaded_file is not None:
    file_bytes = uploaded_file.getvalue()
    try:
        preview_df = pd.read_csv(io.BytesIO(file_bytes))
        st.markdown(f"**Loaded {len(preview_df)} transactions from `{uploaded_file.name}`**")
        st.dataframe(preview_df.head(5), use_container_width=True)

        if st.button("🚀 Run Batch Risk Scoring", type="primary"):
            with st.spinner("Scoring batch across ML pipeline..."):
                res = api.batch_score(file_bytes, uploaded_file.name)

            if res:
                st.success("Batch scoring complete!")

                total = res.get("total_rows", len(preview_df))
                sc_count = res.get("scored", 0)
                flagged = res.get("flagged_high_or_critical", 0)

                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Total Records", f"{total:,}")
                m2.metric("Successfully Scored", f"{sc_count:,}")
                m3.metric("Flagged High / Critical", f"{flagged:,}")
                m4.metric("Flagged Rate", f"{(flagged / max(sc_count, 1)) * 100:.2f}%")

                rows = res.get("results", [])
                if rows:
                    results_df = pd.DataFrame(rows)
                    st.subheader("Results Preview")
                    st.dataframe(results_df.head(20), use_container_width=True)

                    csv_data = results_df.to_csv(index=False).encode("utf-8")
                    st.download_button(
                        label="📥 Download Scored Results CSV",
                        data=csv_data,
                        file_name=f"scored_{uploaded_file.name}",
                        mime="text/csv",
                    )
    except Exception as exc:
        st.error(f"Error parsing uploaded CSV: {exc}")
else:
    st.info("Tip: You can use sample rows from `data/synthetic/banking_transactions.csv` to test the batch scoring workflow.")
