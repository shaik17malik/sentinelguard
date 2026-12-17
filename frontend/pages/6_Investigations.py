"""SentinelGuard – Investigation Workbench & SAR Case Management."""
from __future__ import annotations

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st
from components.theme import apply_theme

apply_theme()
from components.api_client import get_api_client

st.set_page_config(page_title="Investigations | SentinelGuard", page_icon="🔍", layout="wide")
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Investigations.")
    st.stop()

st.title("🔍 Investigation Workbench & Case Management")
st.markdown("Forensic case files, audit trail, SAR documentation, and analyst collaboration notes.")

investigations = api.get_investigations()

if not investigations or len(investigations) == 0:
    st.info("No investigations opened yet. Escalate high-risk alerts from the [Alerts Triage](2_Alerts_Triage) page.")
else:
    col_list, col_case = st.columns([1, 2])

    with col_list:
        st.subheader("📁 Case Docket")
        inv_options = {inv["id"]: f"Case #{inv['id'][:8]} – {inv.get('status', 'OPEN')}" for inv in investigations}
        selected_inv_id = st.radio("Select Case File", list(inv_options.keys()), format_func=lambda x: inv_options[x])

    selected_case = next((inv for inv in investigations if inv["id"] == selected_inv_id), None)

    with col_case:
        if selected_case:
            st.subheader(f"📑 Case Details: #{selected_case['id'][:8]}")

            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f"**Linked Alert ID:** `{selected_case.get('alert_id', 'N/A')}`")
                st.markdown(f"**Current Status:** `{selected_case.get('status')}`")
                st.markdown(f"**Created At:** {selected_case.get('created_at', '')[:19].replace('T', ' ')}")
            with c2:
                st.markdown(f"**Investigator:** `{selected_case.get('assigned_to', 'Analyst')}`")
                st.markdown(f"**Outcome:** `{selected_case.get('outcome', 'PENDING')}`")

            st.divider()

            # Notes Timeline
            st.markdown("##### 📝 Case Log & Investigator Notes")
            notes = selected_case.get("notes", [])
            if notes:
                for note in notes:
                    if isinstance(note, dict):
                        author = note.get("author", "Analyst")
                        text = note.get("text", "")
                        ts = note.get("timestamp", "")[:19].replace("T", " ")
                        st.markdown(f"> **{author}** ({ts}):\n{text}")
                    else:
                        st.markdown(f"> {note}")
            else:
                st.caption("No notes recorded yet.")

            st.write("")
            with st.form("add_note_form"):
                new_note = st.text_area("Add Case Note / Finding", placeholder="Enter investigative observations, customer interview findings, or SAR filing notes...")
                submitted_note = st.form_submit_button("➕ Post Note", type="primary")

                if submitted_note and new_note.strip():
                    res = api.add_investigation_note(selected_inv_id, new_note.strip())
                    if res:
                        st.success("Note added!")
                        st.rerun()

            st.divider()
            st.markdown("##### ⚖️ Case Disposition")
            d1, d2 = st.columns(2)
            with d1:
                new_status = st.selectbox(
                    "Update Status",
                    ["OPEN", "IN_PROGRESS", "CLOSED_CONFIRMED_FRAUD", "CLOSED_FALSE_POSITIVE"],
                    index=["OPEN", "IN_PROGRESS", "CLOSED_CONFIRMED_FRAUD", "CLOSED_FALSE_POSITIVE"].index(selected_case.get("status", "OPEN")) if selected_case.get("status") in ["OPEN", "IN_PROGRESS", "CLOSED_CONFIRMED_FRAUD", "CLOSED_FALSE_POSITIVE"] else 0,
                )
            with d2:
                new_outcome = st.selectbox(
                    "Formal Outcome",
                    ["PENDING", "SAR_FILED", "CHARGEBACK_INITIATED", "ACCOUNT_LOCKED", "CLEARED_LEGITIMATE"],
                    index=0,
                )

            if st.button("Finalize Case Disposition", use_container_width=True):
                patch_res = api.update_investigation(selected_inv_id, {"status": new_status, "outcome": new_outcome})
                if patch_res:
                    st.success("Case disposition saved!")
                    st.rerun()
