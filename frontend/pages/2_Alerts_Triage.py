"""SentinelGuard – Alert Queue & Analyst Triage Workbench."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st
from components.theme import apply_theme

apply_theme()
from components.api_client import get_api_client

st.set_page_config(page_title="Alerts Triage | SentinelGuard", page_icon="🚨", layout="wide")
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Alert Triage.")
    st.stop()

st.title("🚨 Fraud Alert Queue & Analyst Triage")
st.markdown("Review suspicious transactions flagged by the AI engine and rule policies.")

# ── Filter Bar ────────────────────────────────────────────────────────────────
f1, f2, f3, f4 = st.columns([1, 1, 1, 1])

with f1:
    status_filter = st.selectbox("Status", ["ALL", "OPEN", "IN_REVIEW", "RESOLVED", "FALSE_POSITIVE", "ESCALATED"], index=0)
with f2:
    severity_filter = st.selectbox("Severity", ["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW"], index=0)
with f3:
    page_size = st.selectbox("Page Size", [10, 25, 50], index=1)
with f4:
    st.write("")
    st.write("")
    refresh = st.button("🔄 Refresh Queue", use_container_width=True)

# Query alerts
status_param = None if status_filter == "ALL" else status_filter
sev_param = None if severity_filter == "ALL" else severity_filter

alerts = api.get_alerts(page=1, page_size=page_size, status=status_param, severity=sev_param)

if not alerts:
    st.info("No alerts found matching the current filters.")
else:
    st.markdown(f"**Showing {len(alerts)} alerts**")

    # Render summary table
    table_data = []
    for a in alerts:
        table_data.append({
            "Alert ID": (str(a.get("id") or "unknown")[:8] + "..."),
            "Account": a.get("account_id"),
            "Amount ($)": f"${a.get('amount', 0):,.2f}",
            "Risk Score": a.get("risk_score"),
            "Severity": a.get("severity"),
            "Status": a.get("status"),
            "Reason": a.get("reason"),
            "Created": a.get("created_at", "")[:19].replace("T", " "),
        })

    df = pd.DataFrame(table_data)
    st.dataframe(df, use_container_width=True)

    st.divider()
    st.subheader("🔍 Alert Action & Detail Inspector")

    alert_ids = [a.get("id") for a in alerts if a.get("id")]
    selected_id = st.selectbox("Select Alert to Inspect / Update", alert_ids, format_func=lambda x: f"Alert #{x[:8]} (Score: {next((a.get('risk_score') for a in alerts if a.get('id')==x), 'N/A')})")

    selected_alert = next((a for a in alerts if a.get("id") == selected_id), None)
    if selected_alert:
        c1, c2, c3 = st.columns([1.5, 1, 1])

        with c1:
            st.markdown(f"**Account ID:** `{selected_alert.get('account_id')}`")
            st.markdown(f"**Transaction ID:** `{selected_alert.get('transaction_id')}`")
            st.markdown(f"**Amount:** `${selected_alert.get('amount', 0):,.2f}`")
            st.markdown(f"**Reason:** {selected_alert.get('reason')}")
            st.markdown(f"**Triggered Rules:** `{selected_alert.get('triggered_rules')}`")

        with c2:
            st.markdown(f"**Current Status:** `{selected_alert.get('status')}`")
            st.markdown(f"**Severity:** `{selected_alert.get('severity')}`")
            st.markdown(f"**Assigned To:** `{selected_alert.get('assigned_to', 'Unassigned')}`")
            st.markdown(f"**Created At:** {selected_alert.get('created_at')}")

        with c3:
            st.markdown("##### ⚡ Quick Update")
            new_status = st.selectbox("Set Status", ["OPEN", "IN_REVIEW", "RESOLVED", "FALSE_POSITIVE", "ESCALATED"], index=["OPEN", "IN_REVIEW", "RESOLVED", "FALSE_POSITIVE", "ESCALATED"].index(selected_alert.get("status", "OPEN")))
            notes = st.text_input("Analyst Note", value="")

            if st.button("💾 Save Status Update", type="primary", use_container_width=True):
                patch_res = api.patch_alert(selected_id, {"status": new_status, "notes": notes})
                if patch_res:
                    st.success("Alert updated successfully!")
                    st.rerun()

            st.write("")
            if st.button("📁 Escalate to Formal Investigation", use_container_width=True):
                inv_res = api.create_investigation(selected_id, notes=f"Escalated from Alert #{selected_id[:8]}: {notes}")
                if inv_res:
                    st.success(f"Investigation #{inv_res.get('id', '')[:8]} created!")
                    st.rerun()

st.divider()
# Export Section
st.subheader("📥 Export Alerts")
col_exp1, col_exp2 = st.columns([2, 1])
with col_exp1:
    exp_format = st.radio("Export Format", ["csv", "json"], horizontal=True)
with col_exp2:
    st.write("")
    if st.button("Download Alert Export", use_container_width=True):
        data_bytes = api.export_report(fmt=exp_format)
        if data_bytes:
            st.download_button(
                label=f"Click to Download {exp_format.upper()}",
                data=data_bytes,
                file_name=f"sentinelguard_alerts.{exp_format}",
                mime="text/csv" if exp_format == "csv" else "application/json",
            )
