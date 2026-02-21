"""Configuration, CSS design system, and session management."""

import streamlit as st
from dotenv import load_dotenv
import os
import io
import pandas as pd

load_dotenv()

BACKEND_URL      = os.getenv("BACKEND_URL", "http://localhost:8000")
API_VERSION      = "/admin/ads/v1"
USER_API_VERSION = "/ads/v1"
PAGE_SIZE        = 10


DESIGN_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --ui-scale:      0.92;
    /* ── Backgrounds ── */
    --bg-base:       #121212;      /* primary app background */
    --bg-surface:    #1C1C22;      /* panels & sidebar */
    --bg-card:       #23232B;      /* cards, tables */
    --bg-card-hover: #2C2C38;      /* subtle hover */
    --bg-input:      #1C1C22;      /* input fields */
    
    /* ── Borders ── */
    --border:        #3A3A4A;      /* neutral borders */
    --border-focus:  #00BFA6;      /* teal focus for inputs/buttons */
    
    /* ── Accent Colors ── */
    --accent:        #00BFA6;      /* primary accent, teal */
    --accent-dim:    rgba(0,191,166,0.12);
    --accent-glow:   rgba(0,191,166,0.25);
    
    /* ── Semantic Colors ── */
    --red:           #FF5E5E;      /* errors */
    --red-dim:       rgba(255,94,94,0.12);
    --amber:         #FFB860;      /* warnings */
    --amber-dim:     rgba(255,184,96,0.12);
    --blue:          #4DA6FF;      /* info, links */
    --blue-dim:      rgba(77,166,255,0.12);
    --purple:        #A980FF;      /* admin / special */
    --purple-dim:    rgba(169,128,255,0.12);
    
    /* ── Text ── */
    --text-primary:  #E6E6E6;      /* main text, soft white */
    --text-muted:    #B0B0C0;      /* secondary text */
    --text-faint:    #7A7A8C;      /* faint text for hints / disabled */
    
    /* ── Other ── */
    --radius-sm:     6px;
    --radius-md:     10px;
    --radius-lg:     16px;
    --radius-xl:     22px;
    --shadow-card:   0 4px 20px rgba(0,0,0,0.5);
    --shadow-glow:   0 0 32px rgba(0,191,166,0.15);
    --font:          'Outfit', sans-serif;
    --font-mono:     'JetBrains Mono', monospace;
}



html, body, [class*="css"] {
    font-family: var(--font) !important;
    background-color: var(--bg-base) !important;
    color: var(--text-primary) !important;
    font-size: calc(16px * var(--ui-scale)) !important;
}
.main .block-container {
    padding: 1.35rem 1.8rem 2.8rem !important;
    max-width: 1400px !important;
}

#MainMenu, footer { display: none !important; }
.stDeployButton { display: none !important; }
[data-testid="stSidebarNav"] { display: none !important; }

