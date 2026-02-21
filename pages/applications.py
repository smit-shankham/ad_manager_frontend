"""Applications management — CRUD with pagination, dialogs, and CSV export."""

import streamlit as st
from utils.api_client import APIClient
from utils.config import (
    page_header, get_items, get_total, status_badge, mono, empty_state,
    toast_warning, toast_info, render_pagination, export_csv, init_page_state, PAGE_SIZE,
    show_response_dialog,
)

PAGE_KEY = "page_apps"


@st.dialog("Confirm Application Deletion")
def _delete_application_dialog():
    target = st.session_state.get("delete_app_target", {})
    app_id = str(target.get("id", "")).strip()
    app_name = str(target.get("name", "")).strip() or app_id

    if not app_id:
        st.warning("No application selected for deletion.")
        if st.button("Close", use_container_width=True, key="close_del_app_dialog"):
            st.session_state.deleting_app = False
            st.session_state.pop("delete_app_target", None)
            st.rerun()
        return

    st.markdown("You are about to permanently remove this application.")
    st.markdown(f"**Application:** `{app_name}`")
    st.caption("This action is irreversible and any related configuration may stop working immediately.")
    dc1, dc2 = st.columns(2)
    with dc1:
        if st.button("Delete Application", use_container_width=True, key="confirm_del_app_dialog"):
            r = APIClient.delete(f"/application/{app_id}")
            st.session_state.deleting_app = False
            st.session_state.pop("delete_app_target", None)
            if r["success"]:
                show_response_dialog(
                    True,
                    "Application Deleted",
                    f"{app_name} has been permanently deleted.",
                )
            else:
                show_response_dialog(False, "Delete Failed", r.get("error", "Unknown error"))
            st.rerun()
    with dc2:
        if st.button("Keep Application", use_container_width=True, key="cancel_del_app_dialog"):
            st.session_state.deleting_app = False
            st.session_state.pop("delete_app_target", None)
            st.rerun()


def _load_users():
    r = APIClient.get("/user")
    if r["success"]:
        return [(u.get("email", ""), u.get("id", "")) for u in get_items(r["data"])]
    return []


def _user_email_map(user_opts):
    return {uid: email for email, uid in user_opts}


def _render_list(data: list, email_map: dict):
    st.markdown('<div class="section-label">Applications List</div>', unsafe_allow_html=True)
    h1, h2, h3, h4, h5, h6, h7, h8, h9, h10 = st.columns([1.7, 1.6, 1.6, 1, 1, 1.5, 1, 0.45, 0.45, 0.45])
    with h1: st.caption("ID")
    with h2: st.caption("Name")
    with h3: st.caption("Package")
    with h4: st.caption("Platform")
    with h5: st.caption("Status")
    with h6: st.caption("Assigned To")
    with h7: st.caption("Launch")
    with h8: st.caption("Edit")
    with h9: st.caption("Key")
    with h10: st.caption("Delete")

    for a in data:
        app_id = str(a.get("id", ""))
        assign_id = str(a.get("assign_by", ""))
        assign_label = email_map.get(assign_id, assign_id or "—")
        c1, c2, c3, c4, c5, c6, c7, c8, c9, c10 = st.columns([1.7, 1.6, 1.6, 1, 1, 1.5, 1, 0.45, 0.45, 0.45])
        with c1: st.markdown(mono(app_id), unsafe_allow_html=True)
        with c2: st.markdown(f"**{a.get('name', '—')}**")
        with c3: st.markdown(a.get("package_name") or "—")
        with c4: st.markdown(status_badge(a.get("type", "")), unsafe_allow_html=True)
        with c5: st.markdown(status_badge(a.get("status", "")), unsafe_allow_html=True)
        with c6: st.markdown(assign_label)
        with c7: st.markdown(f"`{str(a.get('launch_date') or '—')[:10]}`")
        with c8:
            if st.button("✏️", key=f"edit_app_{app_id}", use_container_width=True, help="Edit application"):
                st.session_state.selected_app_id = app_id
                st.session_state.editing_app = True
                st.session_state.resetting_key = False
                st.session_state.deleting_app = False
        with c9:
            if st.button("🔑", key=f"reset_app_{app_id}", use_container_width=True, help="Reset API key"):
                st.session_state.selected_app_id = app_id
                st.session_state.resetting_key = True
                st.session_state.editing_app = False
                st.session_state.deleting_app = False
        with c10:
            if st.button("🗑️", key=f"delete_app_{app_id}", use_container_width=True, help="Delete application"):
                st.session_state.selected_app_id = app_id
                st.session_state.delete_app_target = {
                    "id": app_id,
                    "name": str(a.get("name", "")),
                }
                st.session_state.deleting_app = True
                st.session_state.editing_app = False
                st.session_state.resetting_key = False
        st.divider()


