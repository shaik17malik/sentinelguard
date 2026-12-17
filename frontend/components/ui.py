"""Shared components for the SentinelGuard operations console."""
from __future__ import annotations

from html import escape
from typing import Iterable, Mapping, Optional

import plotly.graph_objects as go
import streamlit as st


def page_header(
    title: str,
    description: str = "",
    eyebrow: str = "FRAUD OPERATIONS",
    badge: str = "",
) -> None:
    badge_html = ""
    if badge:
        badge_html = (
            '<span class="sg-page-badge"><span class="sg-secure-dot"></span>'
            f"{escape(badge)}</span>"
        )
    description_html = f'<p class="sg-page-caption">{escape(description)}</p>' if description else ""
    st.markdown(
        f'<div class="sg-page-head"><div><div class="sg-eyebrow">{escape(eyebrow)}</div>'
        f'<div class="sg-title-row"><h1>{escape(title)}</h1>{badge_html}</div>'
        f"{description_html}</div></div>",
        unsafe_allow_html=True,
    )


def section_header(title: str, caption: Optional[str] = None, kicker: Optional[str] = None) -> None:
    if kicker:
        st.markdown(f'<div class="sg-eyebrow">{escape(kicker)}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sg-section-title">{escape(title)}</div>', unsafe_allow_html=True)
    if caption:
        st.markdown(f'<div class="sg-section-caption">{escape(caption)}</div>', unsafe_allow_html=True)


def metric_grid(items: Iterable[Mapping], columns: int = 4) -> None:
    rows = list(items)
    if not rows:
        return
    cols = st.columns(min(columns, len(rows)))
    for col, item in zip(cols, rows):
        with col:
            st.metric(
                label=str(item.get("label", "")),
                value=str(item.get("value", "—")),
                delta=item.get("delta"),
                help=item.get("help"),
            )


def empty_state(title: str, description: str) -> None:
    st.markdown(
        '<div class="sg-empty-state"><div class="sg-empty-title">'
        f"{escape(title)}</div><div class='sg-empty-copy'>{escape(description)}</div></div>",
        unsafe_allow_html=True,
    )


def style_figure(fig: go.Figure, height: int = 320) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=10, r=12, t=24, b=12),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="DM Sans, sans-serif", color="#667383", size=11),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02,
            xanchor="right", x=1, font=dict(size=10),
        ),
        hovermode="x unified",
    )
    fig.update_xaxes(
        showgrid=True, gridcolor="#EDF0F3", zeroline=False,
        linecolor="#E2E7ED", tickfont=dict(size=10),
    )
    fig.update_yaxes(
        showgrid=True, gridcolor="#EDF0F3", zeroline=False,
        linecolor="#E2E7ED", tickfont=dict(size=10),
    )
    return fig


def render_sidebar() -> None:
    """Show the signed-in account panel and a consistent sign-out action."""
    user = st.session_state.get("user") or {}
    name = user.get("full_name") or "Workspace user"
    email = user.get("email") or ""
    role = str(user.get("role") or "analyst").replace("_", " ").title()
    st.sidebar.markdown(
        '<div class="sg-sidebar-account"><div class="sg-sidebar-label">SIGNED IN AS</div>'
        f'<div class="sg-sidebar-name">{escape(name)}</div>'
        f'<div class="sg-sidebar-email">{escape(email)}</div></div>',
        unsafe_allow_html=True,
    )
    st.sidebar.caption(f"{role} access")
    if st.sidebar.button("Sign out", key="sg_sign_out", use_container_width=True):
        st.session_state.pop("token", None)
        st.session_state.pop("user", None)
        st.switch_page("app.py")