/* ── SIDEBAR ────────────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: var(--bg-surface) !important;
    border-right: 1px solid var(--border) !important;
    width: 220px !important;
}
[data-testid="stSidebar"] > div:first-child { padding: 1.1rem 0.8rem !important; }
[data-testid="stSidebar"] .stMarkdown p {
    font-size: 0.78rem !important;
    color: var(--text-muted) !important;
    letter-spacing: 0.08em !important;
    text-transform: uppercase !important;
    font-weight: 600 !important;
    padding: 0 0.5rem !important;
    margin: 1rem 0 0.4rem 0 !important;
}
[data-testid="stSidebar"] .stButton > button {
    width: 100% !important;
    background: transparent !important;
    border: none !important;
    border-radius: var(--radius-md) !important;
    color: var(--text-muted) !important;
    font-family: var(--font) !important;
    font-size: 0.84rem !important;
    font-weight: 500 !important;
    text-align: left !important;
    padding: 0.5rem 0.72rem !important;
    transition: all 0.15s ease !important;
    margin-bottom: 2px !important;
    justify-content: flex-start !important;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: var(--bg-card) !important;
    color: var(--text-primary) !important;
}

/* ── TABS ───────────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    background: var(--bg-card) !important;
    border-radius: var(--radius-lg) var(--radius-lg) 0 0 !important;
    border: 1px solid var(--border) !important;
    border-bottom: none !important;
    padding: 0.4rem 0.4rem 0 !important;
    gap: 4px !important;
}
.stTabs [data-baseweb="tab"] {
    font-family: var(--font) !important;
    font-size: 0.84rem !important;
    font-weight: 500 !important;
    color: var(--text-muted) !important;
    border-radius: var(--radius-md) var(--radius-md) 0 0 !important;
    padding: 0.45rem 1rem !important;
    background: transparent !important;
    border: none !important;
    transition: all 0.15s !important;
}
.stTabs [aria-selected="true"] {
    color: var(--accent) !important;
    background: var(--bg-surface) !important;
}
.stTabs [data-baseweb="tab-panel"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: 0 0 var(--radius-lg) var(--radius-lg) !important;
    padding: 1.1rem !important;
}

/* ── INPUTS ─────────────────────────────────────────────────── */
[data-testid="stTextInput"] input,
[data-testid="stSelectbox"] > div > div,
[data-testid="stTextArea"] textarea,
[data-testid="stDateInput"] input {
    background: var(--bg-input) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-md) !important;
    color: var(--text-primary) !important;
    font-family: var(--font) !important;
    font-size: 0.84rem !important;
    transition: border-color 0.15s !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px var(--accent-glow) !important;
}
[data-testid="stTextInput"] label,
[data-testid="stSelectbox"] label,
[data-testid="stTextArea"] label,
[data-testid="stDateInput"] label {
    font-family: var(--font) !important;
    font-size: 0.76rem !important;
    font-weight: 600 !important;
    color: var(--text-muted) !important;
    letter-spacing: 0.04em !important;
    text-transform: uppercase !important;
}
[data-testid="stTextInput"] [type="password"] {
    font-family: var(--font-mono) !important;
    letter-spacing: 0.1em !important;
}

/* ── BUTTONS ─────────────────────────────────────────────────── */
.stButton > button {
    font-family: var(--font) !important;
    font-weight: 600 !important;
    font-size: 0.82rem !important;
    border-radius: var(--radius-md) !important;
    padding: 0.42rem 1rem !important;
    transition: all 0.15s ease !important;
    letter-spacing: 0.02em !important;
    border: 1px solid var(--border) !important;
    background: var(--bg-card) !important;
    color: var(--text-primary) !important;
}
.stButton > button:hover {
    background: var(--bg-card-hover) !important;
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 4px 12px var(--accent-glow) !important;
}
.stButton > button:active { transform: translateY(0) !important; }
[data-testid="stForm"] .stButton > button {
    background: var(--accent) !important;
    color: #000 !important;
    border-color: var(--accent) !important;
    font-weight: 700 !important;
}
[data-testid="stForm"] .stButton > button:hover {
    background: #00E5AE !important;
    color: #000 !important;
    box-shadow: 0 6px 20px var(--accent-glow) !important;
}

/* ── DOWNLOAD BUTTON ─────────────────────────────────────────── */
[data-testid="stDownloadButton"] > button {
    font-family: var(--font) !important;
    font-weight: 600 !important;
    font-size: 0.8rem !important;
    border-radius: var(--radius-md) !important;
    padding: 0.38rem 0.85rem !important;
    border: 1px solid var(--border) !important;
    background: var(--bg-surface) !important;
    color: var(--text-muted) !important;
    transition: all 0.15s !important;
}
[data-testid="stDownloadButton"] > button:hover {
    border-color: var(--accent) !important;
    color: var(--accent) !important;
    background: var(--accent-dim) !important;
}

/* ── METRICS ─────────────────────────────────────────────────── */
[data-testid="stMetric"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-lg) !important;
    padding: 0.95rem 1.05rem !important;
    transition: all 0.2s !important;
}
[data-testid="stMetric"]:hover {
    border-color: var(--accent) !important;
    box-shadow: var(--shadow-glow) !important;
    transform: translateY(-2px) !important;
}
[data-testid="stMetricLabel"] {
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    color: var(--text-muted) !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}
[data-testid="stMetricValue"] {
    font-size: 1.55rem !important;
    font-weight: 700 !important;
    color: var(--text-primary) !important;
    line-height: 1.2 !important;
}

