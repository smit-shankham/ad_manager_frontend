"""User-side Ad Type — read-only view filtered to user's assigned applications."""

import streamlit as st
from utils.api_client import UserAPIClient
from utils.config import (
    page_header, get_items, status_badge, mono, empty_state,
    toast_error, render_pagination, export_csv, init_page_state, PAGE_SIZE,
)

PAGE_KEY = "user_page_adtype"


def _render_table(data: list):
    rows = ""
    for a in data:
        rows += f"""
        <tr>
            <td>{mono(a.get('id',''))}</td>
            <td>{mono(a.get('app_id',''))}</td>
            <td>{mono(a.get('ad_format_id',''))}</td>
            <td>{mono(a.get('ad_platform_id',''))}</td>
            <td>{status_badge(a.get('status',''))}</td>
            <td class="mono">{str(a.get('created_at','—'))[:10]}</td>
        </tr>"""
    st.markdown(f"""
    <div class="tbl-wrap"><table>
      <thead><tr>
        <th>ID</th><th>App ID</th><th>Format ID</th><th>Platform ID</th><th>Status</th><th>Created</th>
      </tr></thead>
      <tbody>{rows}</tbody>
    </table></div>""", unsafe_allow_html=True)


def show():
    init_page_state(PAGE_KEY)
    page_header("🏷️", "Ad Types", "Ad types linked to your assigned applications — read-only view")

    fc1, fc2, fc3 = st.columns([3, 1, 0.5])
    with fc2: stat_f = st.selectbox("Status", ["All", "active", "inactive"], label_visibility="collapsed")
    with fc3:
        if st.button("⟳", use_container_width=True):
            st.session_state[PAGE_KEY] = 1
            st.rerun()

    params = {}
    if stat_f != "All": params["status"] = stat_f

    cur_page = st.session_state.get(PAGE_KEY, 1)

    with st.spinner("Loading ad types…"):
        result = UserAPIClient.get("/ad-type", params=params)

    if not result["success"]:
        toast_error(f"Failed to load: {result.get('error')}")
        st.error(f"Error: {result.get('error')}")
        return

    all_data = get_items(result["data"])
    total    = len(all_data)
    start    = (cur_page - 1) * PAGE_SIZE
    data     = all_data[start: start + PAGE_SIZE]

    if not data:
        empty_state("🏷️", "No ad types found", "No ad types are linked to your assigned applications.")
        return

    _, ec = st.columns([5, 1])
    with ec: export_csv(all_data, "ad_types.csv")

    _render_table(data)
    render_pagination(PAGE_KEY, total, PAGE_SIZE)

    st.divider()
    st.markdown('<div class="section-label">Ad Type Details</div>', unsafe_allow_html=True)
    ids    = [str(a.get("id", "")) for a in data]
    sel_id = st.selectbox("Select by ID", ids, label_visibility="collapsed", key="user_sel_adtype")
    sel    = next((a for a in data if str(a.get("id")) == sel_id), None)

    if sel:
        st.markdown(f"""
        <div class="info-card">
            <div class="info-row"><span class="info-key">ID</span><span class="info-value mono">{sel.get('id','')}</span></div>
            <div class="info-row"><span class="info-key">App ID</span><span class="info-value mono">{sel.get('app_id','')}</span></div>
            <div class="info-row"><span class="info-key">Ad Format ID</span><span class="info-value mono">{sel.get('ad_format_id','')}</span></div>
            <div class="info-row"><span class="info-key">Ad Platform ID</span><span class="info-value mono">{sel.get('ad_platform_id','')}</span></div>
            <div class="info-row"><span class="info-key">Status</span><span class="info-value">{status_badge(sel.get('status',''))}</span></div>
            <div class="info-row"><span class="info-key">Created</span><span class="info-value">{str(sel.get('created_at','—'))[:10]}</span></div>
        </div>""", unsafe_allow_html=True)
