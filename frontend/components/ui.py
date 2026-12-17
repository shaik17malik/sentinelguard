"""Reusable UI primitives for the SentinelGuard analyst workspace."""
from __future__ import annotations

import html
from typing import Iterable, Mapping, Optional

import plotly.graph_objects as go
import streamlit as st


def page_header(title: str, description: str, eyebrow: str = "RISK INTELLIGENCE", badge: str = "LIVE WORKSPACE") -> None:
    title_safe = html.escape(title)
    desc_safe = html.escape(description)
    eyebrow_safe = html.escape(eyebrow)
    badge_safe = html.escape(badge)
    st.markdown(
        f"""
        <div class="sg-page-heading">
          <div>
            <div class="sg-eyebrow">{eyebrow_safe}</div>
            <h1>{title_safe}</h1>
            <p>{desc_safe}</p>
          </div>
          <div class="sg-live-badge"><span></span>{badge_safe}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_header(title: str, caption: Optional[str] = None, kicker: Optional[str] = None) -> None:
    kicker_html = f'<div class="sg-section-kicker">{html.escape(kicker)}</div>' if kicker else ""
    caption_html = f'<p>{html.escape(caption)}</p>' if caption else ""
    st.markdown(
        f'<div class="sg-section-heading">{kicker_html}<h3>{html.escape(title)}</h3>{caption_html}</div>',
        unsafe_allow_html=True,
    )


def metric_grid(items: Iterable[Mapping], columns: int = 4) -> None:
    items = list(items)
    if not items:
        return
    cols = st.columns(min(columns, len(items)))
    for col, item in zip(cols, items):
        with col:
            st.metric(
                label=str(item.get("label", "")),
                value=str(item.get("value", "—")),
                delta=item.get("delta"),
                help=item.get("help"),
            )


def empty_state(title: str, description: str, icon: str = "◈") -> None:
    st.markdown(
        f"""
        <div class="sg-empty">
          <div class="sg-empty-icon">{html.escape(icon)}</div>
          <div class="sg-empty-title">{html.escape(title)}</div>
          <div class="sg-empty-copy">{html.escape(description)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_figure(fig: go.Figure, height: int = 320) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=18, r=18, t=42, b=18),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, sans-serif", color="#526071", size=12),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hoverlabel=dict(bgcolor="#17202D", font_color="#FFFFFF"),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EEF1F5", zeroline=False, linecolor="#E4E9F0")
    fig.update_yaxes(showgrid=True, gridcolor="#EEF1F5", zeroline=False, linecolor="#E4E9F0")
    return fig


def badge_html(label: str, kind: str = "neutral") -> str:
    safe = html.escape(label)
    safe_kind = kind if kind in {"neutral", "success", "warning", "danger", "info"} else "neutral"
    return f'<span class="sg-status sg-status-{safe_kind}">{safe}</span>'