/* ── ALERTS ──────────────────────────────────────────────────── */
.stSpinner > div { border-color: var(--accent) transparent transparent transparent !important; }
.stSuccess { background: var(--accent-dim) !important; border: 1px solid var(--accent) !important; border-radius: var(--radius-md) !important; color: var(--accent) !important; }
.stError   { background: var(--red-dim)    !important; border: 1px solid var(--red)    !important; border-radius: var(--radius-md) !important; color: var(--red)    !important; }
.stWarning { background: var(--amber-dim)  !important; border: 1px solid var(--amber)  !important; border-radius: var(--radius-md) !important; color: var(--amber)  !important; }
.stInfo    { background: var(--blue-dim)   !important; border: 1px solid var(--blue)   !important; border-radius: var(--radius-md) !important; color: var(--blue)   !important; }

/* ── TOAST ───────────────────────────────────────────────────── */
[data-testid="stToast"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-lg) !important;
    color: var(--text-primary) !important;
    font-family: var(--font) !important;
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    box-shadow: 0 8px 32px rgba(0,0,0,0.5) !important;
    backdrop-filter: blur(8px) !important;
}

hr { border: none !important; border-top: 1px solid var(--border) !important; margin: 1.5rem 0 !important; }

/* ── CUSTOM COMPONENTS ──────────────────────────────────────── */
.tbl-wrap {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius-lg);
    overflow: hidden;
    margin-bottom: 0.75rem;
}
.tbl-wrap table { width: 100%; border-collapse: collapse; font-size: 0.875rem; }
.tbl-wrap thead th {
    background: var(--bg-surface);
    color: var(--text-muted);
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    padding: 0.75rem 1rem;
    text-align: left;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
}
.tbl-wrap tbody tr { border-bottom: 1px solid var(--border); transition: background 0.1s; }
.tbl-wrap tbody tr:last-child { border-bottom: none; }
.tbl-wrap tbody tr:hover { background: var(--bg-card-hover); }
.tbl-wrap tbody td {
    padding: 0.8rem 1rem;
    color: var(--text-primary);
    vertical-align: middle;
    max-width: 240px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
.tbl-wrap .mono { font-family: var(--font-mono); font-size: 0.78rem; color: var(--text-muted); }

/* Pagination bar */
.pgn-bar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 0.6rem 1rem;
    margin-bottom: 1.25rem;
}
.pgn-info { font-size: 0.82rem; color: var(--text-muted); }
.pgn-info strong { color: var(--text-primary); }

