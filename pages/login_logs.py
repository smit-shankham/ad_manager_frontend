"""Login Logs — server-side pagination, toasts, and CSV export."""

import streamlit as st
from utils.api_client import APIClient
from utils.config import (
    page_header, get_items, get_total, mono, empty_state,
    toast_error,
    render_pagination, export_csv, init_page_state, PAGE_SIZE,
)

PAGE_KEY = "page_loginlogs"


def _user_display_name(user: dict) -> str:
    for key in ("name", "full_name", "username", "display_name"):
        value = str(user.get(key, "")).strip()
        if value:
            return value
    email = str(user.get("email", "")).strip()
    if email:
        local = email.split("@", 1)[0].replace(".", " ").replace("_", " ").strip()
        if local:
            return " ".join(part.capitalize() for part in local.split())
    return ""


def _load_user_display_map() -> dict[str, str]:
    result = APIClient.get("/user", params={"size": 500})
    if not result["success"]:
        return {}
    users = get_items(result["data"])
    mapping = {}
    for user in users:
        user_id = str(user.get("id", "")).strip()
        if not user_id:
            continue
        mapping[user_id] = _user_display_name(user) or str(user.get("email", "")).strip() or user_id
    return mapping


def _render_table(data: list, user_map: dict[str, str]):
    rows = ""
    for log in data:
        status = log.get("login_status", "")
        dot    = "dot-green" if status == "success" else "dot-red"
        login  = str(log.get("login_time",  "") or "—")[:19].replace("T", " ")
        logout = str(log.get("logout_time", "") or "—")[:19].replace("T", " ")
        ip     = log.get("ip_address") or "—"
        raw_d  = log.get("device_info") or "—"
        device = raw_d[:48] + ("…" if len(raw_d) > 48 else "")
        user_id = str(log.get("user_id", "")).strip()
        actor = user_map.get(user_id, user_id or "—")
        rows += f"""
        <tr>
            <td>{mono(log.get('id',''))}</td>
            <td>{actor}</td>
            <td><span class="status-dot {dot}"></span>{status.capitalize()}</td>
            <td class="mono" style="font-size:0.78rem">{login}</td>
            <td class="mono" style="font-size:0.78rem">{logout}</td>
            <td class="mono">{ip}</td>
            <td style="font-size:0.78rem;color:var(--text-muted)">{device}</td>
        </tr>"""
    st.markdown(f"""
    <div class="tbl-wrap"><table>
      <thead><tr>
        <th>Log ID</th><th>User</th><th>Status</th>
        <th>Login Time</th><th>Logout Time</th><th>IP Address</th><th>Device</th>
      </tr></thead>
      <tbody>{rows}</tbody>
    </table></div>""", unsafe_allow_html=True)


def show():
    init_page_state(PAGE_KEY)
    page_header("🔐", "Login Logs", "Security audit trail of all login and logout events")

    # ── Filters ───────────────────────────────────────────────────
    fc1, fc2, fc3, fc4 = st.columns([2.5, 1, 1, 0.5])
    with fc1: uid_filter  = st.text_input("User ID",  placeholder="Filter by User UUID…", label_visibility="collapsed")
    with fc2: stat_filter = st.selectbox("Status",   ["All", "success", "failed"],         label_visibility="collapsed")
    with fc3: page_size   = st.selectbox("Per page", [10, 25, 50, 100],                    label_visibility="collapsed")
    with fc4:
        if st.button("⟳", use_container_width=True):
            st.session_state[PAGE_KEY] = 1
            st.rerun()

    cur_page = st.session_state.get(PAGE_KEY, 1)
    params   = {"page": cur_page, "size": page_size}
    if uid_filter:             params["user_id"]      = uid_filter
    if stat_filter != "All":   params["login_status"] = stat_filter

    with st.spinner("Loading login logs…"):
        result = APIClient.get("/logs/login", params=params)
        user_map = _load_user_display_map()

    if not result["success"]:
        toast_error(f"Error loading logs: {result.get('error')}")
        st.error(f"Error: {result.get('error')}")
        return

    data  = get_items(result["data"])
    total = get_total(result["data"]) or len(data)

    if not data:
        empty_state("🔐", "No login logs found", "Login activity will appear here once users sign in.")
        return

    # ── Summary cards ─────────────────────────────────────────────
    success_n = sum(1 for l in data if l.get("login_status") == "success")
    failed_n  = len(data) - success_n

    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""<div class="stat-card">
            <div class="stat-icon">📋</div>
            <div class="stat-value">{total}</div>
            <div class="stat-label">Total Records</div>
        </div>""", unsafe_allow_html=True)
    with m2:
        st.markdown(f"""<div class="stat-card">
            <div class="stat-icon" style="color:var(--accent)">✅</div>
            <div class="stat-value" style="color:var(--accent)">{success_n}</div>
            <div class="stat-label">Successful (page)</div>
        </div>""", unsafe_allow_html=True)
    with m3:
        st.markdown(f"""<div class="stat-card">
            <div class="stat-icon" style="color:var(--red)">❌</div>
            <div class="stat-value" style="color:var(--red)">{failed_n}</div>
            <div class="stat-label">Failed (page)</div>
        </div>""", unsafe_allow_html=True)
    with m4:
        st.markdown(f"""<div class="stat-card">
            <div class="stat-icon">📄</div>
            <div class="stat-value">{cur_page}</div>
            <div class="stat-label">Current Page</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    # ── Table + export ────────────────────────────────────────────
    _, ec = st.columns([5, 1])
    with ec: export_csv(data, f"login_logs_p{cur_page}.csv")

    _render_table(data, user_map)
    render_pagination(PAGE_KEY, total, page_size)