def show():
    init_page_state(PAGE_KEY)
    page_header("📱", "Applications", "Manage registered mobile and web applications")

    tab_list, tab_create = st.tabs(["  All Applications  ", "  Create Application  "])

    with tab_list:
        fc1, fc2, fc3, fc4 = st.columns([2, 1, 1, 0.5])
        with fc1: search = st.text_input("Search", placeholder="Search by name…",  label_visibility="collapsed")
        with fc2: type_f = st.selectbox("Type",   ["All", "android", "ios"],        label_visibility="collapsed")
        with fc3: stat_f = st.selectbox("Status", ["All", "active", "inactive"],    label_visibility="collapsed")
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
            result    = APIClient.get("/application", params=params)
            user_opts = _load_users()

        email_map = _user_email_map(user_opts)

        if not result["success"]:
            show_response_dialog(False, "Failed to Load", result.get("error", "Unknown error"))
            return

        data  = get_items(result["data"])
        total = get_total(result["data"]) or len(data)

        if not data:
            empty_state("📱", "No applications found", "Create your first application to get started.")
        else:
            _, ec = st.columns([5, 1])
            with ec: export_csv(data, "applications.csv")

            _render_list(data, email_map)
            if st.session_state.get("deleting_app"):
                _delete_application_dialog()
            render_pagination(PAGE_KEY, total, PAGE_SIZE)
            sel = next((a for a in data if str(a.get("id", "")) == str(st.session_state.get("selected_app_id", ""))), None)

            if sel:
                st.markdown('<div class="section-label">Selected Application</div>', unsafe_allow_html=True)
                assign_id    = str(sel.get("assign_by", ""))
                assign_label = email_map.get(assign_id, assign_id)

                st.markdown(f"""
                <div class="info-card" style="margin-bottom:1rem">
                    <div class="info-row"><span class="info-key">ID</span><span class="info-value mono">{sel.get('id','')}</span></div>
                    <div class="info-row"><span class="info-key">Name</span><span class="info-value">{sel.get('name','')}</span></div>
                    <div class="info-row"><span class="info-key">Package</span><span class="info-value mono">{sel.get('package_name') or '—'}</span></div>
                    <div class="info-row"><span class="info-key">Platform</span><span class="info-value">{status_badge(sel.get('type',''))}</span></div>
                    <div class="info-row"><span class="info-key">Status</span><span class="info-value">{status_badge(sel.get('status',''))}</span></div>
                    <div class="info-row"><span class="info-key">Assigned To</span><span class="info-value">{assign_label}</span></div>
                    <div class="info-row"><span class="info-key">Launch Date</span><span class="info-value">{str(sel.get('launch_date') or '—')[:10]}</span></div>
                    <div class="info-row"><span class="info-key">Note</span><span class="info-value">{sel.get('note') or '—'}</span></div>
                </div>""", unsafe_allow_html=True)

                # ── Edit ──────────────────────────────────────────────────────
                if st.session_state.get("editing_app"):
                    st.divider()
                    st.markdown('<div class="section-label">Edit Application</div>', unsafe_allow_html=True)
                    with st.form("edit_app_form"):
                        c1, c2 = st.columns(2)
                        with c1:
                            new_name   = st.text_input("Name",         placeholder="Leave blank to keep")
                            new_type   = st.selectbox("Type",          ["", "android", "ios"])
                            new_pkg    = st.text_input("Package Name", placeholder="com.example.app")
                        with c2:
                            new_status = st.selectbox("Status",        ["", "active", "inactive"])
                            new_note   = st.text_area("Note",          height=100)
                            if user_opts:
                                user_labels  = [e for e, _ in user_opts]
                                cur_email    = email_map.get(assign_id, "")
                                default_idx  = (["— keep current —"] + user_labels).index(cur_email) if cur_email in user_labels else 0
                                sel_user_lbl = st.selectbox("Assign To", ["— keep current —"] + user_labels, index=default_idx)
                            else:
                                sel_user_lbl = None

                        if st.form_submit_button("Save Changes", use_container_width=True):
                            payload = {}
                            if new_name:   payload["name"]         = new_name
                            if new_type:   payload["type"]         = new_type
                            if new_status: payload["status"]       = new_status
                            if new_pkg:    payload["package_name"] = new_pkg
                            if new_note:   payload["note"]         = new_note
                            if sel_user_lbl and sel_user_lbl != "— keep current —":
                                uid = next((i for e, i in user_opts if e == sel_user_lbl), None)
                                if uid: payload["assign_by"] = uid
                            if not payload:
                                toast_warning("No changes provided.")
                            else:
                                r = APIClient.put(f"/application/{sel.get('id')}", payload)
                                st.session_state.editing_app = False
                                if r["success"]:
                                    show_response_dialog(
                                        True, "Application Updated",
                                        f"{sel.get('name')} has been updated successfully.",
                                        details={k: str(v) for k, v in payload.items()},
                                    )
                                else:
                                    show_response_dialog(False, "Update Failed", r.get("error", "Unknown error"))

                # ── Reset API Key ──────────────────────────────────────────────
                if st.session_state.get("resetting_key"):
                    st.divider()
                    toast_info("This will invalidate the current API key immediately.")
                    st.info("🔑 A new API key will be generated. The old key will stop working immediately.")
                    rc1, rc2 = st.columns(2)
                    with rc1:
                        if st.button("Confirm Reset", use_container_width=True, key="confirm_reset"):
                            r = APIClient.post(f"/application/{sel.get('id')}/resetapikey", {})
                            st.session_state.resetting_key = False
                            if r["success"]:
                                new_key = r["data"].get("data", {}).get("api_key", "")
                                show_response_dialog(
                                    True, "API Key Reset",
                                    "A new API key has been generated. Copy it now — it won't be shown again.",
                                    details={"New API Key": new_key},
                                )
                            else:
                                show_response_dialog(False, "Reset Failed", r.get("error", "Unknown error"))
                    with rc2:
                        if st.button("Cancel", use_container_width=True, key="cancel_reset"):
                            st.session_state.resetting_key = False
                            st.rerun()

    with tab_create:
        st.markdown('<div class="section-label">New Application</div>', unsafe_allow_html=True)
        user_opts = _load_users()
        with st.form("create_app_form"):
            c1, c2 = st.columns(2)
            with c1:
                name         = st.text_input("Application Name", placeholder="My App")
                app_type     = st.selectbox("Platform", ["android", "ios"])
                package_name = st.text_input("Package Name", placeholder="com.company.app")
            with c2:
                status      = st.selectbox("Status", ["active", "inactive"])
                note        = st.text_area("Note", height=100)
                launch_date = st.date_input("Launch Date", value=None)

            if user_opts:
                user_labels = [e for e, _ in user_opts]
                sel_user    = st.selectbox("Assign To (User)", user_labels)
                assign_id   = next((i for e, i in user_opts if e == sel_user), None)
            else:
                assign_id = st.text_input("Assign To (User UUID)")

            if st.form_submit_button("Create Application", use_container_width=True):
                if not name or not assign_id:
                    show_response_dialog(False, "Validation Error", "Application name and assigned user are required.")
                else:
                    payload = {"name": name, "type": app_type, "status": status, "assign_by": assign_id}
                    if package_name: payload["package_name"] = package_name
                    if note:         payload["note"]         = note
                    if launch_date:  payload["launch_date"]  = str(launch_date)
                    r = APIClient.post("/application", payload)
                    if r["success"]:
                        data_out = r.get("data", {}).get("data", {})
                        show_response_dialog(
                            True, "Application Created",
                            f"{name} has been registered successfully.",
                            details={
                                "Name":         name,
                                "Platform":     app_type,
                                "Status":       status,
                                "Assigned To":  sel_user if user_opts else assign_id,
                                "ID":           str(data_out.get("id", "")),
                            },
                        )
                    else:
                        show_response_dialog(False, "Create Failed", r.get("error", "Unknown error"))