.badge {
    display: inline-flex; align-items: center; gap: 5px;
    padding: 0.22rem 0.65rem; border-radius: 999px;
    font-size: 0.75rem; font-weight: 600; letter-spacing: 0.03em; white-space: nowrap;
}
.badge::before { content: ''; width: 6px; height: 6px; border-radius: 50%; background: currentColor; }
.badge-green  { background: rgba(0,200,150,0.12);  color: #00C896; }
.badge-red    { background: rgba(255,77,106,0.12);  color: #FF4D6A; }
.badge-amber  { background: rgba(245,158,11,0.12);  color: #F59E0B; }
.badge-blue   { background: rgba(59,130,246,0.12);  color: #60A5FA; }
.badge-purple { background: rgba(139,92,246,0.12);  color: #A78BFA; }
.badge-gray   { background: rgba(90,112,144,0.15);  color: #8A96A8; }

.stat-card {
    background: var(--bg-card); border: 1px solid var(--border);
    border-radius: var(--radius-lg); padding: 0.95rem 1.1rem; transition: all 0.2s;
}
.stat-card:hover { border-color: var(--accent); box-shadow: var(--shadow-glow); transform: translateY(-2px); }
.stat-card .stat-icon  { font-size: 1.4rem; margin-bottom: 0.7rem; }
.stat-card .stat-value { font-size: 1.55rem; font-weight: 700; color: var(--text-primary); line-height: 1; margin-bottom: 0.3rem; }
.stat-card .stat-label { font-size: 0.78rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.07em; font-weight: 600; }

.info-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius-lg); padding: 0.95rem 1.05rem; }
.info-card .info-row { display: flex; justify-content: space-between; align-items: center; padding: 0.5rem 0; border-bottom: 1px solid var(--border); font-size: 0.875rem; }
.info-card .info-row:last-child { border-bottom: none; }
.info-card .info-key   { color: var(--text-muted); font-weight: 500; }
.info-card .info-value { color: var(--text-primary); font-weight: 600; }

.section-label { font-size: 0.75rem; font-weight: 600; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.1em; margin-bottom: 0.75rem; }

.empty-state { text-align: center; padding: 4rem 2rem; color: var(--text-muted); }
.empty-state .empty-icon  { font-size: 2.5rem; margin-bottom: 0.75rem; }
.empty-state .empty-title { font-size: 1rem; font-weight: 600; color: var(--text-primary); margin-bottom: 0.4rem; }
.empty-state .empty-sub   { font-size: 0.875rem; }

.sidebar-brand { display: flex; align-items: center; gap: 10px; padding: 0.2rem 0.5rem 1.2rem; border-bottom: 1px solid var(--border); margin-bottom: 1rem; }
.sidebar-brand .brand-icon { width: 34px; height: 34px; background: var(--accent-dim); border: 1px solid var(--accent); border-radius: var(--radius-sm); display: flex; align-items: center; justify-content: center; font-size: 1rem; }
.sidebar-brand .brand-name { font-size: 1rem; font-weight: 700; color: var(--text-primary); letter-spacing: -0.01em; }
.sidebar-brand .brand-sub  { font-size: 0.7rem; color: var(--text-muted); font-weight: 500; }

.sidebar-user { background: var(--bg-card); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 0.7rem 0.9rem; }
.sidebar-user .user-email { font-size: 0.82rem; font-weight: 600; color: var(--text-primary); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.sidebar-user .user-role  { font-size: 0.72rem; color: var(--accent); font-weight: 500; margin-top: 2px; }

.page-banner { background: linear-gradient(135deg, var(--bg-card) 0%, var(--bg-surface) 100%); border: 1px solid var(--border); border-radius: var(--radius-xl); padding: 1.1rem 1.4rem; margin-bottom: 1.2rem; }
.page-banner h1 { font-size: 1.25rem; font-weight: 700; margin: 0 0 0.2rem 0; letter-spacing: -0.02em; }
.page-banner p  { font-size: 0.85rem; color: var(--text-muted); margin: 0; }

.status-dot { width: 8px; height: 8px; border-radius: 50%; display: inline-block; margin-right: 6px; }
.dot-green  { background: #00C896; }
.dot-red    { background: #FF4D6A; }

[data-testid="stSelectbox"] div[data-baseweb="select"] > div { background: var(--bg-input) !important; border-color: var(--border) !important; border-radius: var(--radius-md) !important; }

::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: var(--bg-base); }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: var(--text-faint); }

[data-testid="column"] { padding: 0 0.25rem !important; }
[data-testid="column"]:first-child { padding-left: 0 !important; }
[data-testid="column"]:last-child  { padding-right: 0 !important; }

/* ── Glowing Sidebar Indicators & Hover Lift ── */
[data-testid="stSidebar"] .stButton > button {
    position: relative;
    overflow: hidden;
}
[data-testid="stSidebar"] .stButton > button::before {
    content: '';
    position: absolute;
    left: 0; top: 0;
    height: 100%; width: 3px;
    background: var(--accent);
    transform: scaleY(0);
    transition: transform 0.3s ease;
}
[data-testid="stSidebar"] .stButton > button:hover::before {
    transform: scaleY(1);
}
[data-testid="stSidebar"] .stButton > button:hover {
    transform: translateX(5px);
    text-shadow: 0 0 6px var(--accent-glow);
}

/* ── Animated Metric Counters ── */
[data-testid="stMetricValue"] {
    display: inline-block;
    position: relative;
    overflow: hidden;
}
@keyframes counterAppear {
    0% { transform: translateY(20px); opacity: 0; }
    100% { transform: translateY(0); opacity: 1; }
}
[data-testid="stMetricValue"] {
    animation: counterAppear 1s ease forwards;
}

/* ── Micro Ripple Click Effect on Cards/Buttons ── */
.ripple { position: relative; overflow: hidden; }
.ripple:after {
    content: "";
    position: absolute;
    border-radius: 50%;
    width: 100px; height: 100px;
    top:50%; left:50%;
    transform: translate(-50%, -50%) scale(0);
    background: rgba(0,191,166,0.3);
    animation: rippleEffect 0.6s linear;
}
@keyframes rippleEffect {
    100% { transform: translate(-50%, -50%) scale(4); opacity: 0; }
}

/* ── Pulsing Badges & Status Dots ── */
@keyframes pulseGlow {
    0% { box-shadow: 0 0 6px var(--accent-glow); }
    50% { box-shadow: 0 0 18px var(--accent-glow); }
    100% { box-shadow: 0 0 6px var(--accent-glow); }
}
.badge-green, .dot-green { animation: pulseGlow 2s infinite ease-in-out; }
.badge-purple, .dot-purple { animation: pulseGlow 2.5s infinite ease-in-out; }

/* ── Bounce Animation for Empty States ── */
@keyframes bounce {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-8px); }
}
.empty-state .empty-icon { animation: bounce 1.5s infinite; }

/* ── Gradient Animation for Banners & Tabs ── */
@keyframes gradientAnim {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
}
.page-banner { 
    background: linear-gradient(135deg, var(--bg-card) 0%, var(--bg-surface) 100%);
    background-size: 200% 200%;
    animation: gradientAnim 8s ease infinite;
}
.stTabs [aria-selected="true"] {
    background-size: 200% 200%;
    animation: gradientAnim 6s ease infinite;
}

/* ── Apply Ripple to Buttons & Cards ── */
.stButton > button, .stat-card, .info-card { cursor: pointer; }
.stButton > button.ripple, .stat-card.ripple, .info-card.ripple { position: relative; overflow: hidden; }

/* ── Animated Hover Glow for Cards ── */
.stat-card:hover, .info-card:hover {
    box-shadow: 0 0 20px var(--accent-glow);
    transform: translateY(-2px) scale(1.01);
}

/* ── Page Smooth Entry Animation ── */
@keyframes pageEnter {
    0% { opacity: 0; transform: translateY(12px); }
    100% { opacity: 1; transform: translateY(0); }
}
.main .block-container {
    animation: pageEnter 0.35s ease-out;
}
    
</style>
"""

ANIMATION_JS = """
<script>
document.addEventListener("DOMContentLoaded", function () {

    function animateValue(el, start, end, duration) {
        let startTimestamp = null;
        const step = (timestamp) => {
            if (!startTimestamp) startTimestamp = timestamp;
            const progress = Math.min((timestamp - startTimestamp) / duration, 1);
            el.textContent = formatNumber(progress * (end - start) + start);
            if (progress < 1) {
                window.requestAnimationFrame(step);
            }
        };
        window.requestAnimationFrame(step);
    }

    function formatNumber(value) {
        if (value >= 1000000) return (value / 1000000).toFixed(1) + "M";
        if (value >= 1000) return (value / 1000).toFixed(1) + "K";
        return Math.floor(value);
    }

    setTimeout(() => {
        const metrics = document.querySelectorAll('[data-testid="stMetricValue"]');

        metrics.forEach(el => {
            const rawText = el.innerText.replace(/,/g, '');
            const numeric = parseFloat(rawText);

            if (!isNaN(numeric)) {
                el.textContent = "0";
                animateValue(el, 0, numeric, 1200);
            }
        });
    }, 300);
});
</script>
"""


# ── PAGE SETUP ───────────────────────────────────────────────────────────────

def set_page_config():
    st.set_page_config(
        page_title="Ad Manager",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    st.markdown(DESIGN_CSS, unsafe_allow_html=True)
    st.markdown(ANIMATION_JS, unsafe_allow_html=True)


def init_session():
    defaults = {
        "logged_in":    False,
        "access_token": None,
        "refresh_token": None,
        "user_email":   "",
        "user_id":      "",
        "user_role":    "",
        "active_page":  "Dashboard",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


# ── TOASTS ───────────────────────────────────────────────────────────────────

def toast_success(msg: str):
    st.toast(msg, icon="✅")

def toast_error(msg: str):
    st.toast(msg, icon="❌")

def toast_warning(msg: str):
    st.toast(msg, icon="⚠️")

def toast_info(msg: str):
    st.toast(msg, icon="ℹ️")


# ── RESPONSE DIALOG ──────────────────────────────────────────────────────────

@st.dialog(" ")
def _response_dialog_impl():
    """Internal dialog renderer — reads from st.session_state.dialog_payload."""
    payload = st.session_state.get("dialog_payload", {})
    success  = payload.get("success", True)
    title    = payload.get("title", "Done")
    message  = payload.get("message", "")
    details  = payload.get("details", None)   # optional dict / str to show
    on_close = payload.get("on_close", None)  # "rerun" | None

    if success:
        st.markdown(f"""
        <div style="text-align:center;padding:0.5rem 0 1rem">
            <div style="font-size:2.8rem;margin-bottom:0.6rem">✅</div>
            <div style="font-size:1.15rem;font-weight:700;color:var(--text-primary);margin-bottom:0.4rem">{title}</div>
            <div style="font-size:0.9rem;color:var(--text-muted)">{message}</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="text-align:center;padding:0.5rem 0 1rem">
            <div style="font-size:2.8rem;margin-bottom:0.6rem">❌</div>
            <div style="font-size:1.15rem;font-weight:700;color:#FF5E5E;margin-bottom:0.4rem">{title}</div>
            <div style="font-size:0.9rem;color:var(--text-muted)">{message}</div>
        </div>
        """, unsafe_allow_html=True)

    if details:
        with st.expander("Response Details", expanded=False):
            if isinstance(details, dict):
                for k, v in details.items():
                    st.markdown(f"""
                    <div style="display:flex;justify-content:space-between;padding:0.35rem 0;
                                border-bottom:1px solid var(--border);font-size:0.85rem">
                        <span style="color:var(--text-muted);font-weight:500">{k}</span>
                        <span style="color:var(--text-primary);font-weight:600">{v}</span>
                    </div>""", unsafe_allow_html=True)
            else:
                st.code(str(details), language=None)

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    if st.button("Close", use_container_width=True, type="primary"):
        if on_close == "rerun":
            st.rerun()
        else:
            st.rerun()


def show_response_dialog(
    success: bool,
    title: str,
    message: str,
    details=None,
    on_close: str = "rerun",
):
    """
    Open a centered modal dialog showing the result of an API action.

    Args:
        success:  True → green ✅ dialog, False → red ❌ dialog
        title:    Bold heading inside the dialog
        message:  Subtitle / description
        details:  Optional dict or string shown in an expandable section
        on_close: "rerun" to trigger st.rerun() when user closes (default)
    """
    st.session_state.dialog_payload = {
        "success":  success,
        "title":    title,
        "message":  message,
        "details":  details,
        "on_close": on_close,
    }
    _response_dialog_impl()


# ── PAGINATION ────────────────────────────────────────────────────────────────

def init_page_state(key: str):
    """Initialise page counter in session state."""
    if key not in st.session_state:
        st.session_state[key] = 1


def render_pagination(page_key: str, total: int, size: int = PAGE_SIZE) -> int:
    """
    Renders a styled prev / next pagination bar.
    Returns the current page number.
    """
    page        = st.session_state.get(page_key, 1)
    total_pages = max(1, (total + size - 1) // size)
    start       = (page - 1) * size + 1
    end         = min(page * size, total)

    st.markdown(f"""
    <div class="pgn-bar">
        <span class="pgn-info">
            Showing <strong>{start}–{end}</strong> of <strong>{total}</strong> records
        </span>
        <span class="pgn-info">
            Page <strong>{page}</strong> of <strong>{total_pages}</strong>
        </span>
    </div>
    """, unsafe_allow_html=True)

    pc1, pc2, pc3, pc4 = st.columns([1, 1, 1, 1])
    with pc1:
        if st.button("⟨⟨  First", key=f"first_{page_key}", use_container_width=True, disabled=(page <= 1)):
            st.session_state[page_key] = 1
            st.rerun()
    with pc2:
        if st.button("⟨  Prev", key=f"prev_{page_key}", use_container_width=True, disabled=(page <= 1)):
            st.session_state[page_key] = page - 1
            st.rerun()
    with pc3:
        if st.button("Next  ⟩", key=f"next_{page_key}", use_container_width=True, disabled=(page >= total_pages)):
            st.session_state[page_key] = page + 1
            st.rerun()
    with pc4:
        if st.button("Last  ⟩⟩", key=f"last_{page_key}", use_container_width=True, disabled=(page >= total_pages)):
            st.session_state[page_key] = total_pages
            st.rerun()

    return page


# ── CSV EXPORT ────────────────────────────────────────────────────────────

def export_csv(data: list, filename: str = "export.csv"):
    """
    Renders a styled ⬇ Export CSV download button.
    Strips HTML tags from badge/mono columns before export.
    """
    if not data:
        return
    import re
    def clean(val):
        if isinstance(val, str):
            return re.sub(r"<[^>]+>", "", val)
        return val

    cleaned = [{k: clean(v) for k, v in row.items()} for row in data]
    df  = pd.DataFrame(cleaned)
    buf = io.BytesIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    st.download_button(
        label="⬇  Export CSV",
        data=buf,
        file_name=filename,
        mime="text/csv",
        use_container_width=True,
        key=f"csv_{filename}_{len(data)}",
    )


# ── HELPER COMPONENTS ─────────────────────────────────────────────────────────

def page_header(icon: str, title: str, subtitle: str = ""):
    st.markdown(f"""
    <div class="page-banner">
        <div>
            <h1>{icon} {title}</h1>
            {"<p>" + subtitle + "</p>" if subtitle else ""}
        </div>
    </div>
    """, unsafe_allow_html=True)


def badge(text: str, color: str = "gray") -> str:
    return f'<span class="badge badge-{color}">{text}</span>'


def status_badge(status: str) -> str:
    mapping = {
        "active":      ("green",  "Active"),
        "inactive":    ("red",    "Inactive"),
        "success":     ("green",  "Success"),
        "failed":      ("red",    "Failed"),
        "admin":       ("purple", "Admin"),
        "user":        ("blue",   "User"),
        "android":     ("green",  "Android"),
        "ios":         ("blue",   "iOS"),
        "ad_format":   ("amber",  "Ad Format"),
        "ad_platform": ("blue",   "Ad Platform"),
    }
    color, label = mapping.get(str(status).lower(), ("gray", str(status).capitalize()))
    return badge(label, color)


def truncate(text: str, length: int = 24) -> str:
    if not text:
        return "—"
    text = str(text)
    return text[:length] + "…" if len(text) > length else text


def mono(text: str) -> str:
    return f'<span class="mono">{truncate(str(text), 14)}</span>'


def empty_state(icon="📭", title="No data found", sub="There's nothing here yet."):
    st.markdown(f"""
    <div class="empty-state">
        <div class="empty-icon">{icon}</div>
        <div class="empty-title">{title}</div>
        <div class="empty-sub">{sub}</div>
    </div>
    """, unsafe_allow_html=True)


def get_items(response_data):
    if isinstance(response_data, dict):
        if "items" in response_data:
            return response_data["items"]
        elif "data" in response_data:
            data = response_data["data"]
            if isinstance(data, dict) and "items" in data:
                return data["items"]
            return data if isinstance(data, list) else []
    return response_data if isinstance(response_data, list) else []


def get_total(response_data) -> int:
    """Extract total count from paginated backend response."""
    try:
        d = response_data.get("data", {})
        if isinstance(d, dict):
            pg = d.get("pagination") or d.get("pagiation") or {}
            return int(pg.get("total", 0))
    except Exception:
        pass
    return 0
