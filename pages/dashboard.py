"""Dashboard — overview metrics and system status."""

import streamlit as st
from datetime import datetime
from utils.api_client import APIClient
from utils.config import page_header, get_items, status_badge, badge


def _fetch_count(endpoint: str) -> int:
    r = APIClient.get(endpoint)
    if r["success"]:
        items = get_items(r["data"])
        if isinstance(items, list):
            return len(items)
        data = r["data"]
        if isinstance(data, dict):
            pg = data.get("data", {})
            if isinstance(pg, dict):
                return pg.get("pagination", {}).get("total", 0) or pg.get("pagiation", {}).get("total", 0)
    return 0


def show():
    page_header("🏠", "Dashboard", "System overview and quick stats")

    # ── Top metrics ─────────────────────────────────────────────
    with st.spinner("Loading metrics…"):
        users_count   = _fetch_count("/user")
        apps_count    = _fetch_count("/application")
        masters_count = _fetch_count("/ad-master")
        types_count   = _fetch_count("/ad-type")
        fields_count  = _fetch_count("/ad-field")
        health        = APIClient.health_check()

    c1, c2, c3, c4, c5 = st.columns(5)
    stats = [
        (c1, "👨🏻‍💼", users_count,   "Users"),
        (c2, "📱", apps_count,    "Applications"),
        (c3, "📋", masters_count, "Ad Masters"),
        (c4, "🏷️", types_count,   "Ad Types"),
        (c5, "📝", fields_count,  "Ad Fields"),
    ]
    for col, icon, val, label in stats:
        with col:
            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-icon">{icon}</div>
                <div class="stat-value">{val}</div>
                <div class="stat-label">{label}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

    # ── Second row ───────────────────────────────────────────────
    col_left, col_right = st.columns([1.4, 1])

    with col_left:
        st.markdown('<div class="section-label">Session Info</div>', unsafe_allow_html=True)
        email = st.session_state.get("user_email", "—")
        role  = st.session_state.get("user_role",  "—").capitalize()
        uid   = st.session_state.get("user_id",    "—")
        now   = datetime.now().strftime("%d %b %Y, %H:%M")
        role_badge = status_badge(st.session_state.get("user_role", ""))

        st.markdown(f"""
        <div class="info-card">
            <div class="info-row">
                <span class="info-key">Logged in as</span>
                <span class="info-value">{email}</span>
            </div>
            <div class="info-row">
                <span class="info-key">Role</span>
                <span class="info-value">{role_badge}</span>
            </div>
            <div class="info-row">
                <span class="info-key">User ID</span>
                <span class="info-value mono">{str(uid)[:24]}…</span>
            </div>
            <div class="info-row">
                <span class="info-key">Server Time</span>
                <span class="info-value">{now}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="section-label">System Status</div>', unsafe_allow_html=True)
        api_ok = health.get("success", False)
        api_badge = '<span class="badge badge-green">● Online</span>' if api_ok else '<span class="badge badge-red">● Offline</span>'
        db_badge  = '<span class="badge badge-green">● Connected</span>' if api_ok else '<span class="badge badge-red">● Disconnected</span>'

        st.markdown(f"""
        <div class="info-card">
            <div class="info-row">
                <span class="info-key">API Server</span>
                <span class="info-value">{api_badge}</span>
            </div>
            <div class="info-row">
                <span class="info-key">Database</span>
                <span class="info-value">{db_badge}</span>
            </div>
            <div class="info-row">
                <span class="info-key">Auth</span>
                <span class="info-value"><span class="badge badge-green">● JWT Active</span></span>
            </div>
            <div class="info-row">
                <span class="info-key">Version</span>
                <span class="info-value mono">v1.0.0</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

    # ── Quick navigation ─────────────────────────────────────────
    st.markdown('<div class="section-label">Quick Navigate</div>', unsafe_allow_html=True)
    qc = st.columns(4)
    quick = [
        ("👨🏻‍💼", "Users",        "Users"),
        ("📱", "Applications", "Applications"),
        ("📋", "Ad Master",    "Ad Master"),
        ("🔐", "Login Logs",   "Login Logs"),
    ]
    for i, (icon, label, page) in enumerate(quick):
        with qc[i]:
            if st.button(f"{icon}  {label}", use_container_width=True, key=f"quick_{page}"):
                st.session_state.active_page = page
                st.rerun()
