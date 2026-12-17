"""SentinelGuard visual system: clean banking operations workspace."""
from __future__ import annotations

import streamlit as st


def apply_theme() -> None:
    """Apply a consistent, responsive operations-console theme."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
        :root {
          --sg-bg: #F3F5F8;
          --sg-paper: #FFFFFF;
          --sg-ink: #17212D;
          --sg-muted: #768292;
          --sg-border: #E4E9EF;
          --sg-sidebar: #172331;
          --sg-sidebar-soft: #223244;
          --sg-orange: #F47A1F;
          --sg-orange-soft: #FFF1E6;
          --sg-green: #149879;
          --sg-red: #D94E52;
          --sg-amber: #D99A32;
        }
        html, body, [class*="css"] {
          font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
          color: var(--sg-ink);
        }
        .stApp { background: var(--sg-bg); }
        [data-testid="stHeader"] { background: transparent; height: 2.5rem; }
        #MainMenu, footer { visibility: hidden; }
        .block-container {
          max-width: 1580px;
          padding: .75rem 2rem 3rem;
        }
        .sg-topbar {
          display:flex; align-items:center; justify-content:space-between;
          background:#fff; border:1px solid var(--sg-border);
          border-radius:13px; padding:11px 18px; min-height:62px;
          margin:0 0 26px; box-shadow:0 2px 8px rgba(23,35,49,.025);
        }
        .sg-topbar-brand { display:flex; align-items:center; gap:11px; }
        .sg-logo-mark {
          display:grid; place-items:center; width:35px; height:35px;
          color:#fff; background:var(--sg-sidebar); border-radius:10px;
        }
        .sg-logo-mark svg { width:21px; height:21px; }
        .sg-brand-name {
          color:#172331; font:800 19px 'Manrope',sans-serif;
          letter-spacing:-.7px; line-height:1;
        }
        .sg-brand-name span { color:var(--sg-orange); }
        .sg-brand-sub {
          color:#8A95A3; font-size:9px; font-weight:700;
          letter-spacing:1.35px; margin-top:4px;
        }
        .sg-topbar-right {
          display:flex; align-items:center; gap:9px;
          color:#697585; font-size:11px; font-weight:700; letter-spacing:.45px;
        }
        .sg-secure-pill {
          display:flex; align-items:center; gap:7px;
          padding:7px 10px; border:1px solid #E8ECEF;
          border-radius:7px; background:#FAFBFC;
        }
        .sg-secure-dot { width:7px; height:7px; border-radius:50%; background:var(--sg-green); }
        [data-testid="stSidebar"] {
          background:var(--sg-sidebar); border-right:0;
        }
        [data-testid="stSidebar"] * { color:#E8EDF3; }
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color:#AAB6C3 !important; }
        [data-testid="stSidebar"] hr { border-color:#354454; margin:12px 0; }
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] { padding-top:8px; }
        [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"] {
          border-radius:8px; margin:3px 8px; padding:9px 11px;
          color:#D5DEE8 !important; font-size:13px; font-weight:600;
          transition:background .15s ease;
        }
        [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"]:hover {
          background:#263749; color:#fff !important;
        }
        [data-testid="stSidebar"] a[data-testid="stSidebarNavLink"][aria-current="page"] {
          background:#2C3C4E; border-left:3px solid var(--sg-orange);
          color:#fff !important;
        }
        .sg-sidebar-account {
          background:#223244; border:1px solid #35485B; border-radius:10px;
          padding:13px; margin:5px 5px 12px;
        }
        .sg-sidebar-label { color:#92A2B3; font-size:9px; font-weight:700; letter-spacing:1.1px; }
        .sg-sidebar-name { color:#fff; font-size:13px; font-weight:700; margin-top:6px; }
        .sg-sidebar-email { color:#AAB7C5; font-size:10px; margin-top:2px; overflow-wrap:anywhere; }
        h1,h2,h3,h4 {
          color:var(--sg-ink) !important;
          font-family:'Manrope','DM Sans',sans-serif;
          letter-spacing:-.55px;
        }
        h1 { font-size:28px !important; font-weight:800 !important; margin:0 !important; }
        h2 { font-size:20px !important; font-weight:750 !important; }
        h3 { font-size:16px !important; font-weight:750 !important; }
        p, label { color:#465363; }
        [data-testid="stCaptionContainer"] { color:var(--sg-muted); }
        .sg-page-head {
          display:flex; align-items:flex-start; justify-content:space-between;
          gap:16px; margin:2px 0 22px;
        }
        .sg-eyebrow {
          color:#8994A2; font-size:10px; font-weight:800;
          letter-spacing:1.45px; margin-bottom:7px;
        }
        .sg-title-row { display:flex; align-items:center; flex-wrap:wrap; gap:12px; }
        .sg-page-caption { color:#788594; font-size:13px; margin:6px 0 0; }
        .sg-page-badge {
          display:inline-flex; align-items:center; gap:7px;
          color:#687687; background:#fff; border:1px solid var(--sg-border);
          border-radius:99px; padding:6px 10px; font-size:10px;
          font-weight:800; letter-spacing:.55px;
        }
        .sg-page-badge .sg-secure-dot { width:6px; height:6px; }
        .sg-section-title {
          color:#202C39; font:750 15px 'Manrope',sans-serif;
          letter-spacing:-.25px; margin:0 0 4px;
        }
        .sg-section-caption { color:#8A95A3; font-size:11px; margin:0 0 13px; }
        [data-testid="stMetric"] {
          background:#fff; border:1px solid var(--sg-border); border-radius:11px;
          padding:14px 16px; box-shadow:0 2px 6px rgba(23,35,49,.025);
          min-height:102px;
        }
        [data-testid="stMetricLabel"] { color:#7B8795 !important; font-size:11px; font-weight:700; }
        [data-testid="stMetricValue"] {
          color:#172331 !important; font:800 24px 'Manrope',sans-serif;
          letter-spacing:-.5px;
        }
        [data-testid="stMetricDelta"] { font-size:10px; }
        [data-testid="stVerticalBlockBorderWrapper"] > div {
          background:#fff; border:1px solid var(--sg-border) !important;
          border-radius:12px !important; box-shadow:0 2px 7px rgba(23,35,49,.025) !important;
        }
        div[data-testid="stForm"], div[data-testid="stExpander"] {
          background:#fff; border:1px solid var(--sg-border) !important;
          border-radius:11px !important;
        }
        .stButton > button, .stDownloadButton > button,
        [data-testid="stFormSubmitButton"] > button {
          border-radius:8px; min-height:2.45rem; padding:0 14px;
          border:1px solid #DCE3EA; background:#fff; color:#273544;
          font-size:12px; font-weight:700; box-shadow:none;
        }
        .stButton > button[kind="primary"],
        [data-testid="stFormSubmitButton"] > button[kind="primary"] {
          color:#fff; background:var(--sg-orange); border-color:var(--sg-orange);
        }
        .stButton > button[kind="primary"]:hover,
        [data-testid="stFormSubmitButton"] > button[kind="primary"]:hover {
          color:#fff; background:#DF6A16; border-color:#DF6A16;
        }
        input, textarea, [data-baseweb="select"] > div {
          background:#fff !important; color:#253242 !important;
          border-color:#DCE3EA !important; border-radius:7px !important;
        }
        input:focus, textarea:focus { border-color:#F4A46A !important; box-shadow:0 0 0 1px #F4A46A !important; }
        [data-testid="stDataFrame"], [data-testid="stTable"] {
          border:1px solid var(--sg-border); border-radius:9px;
          overflow:hidden; background:#fff;
        }
        [data-testid="stPlotlyChart"] { background:#fff; border-radius:8px; }
        [data-testid="stFileUploader"] section {
          background:#fff; border:1px dashed #C8D2DD; border-radius:9px;
        }
        [data-baseweb="tab-list"] { gap:7px; border-bottom:1px solid var(--sg-border); }
        [data-baseweb="tab"] { color:#6D7A89; font-weight:700; }
        [aria-selected="true"][data-baseweb="tab"] { color:var(--sg-orange) !important; }
        .sg-empty-state {
          padding:23px; border:1px dashed #CDD6DF; border-radius:10px;
          background:#FBFCFD; color:#677586; text-align:center;
        }
        .sg-empty-title { color:#293746; font-weight:750; font-size:13px; margin-bottom:5px; }
        .sg-empty-copy { color:#7F8B99; font-size:11px; }
        hr { border-color:var(--sg-border); }
        @media(max-width:900px) {
          .block-container { padding:.6rem 1rem 2rem; }
          .sg-topbar { padding:10px 12px; margin-bottom:18px; }
          .sg-topbar-right { display:none; }
          h1 { font-size:24px !important; }
          .sg-page-head { margin-bottom:17px; }
        }
        </style>
        <div class="sg-topbar">
          <div class="sg-topbar-brand">
            <div class="sg-logo-mark">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
                <path d="M12 2.8 20 6v5.4c0 5-3.4 8.2-8 10.1-4.6-1.9-8-5.1-8-10.1V6l8-3.2Z"/>
                <path d="m8.5 12.1 2.3 2.3 4.8-5"/>
              </svg>
            </div>
            <div><div class="sg-brand-name">Sentinel<span>Guard</span></div><div class="sg-brand-sub">BANKING FRAUD INTELLIGENCE</div></div>
          </div>
          <div class="sg-topbar-right"><div class="sg-secure-pill"><span class="sg-secure-dot"></span>SECURE OPERATIONS WORKSPACE</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
