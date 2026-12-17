"""Shared Minimal Professional theme for SentinelGuard Streamlit pages."""
from __future__ import annotations

import streamlit as st


def apply_theme() -> None:
    """Apply the consistent Minimal Professional banking dashboard theme."""
    st.markdown(
        """
        <style>
        :root {
            --sg-bg: #F5F7FA;
            --sg-surface: #FFFFFF;
            --sg-ink: #0C0B0C;
            --sg-muted: #667085;
            --sg-sidebar: #1C232D;
            --sg-orange: #F97316;
            --sg-teal: #14B8A6;
            --sg-red: #DC2626;
            --sg-border: #E6EAF0;
        }

        html, body, [class*="css"] {
            font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        }
        .stApp {
            background: var(--sg-bg);
            color: var(--sg-ink);
        }
        [data-testid="stHeader"] {
            background: rgba(245, 247, 250, .94);
        }
        [data-testid="stSidebar"] {
            background: var(--sg-sidebar);
            border-right: 1px solid #303945;
        }
        [data-testid="stSidebar"] * {
            color: #F3F4F6 !important;
        }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
            color: #AEB7C4 !important;
        }
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {
            color: #FFFFFF !important;
        }
        [data-testid="stSidebar"] button {
            border: 1px solid #3B4654;
            border-radius: 9px;
            background: #252E3A;
        }
        [data-testid="stSidebar"] button:hover {
            border-color: var(--sg-orange);
            color: #FFFFFF;
        }

        .block-container {
            max-width: 1480px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        h1, h2, h3, h4 {
            color: var(--sg-ink);
            letter-spacing: -.025em;
        }
        h1 { font-size: 2rem; font-weight: 750; }
        h2 { font-weight: 700; }
        h3, h4 { font-weight: 650; }
        p, label, [data-testid="stMarkdownContainer"] {
            color: #344054;
        }
        [data-testid="stCaptionContainer"] {
            color: var(--sg-muted);
        }

        [data-testid="stMetric"] {
            background: var(--sg-surface);
            border: 1px solid var(--sg-border);
            border-radius: 13px;
            padding: 17px 18px;
            box-shadow: 0 2px 8px rgba(16, 24, 40, .035);
        }
        [data-testid="stMetricLabel"] {
            color: var(--sg-muted);
            font-size: .82rem;
            font-weight: 600;
        }
        [data-testid="stMetricValue"] {
            color: var(--sg-ink);
            font-weight: 750;
        }
        [data-testid="stMetricDelta"] svg {
            color: var(--sg-teal);
        }

        [data-testid="stVerticalBlockBorderWrapper"] > div,
        div[data-testid="stForm"],
        div[data-testid="stExpander"] {
            border-color: var(--sg-border) !important;
            border-radius: 13px !important;
            background: var(--sg-surface);
        }
        .stButton > button,
        .stDownloadButton > button,
        [data-testid="stFormSubmitButton"] > button {
            min-height: 2.55rem;
            border-radius: 9px;
            font-weight: 650;
            border-color: #D0D5DD;
            transition: background .15s ease, border-color .15s ease, transform .15s ease;
        }
        .stButton > button[kind="primary"],
        [data-testid="stFormSubmitButton"] > button[kind="primary"] {
            background: var(--sg-orange);
            border-color: var(--sg-orange);
            color: #FFFFFF;
        }
        .stButton > button[kind="primary"]:hover,
        [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
            background: #EA580C;
            border-color: #EA580C;
            color: #FFFFFF;
        }
        .stButton > button:hover,
        .stDownloadButton > button:hover {
            border-color: var(--sg-orange);
            color: #C2410C;
        }
        [data-testid="stDataFrame"],
        [data-testid="stTable"] {
            border: 1px solid var(--sg-border);
            border-radius: 11px;
            overflow: hidden;
        }
        input, textarea, [data-baseweb="select"] > div {
            border-radius: 8px !important;
        }
        input:focus, textarea:focus {
            border-color: var(--sg-orange) !important;
            box-shadow: 0 0 0 1px var(--sg-orange) !important;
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
