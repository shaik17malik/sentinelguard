"""SentinelGuard – Investigation Workbench & SAR Case Management."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st
from components.theme import apply_theme
from components.api_client import get_api_client

st.set_page_config(page_title="Investigations | SentinelGuard", page_icon="🔍", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Investigations.")
    st.stop()

st.title("Investigations & Case Management")
st.markdown("Manage case files, investigative notes, audit context, and case outcomes.")

investigations = api.get_investigations()

if not investigations or len(investigations) == 0:
    st.info("No investigations opened yet. Escalate high-risk alerts from the [Alerts Triage](2_Alerts_Triage) page.")
else:
    col_list, col_case = st.columns([1, 2])

    with col_list:
        st.subheader("📁 Case Docket")
        inv_options = {inv["id"]: f"Case #{inv['id'][:8]} – {inv.get('status', 'OPEN')}" for inv in investigations}
        selected_inv_id = st.radio("Select Case File", list(inv_options.keys()), format_func=lambda x: inv_options[x])

    selected_summary = next((inv for inv in investigations if inv["id"] == selected_inv_id), None)
    selected_case = api.get_investigation(selected_inv_id) if selected_summary else None

    with col_case:
        if selected_case:
            st.subheader(f"Case details · #{selected_case['id'][:8]}")

            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"**Linked alert ID:** `{selected_case.get('alert_id', 'N/A')}`")
                st.markdown(f"**Current status:** `{selected_case.get('status', 'OPEN')}`")
                st.markdown(f"**Created at:** {str(selected_case.get('created_at', ''))[:19].replace('T', ' ')}")
            with c2:
                st.markdown(f"**Decision:** `{selected_case.get('decision') or 'PENDING'}`")
                st.caption("Investigator identity is not currently included in the investigation detail API response.")

            st.divider()
            st.markdown("##### Case log and investigator notes")
            notes = selected_case.get("notes", [])
            if notes:
                for note in notes:
                    if isinstance(note, dict):
                        author = note.get("actor") or note.get("author") or "Analyst"
                        note_text = note.get("text", "")
                        timestamp = str(note.get("timestamp") or note.get("ts") or "")[:19].replace("T", " ")
                        st.markdown(f"> **{author}** · {timestamp}\n>\n> {note_text}")
                    else:
                        st.markdown(f"> {note}")
            else:
                st.caption("No notes have been added to this case yet.")

            current_user = st.session_state.get("user") or {}
            can_manage_cases = current_user.get("role") in {"admin", "analyst"}
            if can_manage_cases:
                with st.form("add_note_form"):
                    new_note = st.text_area(
                        "Add case note",
                        placeholder="Record investigative observations, evidence reviewed, or follow-up actions...",
                    )
                    submitted_note = st.form_submit_button("Post note", type="primary", use_container_width=True)

                if submitted_note:
                    if not new_note.strip():
                        st.warning("Enter a note before submitting.")
                    else:
                        result = api.add_investigation_note(selected_inv_id, new_note.strip())
                        if result:
                            st.success("Case note added.")
                            st.rerun()

                st.divider()
                st.markdown("##### Case disposition")
                allowed_statuses = ["OPEN", "IN_PROGRESS", "CLOSED"]
                current_status = selected_case.get("status", "OPEN")
                status_index = allowed_statuses.index(current_status) if current_status in allowed_statuses else 0
                new_status = st.selectbox("Update status", allowed_statuses, index=status_index)
                decision_options = ["PENDING", "CONFIRMED_FRAUD", "FALSE_POSITIVE", "SAR_FILED", "ACCOUNT_LOCKED"]
                current_decision = selected_case.get("decision") or "PENDING"
                decision_index = decision_options.index(current_decision) if current_decision in decision_options else 0
                new_decision = st.selectbox("Decision", decision_options, index=decision_index)

                if st.button("Save case disposition", type="primary", use_container_width=True):
                    update_result = api.update_investigation(
                        selected_inv_id,
                        {"status": new_status, "decision": new_decision},
                    )
                    if update_result:
                        st.success("Case disposition saved.")
                        st.rerun()
            else:
                st.info("Viewer access is read-only. Ask an administrator for analyst permissions to update case notes or dispositions.")
        else:
            st.warning("Unable to load the selected investigation details. Refresh the page and try again.")
