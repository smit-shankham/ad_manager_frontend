"""Ad Type management — CRUD with pagination, dialogs, and CSV export."""

import streamlit as st
from utils.api_client import APIClient
from utils.config import (
    page_header, get_items, status_badge, mono, empty_state,
    render_pagination, export_csv, init_page_state, PAGE_SIZE,
    show_response_dialog,
)

PAGE_KEY = "page_adtype"


@st.dialog("Confirm Ad Type Deletion")
def _delete_ad_type_dialog():
    target = st.session_state.get("delete_at_target", {})
    ad_type_id = str(target.get("id", "")).strip()

    if not ad_type_id:
        st.warning("No ad type selected for deletion.")
        if st.button("Close", use_container_width=True, key="close_del_at_dialog"):
            st.session_state.deleting_at = False
            st.session_state.pop("delete_at_target", None)
            st.rerun()
        return

    st.markdown("You are about to permanently remove this ad type.")
    st.markdown(f"**Ad Type ID:** `{ad_type_id}`")
    st.caption("This action is irreversible.")
    dc1, dc2 = st.columns(2)
    with dc1:
        if st.button("Delete Ad Type", use_container_width=True, key="confirm_del_at_dialog"):
            r = APIClient.delete(f"/adtype/{ad_type_id}")
            st.session_state.deleting_at = False
            st.session_state.pop("delete_at_target", None)
            if r["success"]:
                show_response_dialog(
                    True,
                    "Ad Type Deleted",
                    "The ad type has been permanently deleted.",
                    details={"Deleted ID": ad_type_id},
                )
            else:
                show_response_dialog(False, "Delete Failed", r.get("error", "Unknown error"))
            st.rerun()
    with dc2:
        if st.button("Keep Ad Type", use_container_width=True, key="cancel_del_at_dialog"):
            st.session_state.deleting_at = False
            st.session_state.pop("delete_at_target", None)
            st.rerun()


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


def _render_list(data: list):
    st.markdown('<div class="section-label">Ad Types List</div>', unsafe_allow_html=True)
    h1, h2, h3, h4, h5, h6, h7, h8 = st.columns([1.7, 1.7, 1.7, 1.7, 1.2, 1.2, 0.6, 0.6])
    with h1: st.caption("ID")
    with h2: st.caption("App ID")
    with h3: st.caption("Format ID")
    with h4: st.caption("Platform ID")
    with h5: st.caption("Status")
    with h6: st.caption("Created")
    with h7: st.caption("Edit")
    with h8: st.caption("Delete")

    for a in data:
        ad_type_id = str(a.get("id", ""))
        c1, c2, c3, c4, c5, c6, c7, c8 = st.columns([1.7, 1.7, 1.7, 1.7, 1.2, 1.2, 0.6, 0.6])
        with c1: st.markdown(mono(ad_type_id), unsafe_allow_html=True)
        with c2: st.markdown(mono(a.get("app_id", "")), unsafe_allow_html=True)
        with c3: st.markdown(mono(a.get("ad_format_id", "")), unsafe_allow_html=True)
        with c4: st.markdown(mono(a.get("ad_platform_id", "")), unsafe_allow_html=True)
        with c5: st.markdown(status_badge(a.get("status", "")), unsafe_allow_html=True)
        with c6: st.markdown(f"`{str(a.get('created_at', '—'))[:10]}`")
        with c7:
            if st.button("✏️", key=f"edit_at_{ad_type_id}", use_container_width=True, help="Edit status"):
                st.session_state.selected_at_id = ad_type_id
                st.session_state.editing_at = True
                st.session_state.deleting_at = False
        with c8:
            if st.button("🗑️", key=f"delete_at_{ad_type_id}", use_container_width=True, help="Delete ad type"):
                st.session_state.selected_at_id = ad_type_id
                st.session_state.delete_at_target = {"id": ad_type_id}
                st.session_state.deleting_at = True
                st.session_state.editing_at = False
        st.divider()


def _load_masters(t: str):
    r = APIClient.get("/admaster", params={"type": t})
    if r["success"]:
        return [(a.get("title", ""), a.get("id", "")) for a in get_items(r["data"])]
    return []


def _load_apps():
    r = APIClient.get("/application")
    if r["success"]:
        return [(a.get("name", ""), a.get("id", "")) for a in get_items(r["data"])]
    return []


