"""Shared light banking fraud intelligence theme inspired by the supplied reference."""
from __future__ import annotations

import streamlit as st


def apply_theme() -> None:
    """Apply consistent VaultGuard-inspired styling and a shared product header."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        :root {
          --sg-bg:#F4F6FA; --sg-surface:#FFFFFF; --sg-sidebar:#1B2430;
          --sg-orange:#F47B20; --sg-orange-dark:#DB6812; --sg-ink:#151B25;
          --sg-muted:#778191; --sg-border:#E6EAF0; --sg-green:#159B82;
          --sg-red:#D9534F; --sg-amber:#E5A13A;
        }
        html, body, [class*="css"] { font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif; }
        .stApp { background:var(--sg-bg); color:var(--sg-ink); }
        [data-testid="stHeader"] { background:rgba(244,246,250,.96); }
        .block-container { max-width:1600px; padding:1.05rem 2rem 2.6rem; }
        .sg-topbar {
          background:#fff; border:1px solid var(--sg-border); border-radius:13px;
          padding:12px 18px; margin:0 0 22px; display:flex; align-items:center;
          justify-content:space-between; gap:12px; flex-wrap:wrap;
          box-shadow:0 2px 9px rgba(22,34,51,.025);
        }
        .sg-brand { color:#17202D; font-size:19px; font-weight:800; letter-spacing:-.04em; }
        .sg-brand span { color:var(--sg-orange); }
        .sg-topmeta { color:#778191; font-size:11px; font-weight:700; letter-spacing:.09em; }
        [data-testid="stSidebar"] { background:var(--sg-sidebar); border-right:0; }
        [data-testid="stSidebar"] * { color:#E9EDF3 !important; }
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color:#AEB8C5 !important; }
        [data-testid="stSidebar"] button { background:#303B49; border:1px solid #3C4858; border-radius:9px; }
        [data-testid="stSidebar"] button:hover { border-color:var(--sg-orange); background:#394657; }
        [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"] {
          border-radius:9px; margin:3px 7px; padding:9px 11px; color:#DCE3EC !important;
        }
        [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"]:hover { background:#303B49; }
        [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"][aria-current="page"] {
          background:#394555; border-left:3px solid var(--sg-orange);
        }
        h1,h2,h3,h4 { color:var(--sg-ink) !important; letter-spacing:-.025em; font-weight:700 !important; }
        h1 { font-size:1.9rem; } h2 { font-size:1.35rem; } h3 { font-size:1.08rem; }
        p, label, [data-testid="stMarkdownContainer"] { color:#394352; }
        [data-testid="stCaptionContainer"] { color:var(--sg-muted); }
        [data-testid="stMetric"] { background:#fff; border:1px solid var(--sg-border); border-radius:14px; padding:17px 18px; box-shadow:0 3px 14px rgba(22,34,51,.045); }
        [data-testid="stMetricLabel"] { color:#697586 !important; font-size:.82rem; font-weight:600; }
        [data-testid="stMetricValue"] { color:#17202D !important; font-weight:750; }
        [data-testid="stVerticalBlockBorderWrapper"] > div, div[data-testid="stForm"], div[data-testid="stExpander"] {
          background:#fff; border:1px solid var(--sg-border) !important; border-radius:13px !important;
        }
        .stButton > button,.stDownloadButton > button,[data-testid="stFormSubmitButton"] > button {
          min-height:2.55rem; border-radius:9px; font-weight:650; border:1px solid #E0E5EC;
          background:#fff; color:#273244; transition:all .15s ease;
        }
        .stButton > button[kind="primary"],[data-testid="stFormSubmitButton"] > button[kind="primary"] {
          background:var(--sg-orange); border-color:var(--sg-orange); color:#fff;
        }
        .stButton > button[kind="primary"]:hover,[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
          background:var(--sg-orange-dark); border-color:var(--sg-orange-dark); color:#fff;
        }
        .stButton > button:hover,.stDownloadButton > button:hover { border-color:var(--sg-orange); color:var(--sg-orange-dark); }
        input,textarea,[data-baseweb="select"] > div {
          border-radius:8px !important; background:#fff !important; color:#17202D !important; border-color:#DCE2EA !important;
        }
        [data-testid="stDataFrame"],[data-testid="stTable"] { border:1px solid var(--sg-border); border-radius:11px; overflow:hidden; background:#fff; }
        [data-testid="stAlert"] { border-radius:10px; }
        hr { border-color:var(--sg-border); }
        [data-testid="stPlotlyChart"] { background:#fff; border:1px solid var(--sg-border); border-radius:13px; padding:8px; }
        @media(max-width:900px) {
          .block-container { padding:1rem 1rem 2rem; }
          h1 { font-size:1.55rem !important; }
          .sg-topbar { padding:11px 13px; }
          .sg-topmeta { font-size:10px; }
        }
        </style>
        <div class="sg-topbar">
          <div class="sg-brand">🛡️ Sentinel<span>Guard</span></div>
          <div class="sg-topmeta">BANKING FRAUD INTELLIGENCE&nbsp;&nbsp; · &nbsp;&nbsp;SECURE WORKSPACE</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
