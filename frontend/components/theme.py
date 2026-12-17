"""Simple VaultGuard-reference styling for the SentinelGuard workspace."""
from __future__ import annotations

import streamlit as st


def apply_theme() -> None:
    """Apply the light dashboard, charcoal navigation and restrained orange accent."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
        :root {
          --sg-bg:#F4F6F8;
          --sg-white:#FFFFFF;
          --sg-sidebar:#1D2632;
          --sg-orange:#F47B20;
          --sg-ink:#171D26;
          --sg-muted:#778190;
          --sg-border:#E5E9EF;
          --sg-green:#159B82;
          --sg-red:#D9534F;
          --sg-amber:#E3A03B;
        }
        html, body, [class*="css"] {
          font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
        }
        .stApp { background:var(--sg-bg); color:var(--sg-ink); }
        [data-testid="stHeader"] { background:transparent; }
        #MainMenu, footer { visibility:hidden; }
        .block-container { max-width:1550px; padding:1rem 2rem 2.5rem; }
        .sg-topbar {
          display:flex; align-items:center; justify-content:space-between;
          min-height:58px; padding:10px 18px; margin:0 0 20px;
          background:#fff; border:1px solid var(--sg-border); border-radius:12px;
        }
        .sg-brand { color:#18212C; font-size:20px; font-weight:750; letter-spacing:-.04em; }
        .sg-brand span { color:var(--sg-orange); }
        .sg-topbar-note { color:#7E8997; font-size:11px; font-weight:600; }
        [data-testid="stSidebar"] { background:var(--sg-sidebar); border:0; }
        [data-testid="stSidebar"] * { color:#E7ECF2 !important; }
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color:#AAB5C2 !important; }
        [data-testid="stSidebar"] hr { border-color:#394554; }
        [data-testid="stSidebar"] button {
          background:#303B49; color:#fff !important; border:1px solid #3C4857;
          border-radius:8px;
        }
        [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"] {
          color:#DCE3EC !important; border-radius:8px; margin:3px 7px;
          padding:9px 11px;
        }
        [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"]:hover { background:#303B49; }
        [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"][aria-current="page"] {
          background:#394656; border-left:3px solid var(--sg-orange);
        }
        h1,h2,h3,h4 { color:var(--sg-ink) !important; letter-spacing:-.025em; }
        h1 { font-size:28px !important; font-weight:700 !important; margin:0 0 4px; }
        h2 { font-size:20px !important; font-weight:650 !important; }
        h3 { font-size:16px !important; font-weight:650 !important; }
        p, label { color:#46515F; }
        [data-testid="stCaptionContainer"] { color:var(--sg-muted); }
        .sg-page-caption { color:#788392; font-size:13px; margin:0 0 20px; }
        [data-testid="stMetric"] {
          background:#fff; border:1px solid var(--sg-border); border-radius:10px;
          padding:13px 16px; box-shadow:none;
        }
        [data-testid="stMetricLabel"] { color:#737F8D !important; font-size:12px; }
        [data-testid="stMetricValue"] { color:#18212C !important; font-weight:700; font-size:23px; }
        [data-testid="stMetricDelta"] { font-size:11px; }
        [data-testid="stVerticalBlockBorderWrapper"] > div {
          background:#fff; border:1px solid var(--sg-border) !important;
          border-radius:11px !important; box-shadow:none !important;
        }
        div[data-testid="stForm"], div[data-testid="stExpander"] {
          background:#fff; border:1px solid var(--sg-border) !important; border-radius:10px !important;
        }
        .stButton > button, .stDownloadButton > button,
        [data-testid="stFormSubmitButton"] > button {
          min-height:2.45rem; border-radius:8px; font-weight:600;
          border:1px solid #DDE3EA; background:#fff; color:#26313E;
          box-shadow:none;
        }
        .stButton > button[kind="primary"],
        [data-testid="stFormSubmitButton"] > button[kind="primary"] {
          background:var(--sg-orange); border-color:var(--sg-orange); color:#fff;
        }
        .stButton > button[kind="primary"]:hover,
        [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
          background:#DC6C17; border-color:#DC6C17; color:#fff;
        }
        input, textarea, [data-baseweb="select"] > div {
          border-radius:7px !important; background:#fff !important;
          color:#202A36 !important; border-color:#DCE2E9 !important;
        }
        [data-testid="stDataFrame"], [data-testid="stTable"] {
          border:1px solid var(--sg-border); border-radius:9px; overflow:hidden; background:#fff;
        }
        [data-testid="stPlotlyChart"] { background:#fff; border-radius:8px; }
        [data-testid="stFileUploader"] section { background:#fff; border:1px dashed #C9D2DC; border-radius:9px; }
        [data-baseweb="tab-list"] { gap:8px; border-bottom:1px solid var(--sg-border); }
        [data-baseweb="tab"] { color:#657181; font-weight:600; }
        [aria-selected="true"][data-baseweb="tab"] { color:var(--sg-orange) !important; }
        hr { border-color:var(--sg-border); }
        @media(max-width:900px) {
          .block-container { padding:1rem 1rem 2rem; }
          .sg-topbar { padding:10px 13px; }
          h1 { font-size:24px !important; }
        }
        </style>
        <div class="sg-topbar">
          <div class="sg-brand">🛡 Sentinel<span>Guard</span></div>
          <div class="sg-topbar-note">BANKING FRAUD INTELLIGENCE</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
