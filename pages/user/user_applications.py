"""User-side Applications — read-only view of assigned applications."""

import streamlit as st
from utils.api_client import UserAPIClient
from utils.config import (
    page_header, get_items, get_total, status_badge, mono, empty_state,
    toast_error, render_pagination, export_csv, init_page_state, PAGE_SIZE,
)

PAGE_KEY = "user_page_apps"


def _render_table(data: list):
    rows = ""
    for a in data:
        rows += f"""
        <tr>
            <td>{mono(a.get('id',''))}</td>
            <td style="font-weight:600">{a.get('name','—')}</td>
            <td>{a.get('package_name') or '—'}</td>
            <td>{status_badge(a.get('type',''))}</td>
            <td>{status_badge(a.get('status',''))}</td>
            <td class="mono">{str(a.get('launch_date') or '—')[:10]}</td>
        </tr>"""
    st.markdown(f"""
    <div class="tbl-wrap"><table>
      <thead><tr><th>ID</th><th>Name</th><th>Package</th><th>Platform</th><th>Status</th><th>Launch</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>""", unsafe_allow_html=True)


def show():
    init_page_state(PAGE_KEY)
    page_header("📱", "My Applications", "Applications assigned to your account — read-only view")

    # Filters
    fc1, fc2, fc3, fc4 = st.columns([2, 1, 1, 0.5])
    with fc1: search = st.text_input("Search", placeholder="Search by name…", label_visibility="collapsed")
    with fc2: type_f = st.selectbox("Type",   ["All", "android", "ios"],       label_visibility="collapsed")
    with fc3: stat_f = st.selectbox("Status", ["All", "active", "inactive"],   label_visibility="collapsed")
    with fc4:
        if st.button("⟳", use_container_width=True):
            st.session_state[PAGE_KEY] = 1
            st.rerun()

    cur_page = st.session_state.get(PAGE_KEY, 1)
    params = {"page": cur_page, "size": PAGE_SIZE}
    if search:          params["search"] = search
    if type_f != "All": params["type"]   = type_f
    if stat_f != "All": params["status"] = stat_f

    with st.spinner("Loading applications…"):
        result = UserAPIClient.get("/application", params=params)

    if not result["success"]:
        toast_error(f"Failed to load: {result.get('error')}")
        st.error(f"Error: {result.get('error')}")
        return

    data  = get_items(result["data"])
    total = get_total(result["data"]) or len(data)

    if not data:
        empty_state("📱", "No applications found", "No applications are currently assigned to your account.")
        return

    _, ec = st.columns([5, 1])
    with ec: export_csv(data, "my_applications.csv")

    _render_table(data)
    render_pagination(PAGE_KEY, total, PAGE_SIZE)

    # Detail view
    st.divider()
    st.markdown('<div class="section-label">Application Details</div>', unsafe_allow_html=True)
    names    = [a.get("name", "") for a in data]
    sel_name = st.selectbox("Select application", names, label_visibility="collapsed", key="user_sel_app")
    sel      = next((a for a in data if a.get("name") == sel_name), None)

    if sel:
        st.markdown(f"""
        <div class="info-card">
            <div class="info-row"><span class="info-key">ID</span><span class="info-value mono">{sel.get('id','')}</span></div>
            <div class="info-row"><span class="info-key">Name</span><span class="info-value">{sel.get('name','')}</span></div>
            <div class="info-row"><span class="info-key">Package</span><span class="info-value mono">{sel.get('package_name') or '—'}</span></div>
            <div class="info-row"><span class="info-key">Platform</span><span class="info-value">{status_badge(sel.get('type',''))}</span></div>
            <div class="info-row"><span class="info-key">Status</span><span class="info-value">{status_badge(sel.get('status',''))}</span></div>
            <div class="info-row"><span class="info-key">Launch Date</span><span class="info-value">{str(sel.get('launch_date') or '—')[:10]}</span></div>
            <div class="info-row"><span class="info-key">Note</span><span class="info-value">{sel.get('note') or '—'}</span></div>
        </div>""", unsafe_allow_html=True)
