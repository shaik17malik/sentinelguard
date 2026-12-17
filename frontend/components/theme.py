"""Shared visual theme for SentinelGuard Streamlit pages."""
from __future__ import annotations

import streamlit as st


def apply_theme() -> None:
    """Apply a consistent, responsive banking-security dashboard theme."""
    st.markdown(
        """
        <style>
        :root {
            --sg-bg: #f4f7fb;
            --sg-ink: #14243a;
            --sg-muted: #65758b;
            --sg-blue: #2563eb;
            --sg-border: #e4eaf2;
        }
        .stApp { background: linear-gradient(180deg, #f7f9fd 0%, #f2f6fb 100%); color: var(--sg-ink); }
        [data-testid="stHeader"] { background: rgba(247,249,253,.88); }
        [data-testid="stSidebar"] { background: #101d33; border-right: 1px solid #20324d; }
        [data-testid="stSidebar"] * { color: #e8eef8 !important; }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #b8c7dc !important; }
        [data-testid="stSidebar"] button { border: 1px solid #344761; border-radius: 10px; }
        .block-container { max-width: 1440px; padding-top: 2rem; padding-bottom: 3rem; }
        h1, h2, h3 { color: #14243a; letter-spacing: -.025em; }
        h1 { font-weight: 800; }
        [data-testid="stMetric"] {
            background: #ffffff; border: 1px solid var(--sg-border);
            padding: 16px 18px; border-radius: 15px;
            box-shadow: 0 5px 18px rgba(26, 48, 78, .045);
        }
        [data-testid="stMetricLabel"] { color: #65758b; font-weight: 600; }
        [data-testid="stMetricValue"] { color: #14243a; font-weight: 800; }
        [data-testid="stVerticalBlockBorderWrapper"] > div {
            border-color: var(--sg-border) !important; border-radius: 14px !important;
        }
        div[data-testid="stForm"], div[data-testid="stExpander"] {
            border-color: var(--sg-border); border-radius: 14px;
        }
        .stButton > button, .stDownloadButton > button, [data-testid="stFormSubmitButton"] > button {
            border-radius: 10px; font-weight: 650; min-height: 2.65rem;
            transition: all .15s ease;
        }
        .stButton > button[kind="primary"], [data-testid="stFormSubmitButton"] > button[kind="primary"] {
            background: #2563eb; border-color: #2563eb; color: #fff;
        }
        .stButton > button:hover, .stDownloadButton > button:hover { border-color: #2563eb; color: #1d4ed8; }
        [data-testid="stDataFrame"], [data-testid="stTable"] {
            border: 1px solid var(--sg-border); border-radius: 12px; overflow: hidden;
        }
        input, textarea, [data-baseweb="select"] > div { border-radius: 9px !important; }
        hr { border-color: #e4eaf2; }
        @media (max-width: 768px) {
            .block-container { padding: 1rem 1rem 2rem; }
            h1 { font-size: 1.7rem !important; }
            [data-testid="stMetric"] { padding: 12px; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
