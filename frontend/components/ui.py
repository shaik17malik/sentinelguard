"""Small shared helpers for consistent, uncluttered Streamlit pages."""
from __future__ import annotations

from typing import Iterable, Mapping, Optional

import plotly.graph_objects as go
import streamlit as st


def page_header(title: str, description: str = "", eyebrow: str = "", badge: str = "") -> None:
    st.title(title)
    if description:
        st.markdown(f'<p class="sg-page-caption">{description}</p>', unsafe_allow_html=True)


def section_header(title: str, caption: Optional[str] = None, kicker: Optional[str] = None) -> None:
    st.subheader(title)
    if caption:
        st.caption(caption)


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


def empty_state(title: str, description: str, icon: str = "") -> None:
    st.info(f"**{title}**  \n{description}")


def style_figure(fig: go.Figure, height: int = 320) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=12, r=12, t=28, b=12),
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, sans-serif", color="#596575", size=11),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EDF0F3", zeroline=False, linecolor="#E2E7ED")
    fig.update_yaxes(showgrid=True, gridcolor="#EDF0F3", zeroline=False, linecolor="#E2E7ED")
    return fig
