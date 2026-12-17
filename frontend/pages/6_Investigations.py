"""Investigation case management."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

from components.api_client import get_api_client
from components.theme import apply_theme
from components.ui import page_header, render_sidebar

st.set_page_config(page_title="Investigations | SentinelGuard", page_icon="🔍", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Sign in from the main page to access Investigations.")
    st.stop()

render_sidebar()

page_header("Investigations", "Review cases created from fraud alerts and record investigation findings.")

cases = api.get_investigations() or []
if not cases:
    st.info("No investigation cases yet. Create a case from the Alerts page.")
    st.stop()

open_count = sum(1 for case in cases if str(case.get("status", "")).upper() in {"OPEN", "IN_PROGRESS"})
closed_count = sum(1 for case in cases if str(case.get("status", "")).upper() == "CLOSED")
a, b, c = st.columns(3)
a.metric("Total cases", len(cases))
b.metric("Open cases", open_count)
c.metric("Closed cases", closed_count)

st.divider()
list_col, detail_col = st.columns([0.9, 1.4])
with list_col:
    st.subheader("Case list")
    rows = [{
        "Case ID": str(case.get("id", ""))[:8],
        "Status": case.get("status", "OPEN"),
        "Decision": case.get("decision") or "Pending",
        "Created": str(case.get("created_at", ""))[:10],
    } for case in cases]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    ids = [case.get("id") for case in cases if case.get("id")]
    selected_id = st.selectbox(
        "Select a case",
        ids,
        format_func=lambda value: f"Case {value[:8]}",
    )

selected = api.get_investigation(selected_id) if selected_id else None
with detail_col:
    st.subheader("Case details")
    if selected:
        st.markdown(f"**Case ID:** {selected.get('id', 'N/A')}")
        st.markdown(f"**Linked alert:** {selected.get('alert_id', 'N/A')}")
        st.markdown(f"**Status:** {selected.get('status', 'OPEN')}")
        st.markdown(f"**Decision:** {selected.get('decision') or 'PENDING'}")

        alert_id = selected.get("alert_id")
        if alert_id:
            alert_rows = api.get_alerts(page=1, page_size=100) or []
            linked = next((item for item in alert_rows if item.get("id") == alert_id), None)
            if linked:
                st.caption(f"Alert: {linked.get('title', 'Risk alert')} · Severity: {linked.get('severity', 'N/A')}")

        st.divider()
        st.subheader("Investigation notes")
        notes = selected.get("notes") or []
        if notes:
            for item in notes:
                if isinstance(item, dict):
                    author = item.get("actor") or item.get("author") or "Analyst"
                    timestamp = str(item.get("timestamp") or item.get("ts") or "")[:16].replace("T", " ")
                    st.markdown(f"**{author}** · {timestamp}")
                    st.write(item.get("text", ""))
                else:
                    st.write(item)
                st.markdown("---")
        else:
            st.caption("No notes have been added to this case.")

        user = st.session_state.get("user") or {}
        if user.get("role") in {"admin", "analyst"}:
            with st.form("investigation_note_form"):
                note = st.text_area("Add investigation note")
                add = st.form_submit_button("Add note", type="primary", use_container_width=True)
            if add:
                if not note.strip():
                    st.warning("Enter a note first.")
                else:
                    response = api.add_investigation_note(selected_id, note.strip())
                    if response:
                        st.success("Note added.")
                        st.rerun()

            statuses = ["OPEN", "IN_PROGRESS", "CLOSED"]
            decisions = ["PENDING", "CONFIRMED_FRAUD", "FALSE_POSITIVE", "SAR_FILED", "ACCOUNT_LOCKED"]
            current_status = str(selected.get("status") or "OPEN").upper()
            current_decision = str(selected.get("decision") or "PENDING").upper()
            x, y = st.columns(2)
            new_status = x.selectbox("Status", statuses, index=statuses.index(current_status) if current_status in statuses else 0)
            new_decision = y.selectbox("Decision", decisions, index=decisions.index(current_decision) if current_decision in decisions else 0)
            if st.button("Save case update", type="primary"):
                response = api.update_investigation(selected_id, {"status": new_status, "decision": new_decision})
                if response:
                    st.success("Case updated.")
                    st.rerun()
        else:
            st.info("Viewer access is read-only.")
    else:
        st.caption("Select a case to see its details.")
