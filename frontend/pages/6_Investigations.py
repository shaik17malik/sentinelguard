"""Investigation case management with case docket, timeline and disposition controls."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import html
import pandas as pd
import streamlit as st

from components.api_client import get_api_client
from components.theme import apply_theme
from components.ui import empty_state, metric_grid, page_header, section_header

st.set_page_config(page_title="Investigations | SentinelGuard", page_icon="🔍", layout="wide")
apply_theme()
api = get_api_client()

if not st.session_state.get("token"):
    st.warning("Please sign in from the main page to access Investigations.")
    st.stop()

page_header(
    "Investigations & Case Management",
    "Manage case records, document analyst findings and record the final case decision.",
    eyebrow="CASE MANAGEMENT",
)

user = st.session_state.get("user") or {}
can_manage = user.get("role") in {"admin", "analyst"}
investigations = api.get_investigations() or []
open_cases = sum(1 for item in investigations if str(item.get("status", "")).upper() in {"OPEN", "IN_PROGRESS"})
closed_cases = sum(1 for item in investigations if str(item.get("status", "")).upper() == "CLOSED")
pending_decisions = sum(1 for item in investigations if not item.get("decision"))

metric_grid(
    [
        {"label": "Total cases", "value": f"{len(investigations):,}"},
        {"label": "Open / in progress", "value": f"{open_cases:,}"},
        {"label": "Closed cases", "value": f"{closed_cases:,}"},
        {"label": "Pending decisions", "value": f"{pending_decisions:,}"},
    ],
    columns=4,
)

if not investigations:
    st.write("")
    empty_state("No investigation cases yet", "Escalate a high-risk alert from Alerts & Incident Triage to create the first case.", "⌕")
else:
    docket_col, detail_col = st.columns([0.82, 1.55], gap="large")
    with docket_col:
        with st.container(border=True):
            section_header("Investigation docket", "Select a case to view the full file.")
            docket_rows = [
                {
                    "Case": str(item.get("id", ""))[:8],
                    "Alert ID": str(item.get("alert_id", ""))[:8],
                    "Status": item.get("status", "OPEN"),
                    "Created": str(item.get("created_at", ""))[:10],
                }
                for item in investigations
            ]
            st.dataframe(pd.DataFrame(docket_rows), use_container_width=True, hide_index=True, height=220)
            inv_ids = [item["id"] for item in investigations if item.get("id")]
            selected_id = st.selectbox(
                "Open case file",
                inv_ids,
                format_func=lambda value: (
                    f"Case {value[:8]} · "
                    f"{next((item.get('status', 'OPEN') for item in investigations if item.get('id') == value), 'OPEN')}"
                ),
            )

    selected_case = api.get_investigation(selected_id) if selected_id else None
    with detail_col:
        with st.container(border=True):
            if selected_case:
                section_header(f"Case file · {selected_id[:8]}", "Investigation record, linked alert and analyst activity.")
                c1, c2, c3 = st.columns(3)
                c1.metric("Case status", selected_case.get("status", "OPEN"))
                c2.metric("Decision", selected_case.get("decision") or "PENDING")
                c3.metric("Notes recorded", len(selected_case.get("notes") or []))
                st.caption(
                    f"Linked alert: {selected_case.get('alert_id', 'N/A')} · "
                    f"Created: {str(selected_case.get('created_at', ''))[:19].replace('T', ' ')}"
                )

                alert_id = selected_case.get("alert_id")
                alert = api.get_alerts(page=1, page_size=100) or []
                linked_alert = next((item for item in alert if item.get("id") == alert_id), None)
                if linked_alert:
                    with st.expander("Linked alert context", expanded=False):
                        st.markdown(f"**{linked_alert.get('title', 'Fraud risk alert')}**")
                        st.write(linked_alert.get("description") or "No description.")
                        st.caption(f"Severity: {linked_alert.get('severity', 'N/A')} · Status: {linked_alert.get('status', 'N/A')}")

                st.divider()
                section_header("Investigation timeline", "Notes are stored with the investigator identity and timestamp.")
                notes = selected_case.get("notes") or []
                if notes:
                    for note in notes:
                        if isinstance(note, dict):
                            author = html.escape(str(note.get("actor") or note.get("author") or "Analyst"))
                            timestamp = html.escape(str(note.get("timestamp") or note.get("ts") or "")[:19].replace("T", " "))
                            note_text = html.escape(str(note.get("text", "")))
                            st.markdown(
                                f"""
                                <div class="sg-timeline-item">
                                  <div class="sg-timeline-dot"></div>
                                  <div><div class="sg-timeline-meta">{author} · {timestamp}</div>
                                  <div class="sg-timeline-note">{note_text}</div></div>
                                </div>
                                """,
                                unsafe_allow_html=True,
                            )
                        else:
                            st.markdown(f"> {note}")
                else:
                    empty_state("No case notes yet", "Record the first observation or investigation finding below.", "✎")

                if can_manage:
                    st.divider()
                    section_header("Analyst workspace", "Add evidence notes and update the final disposition.")
                    with st.form("add_case_note_form"):
                        new_note = st.text_area(
                            "Investigation note",
                            placeholder="Describe the evidence reviewed, customer contact, decision rationale or next steps...",
                        )
                        add_note = st.form_submit_button("Add note to case", type="primary", use_container_width=True)
                    if add_note:
                        if not new_note.strip():
                            st.warning("Enter a note before submitting.")
                        else:
                            response = api.add_investigation_note(selected_id, new_note.strip())
                            if response:
                                st.success("Investigation note saved.")
                                st.rerun()

                    status_options = ["OPEN", "IN_PROGRESS", "CLOSED"]
                    current_status = str(selected_case.get("status") or "OPEN").upper()
                    status_index = status_options.index(current_status) if current_status in status_options else 0
                    decision_options = ["PENDING", "CONFIRMED_FRAUD", "FALSE_POSITIVE", "SAR_FILED", "ACCOUNT_LOCKED"]
                    current_decision = str(selected_case.get("decision") or "PENDING").upper()
                    decision_index = decision_options.index(current_decision) if current_decision in decision_options else 0
                    u1, u2 = st.columns(2)
                    with u1:
                        new_status = st.selectbox("Case status", status_options, index=status_index)
                    with u2:
                        new_decision = st.selectbox("Final decision", decision_options, index=decision_index)
                    if st.button("Save case disposition", type="primary", use_container_width=True):
                        response = api.update_investigation(
                            selected_id,
                            {"status": new_status, "decision": new_decision},
                        )
                        if response:
                            st.success("Case disposition updated.")
                            st.rerun()
                else:
                    st.info("Viewer access is read-only. Contact the administrator for analyst permissions.")
            else:
                empty_state("Unable to load case details", "Refresh the page and choose another case file.", "!")
