"""Ad Master management — CRUD with pagination, dialogs, and CSV export."""

import streamlit as st
from utils.api_client import APIClient
from utils.config import (
    page_header, get_items, status_badge, mono, empty_state,
    toast_warning, render_pagination, export_csv, init_page_state, PAGE_SIZE,
    show_response_dialog,
)

PAGE_KEY = "page_admaster"


@st.dialog("Confirm Entry Deletion")
def _delete_entry_dialog():
    target = st.session_state.get("delete_am_target", {})
    entry_id = str(target.get("id", "")).strip()
    title = str(target.get("title", "")).strip() or entry_id

    if not entry_id:
        st.warning("No entry selected for deletion.")
        if st.button("Close", use_container_width=True, key="close_del_am_dialog"):
            st.session_state.deleting_am = False
            st.session_state.pop("delete_am_target", None)
            st.rerun()
        return

    st.markdown("You are about to permanently remove this ad master entry.")
    st.markdown(f"**Entry:** `{title}`")
    st.caption("This action is irreversible.")
    dc1, dc2 = st.columns(2)
    with dc1:
        if st.button("Delete Entry", use_container_width=True, key="confirm_del_am_dialog"):
            r = APIClient.delete(f"/admaster/{entry_id}")
            st.session_state.deleting_am = False
            st.session_state.pop("delete_am_target", None)
            if r["success"]:
                show_response_dialog(
                    True,
                    "Entry Deleted",
                    f"'{title}' has been permanently deleted.",
                )
            else:
                show_response_dialog(False, "Delete Failed", r.get("error", "Unknown error"))
            st.rerun()
    with dc2:
        if st.button("Keep Entry", use_container_width=True, key="cancel_del_am_dialog"):
            st.session_state.deleting_am = False
            st.session_state.pop("delete_am_target", None)
            st.rerun()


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


def _render_list(data: list):
    st.markdown('<div class="section-label">Entries List</div>', unsafe_allow_html=True)
    h1, h2, h3, h4, h5, h6 = st.columns([2.2, 2.2, 1.3, 1.2, 0.6, 0.6])
    with h1: st.caption("ID")
    with h2: st.caption("Title")
    with h3: st.caption("Type")
    with h4: st.caption("Created")
    with h5: st.caption("Edit")
    with h6: st.caption("Delete")

    for a in data:
        entry_id = str(a.get("id", ""))
        c1, c2, c3, c4, c5, c6 = st.columns([2.2, 2.2, 1.3, 1.2, 0.6, 0.6])
        with c1: st.markdown(mono(entry_id), unsafe_allow_html=True)
        with c2: st.markdown(f"**{a.get('title', '—')}**")
        with c3: st.markdown(status_badge(a.get("type", "")), unsafe_allow_html=True)
        with c4: st.markdown(f"`{str(a.get('created_at', '—'))[:10]}`")
        with c5:
            if st.button("✏️", key=f"edit_am_{entry_id}", use_container_width=True, help="Edit entry"):
                st.session_state.selected_am_id = entry_id
                st.session_state.editing_am = True
                st.session_state.deleting_am = False
        with c6:
            if st.button("🗑️", key=f"delete_am_{entry_id}", use_container_width=True, help="Delete entry"):
                st.session_state.selected_am_id = entry_id
                st.session_state.delete_am_target = {
                    "id": entry_id,
                    "title": str(a.get("title", "")),
                }
                st.session_state.deleting_am = True
                st.session_state.editing_am = False
        st.divider()


def show():
    init_page_state(PAGE_KEY)
    page_header("📋", "Ad Master", "Manage ad formats and ad platforms")

    tab_list, tab_create = st.tabs(["  All Entries  ", "  Create Entry  "])

    with tab_list:
        fc1, fc2, fc3 = st.columns([2, 1, 0.5])
        with fc1: search = st.text_input("Search", placeholder="Filter by title…",             label_visibility="collapsed")
        with fc2: type_f = st.selectbox("Type",   ["All", "ad_format", "ad_platform"],         label_visibility="collapsed")
        with fc3:
            if st.button("⟳", use_container_width=True):
                st.session_state[PAGE_KEY] = 1
                st.rerun()

        cur_page = st.session_state.get(PAGE_KEY, 1)
        params = {}
        if type_f != "All": params["type"] = type_f

        with st.spinner("Loading…"):
            result = APIClient.get("/admaster", params=params)

        if not result["success"]:
            show_response_dialog(False, "Failed to Load", result.get("error", "Unknown error"))
            return

        all_data = get_items(result["data"])
        if search:
            all_data = [a for a in all_data if search.lower() in a.get("title", "").lower()]

        total = len(all_data)
        start = (cur_page - 1) * PAGE_SIZE
        data  = all_data[start: start + PAGE_SIZE]

        if not data:
            empty_state("📋", "No entries found", "Try adjusting filters or create a new entry.")
        else:
            _, ec = st.columns([5, 1])
            with ec: export_csv(all_data, "ad_master.csv")

            _render_list(data)
            if st.session_state.get("deleting_am"):
                _delete_entry_dialog()
            render_pagination(PAGE_KEY, total, PAGE_SIZE)

            sel = next((a for a in data if str(a.get("id", "")) == str(st.session_state.get("selected_am_id", ""))), None)

            if sel:
                st.markdown('<div class="section-label">Selected Entry</div>', unsafe_allow_html=True)
                st.markdown(f"""
                <div class="info-card" style="margin-bottom:1rem">
                    <div class="info-row"><span class="info-key">ID</span><span class="info-value mono">{sel.get('id','')}</span></div>
                    <div class="info-row"><span class="info-key">Title</span><span class="info-value">{sel.get('title','')}</span></div>
                    <div class="info-row"><span class="info-key">Type</span><span class="info-value">{status_badge(sel.get('type',''))}</span></div>
                </div>""", unsafe_allow_html=True)

                if st.session_state.get("editing_am"):
                    st.divider()
                    with st.form("edit_am_form"):
                        new_title = st.text_input("New Title", value=sel.get("title", ""))
                        if st.form_submit_button("Save", use_container_width=True):
                            if not new_title:
                                toast_warning("Title is required.")
                            else:
                                r = APIClient.put(f"/admaster/{sel.get('id')}", {"title": new_title})
                                st.session_state.editing_am = False
                                if r["success"]:
                                    show_response_dialog(
                                        True, "Entry Updated",
                                        "Ad master entry has been updated successfully.",
                                        details={"Title": new_title, "Type": sel.get("type", "")},
                                    )
                                else:
                                    show_response_dialog(False, "Update Failed", r.get("error", "Unknown error"))

    with tab_create:
        st.markdown('<div class="section-label">New Entry</div>', unsafe_allow_html=True)
        with st.form("create_am_form"):
            c1, c2 = st.columns(2)
            with c1: title   = st.text_input("Title", placeholder="e.g. Banner, Google Ads")
            with c2: ad_type = st.selectbox("Type", ["ad_format", "ad_platform"])
            if st.form_submit_button("Create Entry", use_container_width=True):
                if not title:
                    show_response_dialog(False, "Validation Error", "Title is required.")
                else:
                    r = APIClient.post("/admaster", {"title": title, "type": ad_type})
                    if r["success"]:
                        data_out = r.get("data", {}).get("data", {})
                        show_response_dialog(
                            True, "Entry Created",
                            f"'{title}' has been added to Ad Master.",
                            details={"Title": title, "Type": ad_type, "ID": str(data_out.get("id", ""))},
                        )
                    else:
                        show_response_dialog(False, "Create Failed", r.get("error", "Unknown error"))