def show():
    init_page_state(PAGE_KEY)
    page_header("🏷️", "Ad Type", "Link applications with ad formats and platforms")

    tab_list, tab_create = st.tabs(["  All Ad Types  ", "  Create Ad Type  "])

    with tab_list:
        fc1, fc2, fc3 = st.columns([3, 1, 0.5])
        with fc2: stat_f = st.selectbox("Status", ["All", "active", "inactive"], label_visibility="collapsed")
        with fc3:
            if st.button("⟳", use_container_width=True):
                st.session_state[PAGE_KEY] = 1
                st.rerun()

        cur_page = st.session_state.get(PAGE_KEY, 1)
        params = {}
        if stat_f != "All": params["status"] = stat_f

        with st.spinner("Loading…"):
            result = APIClient.get("/adtype", params=params)

        if not result["success"]:
            show_response_dialog(False, "Failed to Load", result.get("error", "Unknown error"))
            return

        all_data = get_items(result["data"])
        total    = len(all_data)
        start    = (cur_page - 1) * PAGE_SIZE
        data     = all_data[start: start + PAGE_SIZE]

        if not data:
            empty_state("🏷️", "No ad types found", "Create your first ad type to get started.")
        else:
            _, ec = st.columns([5, 1])
            with ec: export_csv(all_data, "ad_types.csv")

            _render_list(data)
            if st.session_state.get("deleting_at"):
                _delete_ad_type_dialog()
            render_pagination(PAGE_KEY, total, PAGE_SIZE)
            sel = next((a for a in data if str(a.get("id", "")) == str(st.session_state.get("selected_at_id", ""))), None)

            if sel:
                st.markdown('<div class="section-label">Selected Ad Type</div>', unsafe_allow_html=True)
                st.markdown(f"""
                <div class="info-card" style="margin-bottom:1rem">
                    <div class="info-row"><span class="info-key">ID</span><span class="info-value mono">{sel.get('id','')}</span></div>
                    <div class="info-row"><span class="info-key">App ID</span><span class="info-value mono">{sel.get('app_id','')}</span></div>
                    <div class="info-row"><span class="info-key">Format ID</span><span class="info-value mono">{sel.get('ad_format_id','')}</span></div>
                    <div class="info-row"><span class="info-key">Platform ID</span><span class="info-value mono">{sel.get('ad_platform_id','')}</span></div>
                    <div class="info-row"><span class="info-key">Status</span><span class="info-value">{status_badge(sel.get('status',''))}</span></div>
                </div>""", unsafe_allow_html=True)

                if st.session_state.get("editing_at"):
                    st.divider()
                    with st.form("edit_at_form"):
                        new_status = st.selectbox("Status", ["active", "inactive"],
                                                  index=0 if sel.get("status") == "active" else 1)
                        if st.form_submit_button("Save", use_container_width=True):
                            r = APIClient.put(f"/adtype/{sel.get('id')}", {"status": new_status})
                            st.session_state.editing_at = False
                            if r["success"]:
                                show_response_dialog(
                                    True, "Ad Type Updated",
                                    "Status has been updated successfully.",
                                    details={"ID": str(sel.get("id", "")), "New Status": new_status},
                                )
                            else:
                                show_response_dialog(False, "Update Failed", r.get("error", "Unknown error"))

    with tab_create:
        st.markdown('<div class="section-label">New Ad Type</div>', unsafe_allow_html=True)
        apps    = _load_apps()
        formats = _load_masters("ad_format")
        plats   = _load_masters("ad_platform")

        with st.form("create_at_form"):
            c1, c2 = st.columns(2)
            with c1:
                if apps:
                    app_lbl = st.selectbox("Application", [n for n, _ in apps])
                    app_id  = next((i for n, i in apps if n == app_lbl), None)
                else:
                    app_lbl = None
                    app_id  = st.text_input("App ID (UUID)")
                if formats:
                    fmt_lbl = st.selectbox("Ad Format", [n for n, _ in formats])
                    fmt_id  = next((i for n, i in formats if n == fmt_lbl), None)
                else:
                    fmt_lbl = None
                    fmt_id  = st.text_input("Ad Format ID (UUID)")
            with c2:
                if plats:
                    plat_lbl = st.selectbox("Ad Platform", [n for n, _ in plats])
                    plat_id  = next((i for n, i in plats if n == plat_lbl), None)
                else:
                    plat_lbl = None
                    plat_id  = st.text_input("Ad Platform ID (UUID)")
                status = st.selectbox("Status", ["active", "inactive"])

            if st.form_submit_button("Create Ad Type", use_container_width=True):
                if not app_id or not fmt_id or not plat_id:
                    show_response_dialog(False, "Validation Error", "Application, Ad Format and Ad Platform are all required.")
                else:
                    r = APIClient.post("/adtype", {
                        "app_id": app_id, "ad_format_id": fmt_id,
                        "ad_platform_id": plat_id, "status": status,
                    })
                    if r["success"]:
                        data_out = r.get("data", {}).get("data", {})
                        show_response_dialog(
                            True, "Ad Type Created",
                            "New ad type has been linked successfully.",
                            details={
                                "Application":   app_lbl or app_id,
                                "Ad Format":     fmt_lbl or fmt_id,
                                "Ad Platform":   plat_lbl or plat_id,
                                "Status":        status,
                                "ID":            str(data_out.get("id", "")),
                            },
                        )
                    else:
                        show_response_dialog(False, "Create Failed", r.get("error", "Unknown error"))
