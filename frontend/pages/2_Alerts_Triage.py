"""Alert management with severity overview, transaction context and analyst actions."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

from components.api_client import get_api_client
from components.theme import apply_theme
from components.ui import empty_state, metric_grid, page_header, section_header

st.set_page_config(page_title="Alerts & Incidents | SentinelGuard", page_icon="🚨", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Alerts & Incidents.")
    st.stop()

page_header(
    "Alerts & Incident Triage",
    "Prioritise suspicious activity, review linked transactions and record analyst decisions.",
    eyebrow="FRAUD OPERATIONS",
)

user = st.session_state.get("user") or {}
can_manage = user.get("role") in {"admin", "analyst"}
all_alerts = api.get_alerts(page=1, page_size=100) or []
critical_count = sum(1 for item in all_alerts if str(item.get("severity", "")).upper() == "CRITICAL")
high_count = sum(1 for item in all_alerts if str(item.get("severity", "")).upper() == "HIGH")
open_count = sum(1 for item in all_alerts if str(item.get("status", "")).upper() in {"OPEN", "ASSIGNED", "INVESTIGATING"})
resolved_count = sum(1 for item in all_alerts if str(item.get("status", "")).upper() in {"RESOLVED", "CLOSED"})

metric_grid(
    [
        {"label": "Total alerts", "value": f"{len(all_alerts):,}"},
        {"label": "Critical", "value": f"{critical_count:,}", "delta": "Priority queue" if critical_count else "No critical cases"},
        {"label": "High severity", "value": f"{high_count:,}"},
        {"label": "Open / in progress", "value": f"{open_count:,}", "delta": f"{resolved_count} resolved"},
    ],
    columns=4,
)

st.write("")
with st.container(border=True):
    section_header("Alert queue", "Filter the live queue by workflow status and severity.")
    f1, f2, f3 = st.columns([1, 1, 1.2])
    with f1:
        status_filter = st.selectbox("Workflow status", ["ALL", "OPEN", "ASSIGNED", "INVESTIGATING", "RESOLVED", "CLOSED"])
    with f2:
        severity_filter = st.selectbox("Severity", ["ALL", "CRITICAL", "HIGH", "MEDIUM", "LOW"])
    with f3:
        st.write("")
        refresh = st.button("↻ Refresh alert queue", use_container_width=True)
    if refresh:
        st.rerun()

status_param = None if status_filter == "ALL" else status_filter
severity_param = None if severity_filter == "ALL" else severity_filter
alerts = api.get_alerts(page=1, page_size=100, status=status_param, severity=severity_param) or []

if not alerts:
    empty_state("No alerts match these filters", "New high-risk and critical alerts will appear here when transactions are evaluated.", "◇")
else:
    alert_rows = []
    for item in alerts:
        alert_rows.append(
            {
                "Alert": item.get("title", "Risk alert"),
                "Severity": item.get("severity", "MEDIUM"),
                "Status": item.get("status", "OPEN"),
                "Transaction ID": item.get("transaction_id", "N/A"),
                "Assigned to": item.get("assigned_to") or "Unassigned",
                "Created": str(item.get("created_at", ""))[:19].replace("T", " "),
                "Alert ID": str(item.get("id", ""))[:8],
            }
        )
    st.dataframe(pd.DataFrame(alert_rows), use_container_width=True, hide_index=True)

    st.write("")
    left, right = st.columns([1.15, 0.95], gap="large")
    with left:
        with st.container(border=True):
            section_header("Incident details", "Select an alert to inspect the linked transaction and alert context.")
            alert_ids = [item.get("id") for item in alerts if item.get("id")]
            selected_id = st.selectbox(
                "Select incident",
                alert_ids,
                format_func=lambda value: (
                    f"{next((x.get('severity', 'MEDIUM') for x in alerts if x.get('id') == value), 'N/A')} · "
                    f"{next((x.get('title', 'Risk alert') for x in alerts if x.get('id') == value), value[:8])[:68]}"
                ),
            )
            selected_alert = next((item for item in alerts if item.get("id") == selected_id), None)
            if selected_alert:
                st.markdown(f"### {selected_alert.get('title', 'Fraud risk alert')}")
                st.write(selected_alert.get("description") or "No additional description is available.")
                st.caption(f"Alert ID: {selected_id}")
                txn_id = selected_alert.get("transaction_id")
                transaction = api.get_transaction(txn_id) if txn_id else None
                if transaction:
                    txn = transaction.get("scoring") or {}
                    metric_grid(
                        [
                            {"label": "Account", "value": transaction.get("account_id", "N/A")},
                            {"label": "Amount", "value": f"{transaction.get('currency', 'USD')} {float(transaction.get('amount') or 0):,.2f}"},
                            {"label": "Risk score", "value": f"{txn.get('risk_score', '—')}"},
                        ],
                        columns=3,
                    )
                    st.caption(
                        f"Transaction type: {transaction.get('transaction_type') or 'N/A'}  ·  "
                        f"Channel: {transaction.get('channel') or 'N/A'}  ·  "
                        f"Merchant: {transaction.get('merchant_category') or 'N/A'}  ·  "
                        f"Country: {transaction.get('country') or 'N/A'}"
                    )
                else:
                    st.info("Transaction details are not available for this alert.")
                st.divider()
                st.markdown(f"**Current status:** {selected_alert.get('status', 'OPEN')}")
                st.markdown(f"**Severity:** {selected_alert.get('severity', 'MEDIUM')}")
                st.markdown(f"**Assigned to:** {selected_alert.get('assigned_to') or 'Unassigned'}")
                st.caption(f"Created at: {str(selected_alert.get('created_at', ''))[:19].replace('T', ' ')}")

    with right:
        with st.container(border=True):
            section_header("Analyst actions", "Update the incident status or escalate it to a formal investigation.")
            if can_manage:
                if selected_alert:
                    allowed_statuses = ["OPEN", "ASSIGNED", "INVESTIGATING", "RESOLVED", "CLOSED"]
                    current_status = selected_alert.get("status", "OPEN")
                    status_index = allowed_statuses.index(current_status) if current_status in allowed_statuses else 0
                    with st.form("alert_update_form"):
                        new_status = st.selectbox("New status", allowed_statuses, index=status_index)
                        assigned_to = st.text_input(
                            "Assignee user ID (optional)",
                            value=selected_alert.get("assigned_to") or "",
                            help="Enter an existing user ID to assign this alert. Leave blank to keep the current assignment.",
                        )
                        note = st.text_area("Analyst note", placeholder="Record why this incident is being updated...")
                        save = st.form_submit_button("Save incident update", type="primary", use_container_width=True)
                    if save:
                        payload = {"status": new_status, "note": note.strip()}
                        if assigned_to.strip():
                            payload["assigned_to"] = assigned_to.strip()
                        response = api.patch_alert(selected_id, payload)
                        if response:
                            st.success("Incident updated.")
                            st.rerun()

                    st.write("")
                    if st.button("＋ Create investigation case", use_container_width=True):
                        created = api.create_investigation(
                            selected_id,
                            notes=f"Escalated from alert {selected_id[:8]}. {note.strip()}",
                        )
                        if created:
                            st.success(f"Investigation case {created.get('id', '')[:8]} created.")
                            st.rerun()
            else:
                st.info("Your Viewer role is read-only. An administrator can grant analyst permissions for incident updates.")
        with st.container(border=True):
            section_header("Export risk report", "Download transaction risk data for offline review.")
            export_format = st.radio("File format", ["csv", "pdf"], horizontal=True)
            if st.button("Prepare report", use_container_width=True):
                report = api.export_report(fmt=export_format)
                if report:
                    st.download_button(
                        "Download report",
                        data=report,
                        file_name=f"sentinelguard_risk_report.{export_format}",
                        mime="text/csv" if export_format == "csv" else "application/pdf",
                        use_container_width=True,
                    )
