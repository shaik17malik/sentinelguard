"""Global styling for the SentinelGuard banking fraud intelligence workspace."""
from __future__ import annotations

import streamlit as st


def apply_theme() -> None:
    """Apply the shared light dashboard, charcoal navigation and orange accent."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
        :root {
          --sg-bg:#F4F6FA; --sg-surface:#FFFFFF; --sg-sidebar:#1B2430;
          --sg-orange:#F47B20; --sg-orange-dark:#D96512; --sg-ink:#151B25;
          --sg-muted:#778191; --sg-border:#E6EAF0; --sg-green:#159B82;
          --sg-red:#D9534F; --sg-amber:#E5A13A; --sg-blue:#4076B8;
        }
        html,body,[class*="css"] { font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif; }
        .stApp { background:var(--sg-bg); color:var(--sg-ink); }
        [data-testid="stHeader"] { background:rgba(244,246,250,.96); }
        [data-testid="stToolbar"] { right:1rem; }
        #MainMenu,footer { visibility:hidden; }
        .block-container { max-width:1600px; padding:1rem 2rem 2.7rem; }
        .sg-topbar {
          background:#fff; border:1px solid var(--sg-border); border-radius:13px;
          padding:13px 19px; margin:0 0 22px; display:flex; align-items:center;
          justify-content:space-between; gap:12px; flex-wrap:wrap;
          box-shadow:0 3px 14px rgba(22,34,51,.035);
        }
        .sg-brand { color:#17202D; font-size:20px; font-weight:800; letter-spacing:-.045em; }
        .sg-brand span { color:var(--sg-orange); }
        .sg-topmeta { display:flex; align-items:center; gap:9px; color:#778191; font-size:11px; font-weight:700; letter-spacing:.075em; }
        .sg-topdot { width:7px; height:7px; display:inline-block; background:#159B82; border-radius:50%; box-shadow:0 0 0 4px #E7F6F2; }
        .sg-page-heading { display:flex; justify-content:space-between; align-items:flex-start; gap:18px; margin:3px 0 23px; }
        .sg-page-heading h1 { margin:3px 0 4px; color:var(--sg-ink); font-size:30px; line-height:1.16; font-weight:750; letter-spacing:-.04em; }
        .sg-page-heading p { margin:0; color:#778191; font-size:13px; line-height:1.6; }
        .sg-eyebrow,.sg-section-kicker { color:#A5AFBC; font-size:10px; font-weight:800; letter-spacing:.14em; text-transform:uppercase; }
        .sg-live-badge { display:inline-flex; align-items:center; gap:8px; white-space:nowrap; background:#fff; color:#5D6877; border:1px solid var(--sg-border); border-radius:8px; padding:9px 12px; font-size:11px; font-weight:700; }
        .sg-live-badge span { width:7px; height:7px; border-radius:50%; background:var(--sg-green); }
        .sg-section-heading { margin:4px 0 13px; }
        .sg-section-heading h3 { font-size:16px; margin:2px 0 3px; color:#17202D; letter-spacing:-.025em; }
        .sg-section-heading p { font-size:12px; margin:0; color:#8993A1; }
        .sg-status { display:inline-flex; align-items:center; border-radius:30px; padding:4px 9px; font-size:10px; line-height:1.3; font-weight:750; white-space:nowrap; }
        .sg-status-neutral { background:#F0F2F5; color:#657181; }
        .sg-status-success { background:#E8F6F1; color:#12836D; }
        .sg-status-warning { background:#FFF4E6; color:#B96A1A; }
        .sg-status-danger { background:#FCEDEC; color:#C44B46; }
        .sg-status-info { background:#EAF1FB; color:#3D6FAF; }
        .sg-empty { text-align:center; background:#fff; border:1px dashed #D9E0E8; border-radius:13px; padding:34px 20px; }
        .sg-empty-icon { width:42px; height:42px; border-radius:12px; background:#FFF2E8; color:var(--sg-orange); display:inline-flex; align-items:center; justify-content:center; font-size:20px; margin-bottom:10px; }
        .sg-empty-title { color:#263243; font-size:14px; font-weight:700; margin-bottom:4px; }
        .sg-empty-copy { color:#8792A0; font-size:12px; }
        [data-testid="stSidebar"] { background:var(--sg-sidebar); border-right:0; }
        [data-testid="stSidebar"] * { color:#E9EDF3 !important; }
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color:#AEB8C5 !important; }
        [data-testid="stSidebar"] hr { border-color:#354252; }
        [data-testid="stSidebar"] button { background:#303B49; border:1px solid #3C4858; border-radius:9px; }
        [data-testid="stSidebar"] button:hover { border-color:var(--sg-orange); background:#394657; }
        [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"] { border-radius:9px; margin:3px 7px; padding:9px 11px; color:#DCE3EC !important; }
        [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"]:hover { background:#303B49; }
        [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"][aria-current="page"] { background:#394555; border-left:3px solid var(--sg-orange); }
        [data-testid="stSidebar"] [data-testid="stSidebarNavSeparator"] { border-color:#354252; }
        h1,h2,h3,h4 { color:var(--sg-ink) !important; letter-spacing:-.025em; font-weight:700 !important; }
        h1 { font-size:1.9rem; } h2 { font-size:1.35rem; } h3 { font-size:1.08rem; }
        p,label,[data-testid="stMarkdownContainer"] { color:#394352; }
        [data-testid="stCaptionContainer"] { color:var(--sg-muted); }
        [data-testid="stMetric"] { background:#fff; border:1px solid var(--sg-border); border-radius:13px; padding:15px 17px; box-shadow:0 3px 14px rgba(22,34,51,.04); min-height:105px; }
        [data-testid="stMetricLabel"] { color:#778191 !important; font-size:.77rem; font-weight:650; }
        [data-testid="stMetricValue"] { color:#17202D !important; font-weight:760; font-size:1.55rem; }
        [data-testid="stMetricDelta"] { font-size:.73rem; }
        [data-testid="stVerticalBlockBorderWrapper"] > div,div[data-testid="stForm"],div[data-testid="stExpander"] { background:#fff; border:1px solid var(--sg-border) !important; border-radius:13px !important; }
        .stButton > button,.stDownloadButton > button,[data-testid="stFormSubmitButton"] > button { min-height:2.48rem; border-radius:8px; font-weight:650; border:1px solid #E0E5EC; background:#fff; color:#273244; transition:all .15s ease; }
        .stButton > button[kind="primary"],[data-testid="stFormSubmitButton"] > button[kind="primary"] { background:var(--sg-orange); border-color:var(--sg-orange); color:#fff; }
        .stButton > button[kind="primary"]:hover,[data-testid="stFormSubmitButton"] > button[kind="primary"]:hover { background:var(--sg-orange-dark); border-color:var(--sg-orange-dark); color:#fff; }
        .stButton > button:hover,.stDownloadButton > button:hover { border-color:var(--sg-orange); color:var(--sg-orange-dark); }
        input,textarea,[data-baseweb="select"] > div { border-radius:8px !important; background:#fff !important; color:#17202D !important; border-color:#DCE2EA !important; }
        [data-testid="stDataFrame"],[data-testid="stTable"] { border:1px solid var(--sg-border); border-radius:11px; overflow:hidden; background:#fff; }
        [data-testid="stAlert"] { border-radius:10px; border:1px solid var(--sg-border); }
        hr { border-color:var(--sg-border); }
        [data-testid="stPlotlyChart"] { background:#fff; border:1px solid var(--sg-border); border-radius:13px; padding:8px; }
        [data-testid="stFileUploader"] section { background:#fff; border:1px dashed #CDD6E0; border-radius:12px; }
        [data-baseweb="tab-list"] { gap:8px; border-bottom:1px solid var(--sg-border); }
        [data-baseweb="tab"] { color:#6C7786; font-weight:650; }
        [aria-selected="true"][data-baseweb="tab"] { color:var(--sg-orange) !important; }
        @media(max-width:900px) {
          .block-container { padding:1rem 1rem 2rem; }
          .sg-page-heading { flex-direction:column; }
          .sg-page-heading h1 { font-size:25px !important; }
          .sg-topbar { padding:11px 13px; }
          .sg-topmeta { font-size:9px; }
        }
        @media(max-width:600px) {
          .sg-brand { font-size:18px; }
          [data-testid="stMetric"] { padding:12px; min-height:90px; }
          [data-testid="stMetricValue"] { font-size:1.25rem; }
        }
        </style>
        <div class="sg-topbar">
          <div class="sg-brand">🛡️ Sentinel<span>Guard</span></div>
          <div class="sg-topmeta"><span class="sg-topdot"></span> BANKING FRAUD INTELLIGENCE <span>·</span> SECURE WORKSPACE</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
