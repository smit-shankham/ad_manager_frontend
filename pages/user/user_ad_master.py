"""User-side Ad Master — read-only view of global ad master reference data."""

import streamlit as st
from utils.api_client import UserAPIClient
from utils.config import (
    page_header, get_items, status_badge, mono, empty_state,
    toast_error, render_pagination, export_csv, init_page_state, PAGE_SIZE,
)

PAGE_KEY = "user_page_admaster"


def _render_table(data: list):
    rows = ""
    for a in data:
        rows += f"""
        <tr>
            <td>{mono(a.get('id',''))}</td>
            <td style="font-weight:600">{a.get('title','—')}</td>
            <td>{status_badge(a.get('type',''))}</td>
            <td class="mono">{str(a.get('created_at','—'))[:10]}</td>
        </tr>"""
    st.markdown(f"""
    <div class="tbl-wrap"><table>
      <thead><tr><th>ID</th><th>Title</th><th>Type</th><th>Created</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>""", unsafe_allow_html=True)


def show():
    init_page_state(PAGE_KEY)
    page_header("📋", "Ad Master", "Global ad formats and platforms — read-only reference data")

    fc1, fc2, fc3 = st.columns([3, 1, 0.5])
    with fc2: type_f = st.selectbox("Type", ["All", "ad_format", "ad_platform"], label_visibility="collapsed")
    with fc3:
        if st.button("⟳", use_container_width=True):
            st.session_state[PAGE_KEY] = 1
            st.rerun()

    params = {}
    if type_f != "All": params["type"] = type_f

    cur_page = st.session_state.get(PAGE_KEY, 1)

    with st.spinner("Loading ad master…"):
        result = UserAPIClient.get("/ad-master", params=params)

    if not result["success"]:
        toast_error(f"Failed to load: {result.get('error')}")
        st.error(f"Error: {result.get('error')}")
        return

    all_data = get_items(result["data"])
    total    = len(all_data)
    start    = (cur_page - 1) * PAGE_SIZE
    data     = all_data[start: start + PAGE_SIZE]

    if not data:
        empty_state("📋", "No ad master entries found", "No ad master data is available.")
        return

    _, ec = st.columns([5, 1])
    with ec: export_csv(all_data, "ad_master.csv")

    _render_table(data)
    render_pagination(PAGE_KEY, total, PAGE_SIZE)

    st.divider()
    st.markdown('<div class="section-label">Ad Master Details</div>', unsafe_allow_html=True)
    titles = [a.get("title", "") for a in data]
    sel_t  = st.selectbox("Select entry", titles, label_visibility="collapsed", key="user_sel_admaster")
    sel    = next((a for a in data if a.get("title") == sel_t), None)

    if sel:
        st.markdown(f"""
        <div class="info-card">
            <div class="info-row"><span class="info-key">ID</span><span class="info-value mono">{sel.get('id','')}</span></div>
            <div class="info-row"><span class="info-key">Title</span><span class="info-value">{sel.get('title','')}</span></div>
            <div class="info-row"><span class="info-key">Type</span><span class="info-value">{status_badge(sel.get('type',''))}</span></div>
            <div class="info-row"><span class="info-key">Created</span><span class="info-value">{str(sel.get('created_at','—'))[:10]}</span></div>
        </div>""", unsafe_allow_html=True)
