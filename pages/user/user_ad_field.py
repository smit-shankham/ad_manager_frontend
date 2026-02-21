"""User-side Ad Field — read-only view filtered to user's assigned applications."""

import streamlit as st
from utils.api_client import UserAPIClient
from utils.config import (
    page_header, get_items, badge, mono, empty_state,
    toast_error, render_pagination, export_csv, init_page_state, PAGE_SIZE,
)

PAGE_KEY    = "user_page_adfield"
FIELD_TYPES = ["radio", "dropdown", "input", "textfield", "checkbox"]


def _field_badge(t: str) -> str:
    colors = {"radio": "blue", "dropdown": "purple", "input": "green", "textfield": "amber", "checkbox": "blue"}
    return badge(t.capitalize(), colors.get(t, "gray"))


def _render_table(data: list):
    rows = ""
    for a in data:
        rows += f"""
        <tr>
            <td>{mono(a.get('id',''))}</td>
            <td>{mono(a.get('app_id',''))}</td>
            <td>{mono(a.get('ad_type_id',''))}</td>
            <td>{_field_badge(a.get('type',''))}</td>
            <td>{a.get('value') or '—'}</td>
            <td class="mono">{str(a.get('created_at','—'))[:10]}</td>
        </tr>"""
    st.markdown(f"""
    <div class="tbl-wrap"><table>
      <thead><tr>
        <th>ID</th><th>App ID</th><th>Ad Type ID</th><th>Type</th><th>Value</th><th>Created</th>
      </tr></thead>
      <tbody>{rows}</tbody>
    </table></div>""", unsafe_allow_html=True)


def show():
    init_page_state(PAGE_KEY)
    page_header("📝", "Ad Fields", "Ad fields linked to your assigned applications — read-only view")

    fc1, fc2, fc3 = st.columns([3, 1, 0.5])
    with fc2: type_f = st.selectbox("Type", ["All"] + FIELD_TYPES, label_visibility="collapsed")
    with fc3:
        if st.button("⟳", use_container_width=True):
            st.session_state[PAGE_KEY] = 1
            st.rerun()

    params = {}
    if type_f != "All": params["type"] = type_f

    cur_page = st.session_state.get(PAGE_KEY, 1)

    with st.spinner("Loading ad fields…"):
        result = UserAPIClient.get("/ad-field", params=params)

    if not result["success"]:
        toast_error(f"Failed to load: {result.get('error')}")
        st.error(f"Error: {result.get('error')}")
        return

    all_data = get_items(result["data"])
    total    = len(all_data)
    start    = (cur_page - 1) * PAGE_SIZE
    data     = all_data[start: start + PAGE_SIZE]

    if not data:
        empty_state("📝", "No ad fields found", "No ad fields are linked to your assigned applications.")
        return

    _, ec = st.columns([5, 1])
    with ec: export_csv(all_data, "ad_fields.csv")

    _render_table(data)
    render_pagination(PAGE_KEY, total, PAGE_SIZE)

    st.divider()
    st.markdown('<div class="section-label">Ad Field Details</div>', unsafe_allow_html=True)
    ids    = [str(a.get("id", "")) for a in data]
    sel_id = st.selectbox("Select by ID", ids, label_visibility="collapsed", key="user_sel_adfield")
    sel    = next((a for a in data if str(a.get("id")) == sel_id), None)

    if sel:
        st.markdown(f"""
        <div class="info-card">
            <div class="info-row"><span class="info-key">ID</span><span class="info-value mono">{sel.get('id','')}</span></div>
            <div class="info-row"><span class="info-key">App ID</span><span class="info-value mono">{sel.get('app_id','')}</span></div>
            <div class="info-row"><span class="info-key">Ad Type ID</span><span class="info-value mono">{sel.get('ad_type_id','')}</span></div>
            <div class="info-row"><span class="info-key">Field Type</span><span class="info-value">{_field_badge(sel.get('type',''))}</span></div>
            <div class="info-row"><span class="info-key">Value</span><span class="info-value">{sel.get('value') or '—'}</span></div>
            <div class="info-row"><span class="info-key">Created</span><span class="info-value">{str(sel.get('created_at','—'))[:10]}</span></div>
        </div>""", unsafe_allow_html=True)
