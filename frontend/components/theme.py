"""Shared Enterprise Banking Fraud Intelligence theme for SentinelGuard."""
from __future__ import annotations

import streamlit as st


def apply_theme() -> None:
    """Apply a consistent, responsive enterprise banking-security theme."""
    st.markdown(
        """
        <style>
        :root {
            --sg-bg: #0B1120;
            --sg-panel: #111C30;
            --sg-card: #17243A;
            --sg-sidebar: #080E1A;
            --sg-blue: #3B82F6;
            --sg-teal: #14B8A6;
            --sg-green: #22C55E;
            --sg-amber: #F59E0B;
            --sg-red: #EF4444;
            --sg-text: #E8EEF8;
            --sg-muted: #9AAAC0;
            --sg-border: #263750;
        }

        html, body, [class*="css"] {
            font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }
        .stApp {
            background: var(--sg-bg);
            color: var(--sg-text);
        }
        [data-testid="stHeader"] {
            background: rgba(11, 17, 32, .94);
        }
        [data-testid="stSidebar"] {
            background: var(--sg-sidebar);
            border-right: 1px solid var(--sg-border);
        }
        [data-testid="stSidebar"] * {
            color: #E8EEF8 !important;
        }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
            color: #9AAAC0 !important;
        }
        [data-testid="stSidebar"] button {
            background: #111C30;
            border: 1px solid #263750;
            border-radius: 9px;
        }
        [data-testid="stSidebar"] button:hover {
            border-color: var(--sg-blue);
        }

        .block-container {
            max-width: 1480px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        h1, h2, h3, h4 {
            color: #F3F6FC !important;
            letter-spacing: -.025em;
        }
        h1 { font-size: 2rem; font-weight: 760; }
        h2, h3, h4 { font-weight: 680; }
        p, label, [data-testid="stMarkdownContainer"] {
            color: #D4DEEC;
        }
        [data-testid="stCaptionContainer"] {
            color: var(--sg-muted);
        }

        [data-testid="stMetric"] {
            background: linear-gradient(145deg, #17243A, #121E32);
            border: 1px solid var(--sg-border);
            border-radius: 14px;
            padding: 17px 18px;
            box-shadow: 0 5px 18px rgba(0, 0, 0, .16);
        }
        [data-testid="stMetricLabel"] {
            color: #9AAAC0 !important;
            font-size: .82rem;
            font-weight: 600;
        }
        [data-testid="stMetricValue"] {
            color: #F3F6FC !important;
            font-weight: 760;
        }

        [data-testid="stVerticalBlockBorderWrapper"] > div,
        div[data-testid="stForm"],
        div[data-testid="stExpander"] {
            background: var(--sg-panel);
            border-color: var(--sg-border) !important;
            border-radius: 13px !important;
        }
        .stButton > button,
        .stDownloadButton > button,
        [data-testid="stFormSubmitButton"] > button {
            min-height: 2.55rem;
            border-radius: 9px;
            font-weight: 650;
            border: 1px solid #344B6B;
            background: #17243A;
            color: #E8EEF8;
            transition: all .15s ease;
        }
        .stButton > button[kind="primary"],
        [data-testid="stFormSubmitButton"] > button[kind="primary"] {
            background: var(--sg-blue);
            border-color: var(--sg-blue);
            color: #FFFFFF;
        }
        .stButton > button[kind="primary"]:hover,
        [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
            background: #2563EB;
            border-color: #2563EB;
            color: #FFFFFF;
        }
        .stButton > button:hover,
        .stDownloadButton > button:hover {
            border-color: var(--sg-blue);
            color: #FFFFFF;
        }
        [data-testid="stDataFrame"],
        [data-testid="stTable"] {
            border: 1px solid var(--sg-border);
            border-radius: 11px;
            overflow: hidden;
        }
        input, textarea, [data-baseweb="select"] > div {
            border-radius: 8px !important;
            background-color: #111C30 !important;
            color: #E8EEF8 !important;
        }
        [data-testid="stAlert"] {
            border-radius: 10px;
        }
        hr { border-color: var(--sg-border); }

        @media (max-width: 768px) {
            .block-container { padding: 1.1rem 1rem 2rem; }
            h1 { font-size: 1.55rem !important; }
            [data-testid="stMetric"] { padding: 12px; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
