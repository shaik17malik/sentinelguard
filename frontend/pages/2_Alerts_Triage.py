"""SentinelGuard – Alert Queue & Analyst Triage Workbench."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st
from components.theme import apply_theme
from components.api_client import get_api_client

st.set_page_config(page_title="Alerts Triage | SentinelGuard", page_icon="🚨", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Alert Triage.")
    st.stop()

st.title("Alerts & Incident Triage")
st.markdown("Review, prioritize, assign, and resolve suspicious activity flagged by the fraud engine.")

# ── Filter Bar ────────────────────────────────────────────────────────────────
f1, f2, f3, f4 = st.columns([1, 1, 1, 1])

with f1:
    status_filter = st.selectbox("Status", ["ALL", "OPEN", "ASSIGNED", "INVESTIGATING", "RESOLVED", "CLOSED"], index=0)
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
            "Alert": a.get("title", "Risk alert"),
            "Transaction ID": a.get("transaction_id", "N/A"),
            "Severity": a.get("severity", "MEDIUM"),
            "Status": a.get("status", "OPEN"),
            "Assigned To": a.get("assigned_to") or "Unassigned",
            "Created": str(a.get("created_at", ""))[:19].replace("T", " "),
        })

    df = pd.DataFrame(table_data)
    st.dataframe(df, use_container_width=True)

    st.divider()
    st.subheader("Alert details and actions")

    alert_ids = [a.get("id") for a in alerts if a.get("id")]
    selected_id = st.selectbox(
        "Select an alert",
        alert_ids,
        format_func=lambda x: f"Alert #{x[:8]} · {next((a.get('severity', 'MEDIUM') for a in alerts if a.get('id') == x), 'N/A')}",
    )

    selected_alert = next((a for a in alerts if a.get("id") == selected_id), None)
    if selected_alert:
        txn_id = selected_alert.get("transaction_id")
        transaction = api.get_transaction(txn_id) if txn_id else None

        c1, c2 = st.columns([1.4, 1])
        with c1:
            st.markdown(f"**{selected_alert.get('title', 'Fraud risk alert')}**")
            st.markdown(selected_alert.get("description") or "No additional description is available.")
            st.caption(f"Linked transaction record: {txn_id or 'N/A'}")
            if transaction:
                t1, t2, t3 = st.columns(3)
                t1.metric("Account", transaction.get("account_id", "N/A"))
                t2.metric(
                    "Amount",
                    f"{transaction.get('currency', 'USD')} {float(transaction.get('amount') or 0):,.2f}",
                )
                t3.metric("Country", transaction.get("country") or "N/A")
                st.caption(
                    f"Transaction type: {transaction.get('transaction_type') or 'N/A'} · "
                    f"Channel: {transaction.get('channel') or 'N/A'} · "
                    f"Merchant: {transaction.get('merchant_category') or 'N/A'}"
                )
            else:
                st.caption("Linked transaction details are not currently available.")
        with c2:
            st.markdown(f"**Severity:** {selected_alert.get('severity', 'MEDIUM')}")
            st.markdown(f"**Current status:** {selected_alert.get('status', 'OPEN')}")
            st.markdown(f"**Assigned to:** {selected_alert.get('assigned_to') or 'Unassigned'}")
            st.caption(f"Created: {str(selected_alert.get('created_at', ''))[:19].replace('T', ' ')}")

        current_user = st.session_state.get("user") or {}
        can_manage_alerts = current_user.get("role") in {"admin", "analyst"}
        if can_manage_alerts:
            st.divider()
            st.markdown("##### Update alert")
            with st.form("alert_update_form"):
                allowed_statuses = ["OPEN", "ASSIGNED", "INVESTIGATING", "RESOLVED", "CLOSED"]
                current_status = selected_alert.get("status", "OPEN")
                status_index = allowed_statuses.index(current_status) if current_status in allowed_statuses else 0
                new_status = st.selectbox("Status", allowed_statuses, index=status_index)
                notes = st.text_area("Analyst note", placeholder="Record the reason for this status change...")
                save_update = st.form_submit_button("Save alert update", type="primary", use_container_width=True)
            if save_update:
                patch_res = api.patch_alert(selected_id, {"status": new_status, "note": notes.strip()})
                if patch_res:
                    st.success("Alert update saved.")
                    st.rerun()

            if st.button("Create formal investigation", use_container_width=True):
                inv_res = api.create_investigation(
                    selected_id,
                    notes=f"Escalated from alert #{selected_id[:8]}: {notes.strip()}",
                )
                if inv_res:
                    st.success(f"Investigation #{inv_res.get('id', '')[:8]} created.")
                    st.rerun()
        else:
            st.info("Viewer access is read-only. Ask an administrator for analyst permissions to update or escalate alerts.")

st.divider()
# Export Section
st.subheader("Export transaction risk report")
col_exp1, col_exp2 = st.columns([2, 1])
with col_exp1:
    exp_format = st.radio("Export Format", ["csv", "pdf"], horizontal=True)
with col_exp2:
    st.write("")
    if st.button("Prepare report download", use_container_width=True):
        data_bytes = api.export_report(fmt=exp_format)
        if data_bytes:
            st.download_button(
                label=f"Click to Download {exp_format.upper()}",
                data=data_bytes,
                file_name=f"sentinelguard_report.{exp_format}",
                mime="text/csv" if exp_format == "csv" else "application/pdf",
            )
