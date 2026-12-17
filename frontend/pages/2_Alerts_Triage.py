"""Alert queue and incident actions."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

from components.api_client import get_api_client
from components.theme import apply_theme
from components.ui import page_header, render_sidebar

st.set_page_config(page_title="Alerts | SentinelGuard", page_icon="🚨", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Sign in from the main page to access Alerts.")
    st.stop()

render_sidebar()

page_header("Alerts & Incidents", "Review, assign and investigate suspicious transactions.")

all_alerts = api.get_alerts(page=1, page_size=100) or []
critical = sum(1 for a in all_alerts if str(a.get("severity", "")).upper() == "CRITICAL")
high = sum(1 for a in all_alerts if str(a.get("severity", "")).upper() == "HIGH")
open_count = sum(1 for a in all_alerts if str(a.get("status", "")).upper() in {"OPEN", "ASSIGNED", "INVESTIGATING"})
k1, k2, k3 = st.columns(3)
k1.metric("Total alerts", len(all_alerts))
k2.metric("Critical / high", critical + high)
k3.metric("Open alerts", open_count)

st.divider()
f1, f2 = st.columns(2)
with f1:
    status_filter = st.selectbox("Status", ["ALL", "OPEN", "ASSIGNED", "INVESTIGATING", "RESOLVED", "CLOSED"])
with f2:
    severity_filter = st.selectbox("Severity", ["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW"])

alerts = api.get_alerts(
    page=1,
    page_size=100,
    status=None if status_filter == "ALL" else status_filter,
    severity=None if severity_filter == "ALL" else severity_filter,
) or []

if alerts:
    rows = []
    for alert in alerts:
        rows.append({
            "Severity": alert.get("severity", "MEDIUM"),
            "Alert": alert.get("title", "Risk alert"),
            "Transaction ID": str(alert.get("transaction_id") or "N/A")[:16],
            "Status": alert.get("status", "OPEN"),
            "Assigned to": alert.get("assigned_to") or "Unassigned",
            "Created": str(alert.get("created_at", ""))[:16].replace("T", " "),
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    alert_ids = [a.get("id") for a in alerts if a.get("id")]
    selected_id = st.selectbox(
        "Open alert",
        alert_ids,
        format_func=lambda value: (
            f"{next((a.get('severity', 'MEDIUM') for a in alerts if a.get('id') == value), 'MEDIUM')} · "
            f"{next((a.get('title', 'Risk alert') for a in alerts if a.get('id') == value), value)[:60]}"
        ),
    )
    selected = next((a for a in alerts if a.get("id") == selected_id), None)

    if selected:
        st.divider()
        detail_col, action_col = st.columns([1.25, 1])
        with detail_col:
            st.subheader(selected.get("title", "Fraud risk alert"))
            st.write(selected.get("description") or "No alert description is available.")
            st.caption(f"Alert ID: {selected_id}")
            st.markdown(f"**Severity:** {selected.get('severity', 'MEDIUM')}")
            st.markdown(f"**Current status:** {selected.get('status', 'OPEN')}")
            st.markdown(f"**Assigned to:** {selected.get('assigned_to') or 'Unassigned'}")
            st.caption(f"Transaction ID: {selected.get('transaction_id') or 'N/A'}")
            txn_id = selected.get("transaction_id")
            txn = api.get_transaction(txn_id) if txn_id else None
            if txn:
                t1, t2, t3 = st.columns(3)
                t1.metric("Amount", f"{txn.get('currency', 'USD')} {float(txn.get('amount') or 0):,.2f}")
                t2.metric("Channel", txn.get("channel") or "N/A")
                t3.metric("Country", txn.get("country") or "N/A")
        with action_col:
            st.subheader("Update alert")
            user = st.session_state.get("user") or {}
            if user.get("role") in {"admin", "analyst"}:
                statuses = ["OPEN", "ASSIGNED", "INVESTIGATING", "RESOLVED", "CLOSED"]
                current = selected.get("status", "OPEN")
                index = statuses.index(current) if current in statuses else 0
                with st.form("alert_update_form"):
                    new_status = st.selectbox("Status", statuses, index=index)
                    assigned_to = st.text_input("Assignee user ID", value=selected.get("assigned_to") or "")
                    note = st.text_area("Analyst note", placeholder="Add a short note about this alert...")
                    save = st.form_submit_button("Save update", type="primary", use_container_width=True)
                if save:
                    payload = {"status": new_status, "note": note.strip()}
                    if assigned_to.strip():
                        payload["assigned_to"] = assigned_to.strip()
                    updated = api.patch_alert(selected_id, payload)
                    if updated:
                        st.success("Alert updated.")
                        st.rerun()
                if st.button("Create investigation", use_container_width=True):
                    created = api.create_investigation(selected_id, notes=note.strip() if "note" in locals() else "")
                    if created:
                        st.success("Investigation created.")
                        st.rerun()
            else:
                st.info("Viewer accounts have read-only access.")
else:
    st.info("No alerts match the selected filters.")

st.divider()
st.subheader("Export report")
export_format = st.radio("Format", ["csv", "pdf"], horizontal=True)
report = api.export_report(fmt=export_format) if st.button("Prepare report") else None
if report:
    st.download_button(
        "Download report",
        data=report,
        file_name=f"sentinelguard_alerts.{export_format}",
        mime="text/csv" if export_format == "csv" else "application/pdf",
    )
