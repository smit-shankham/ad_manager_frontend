"""Users management — CRUD with pagination, dialogs, and CSV export."""

import streamlit as st
from utils.api_client import APIClient
from utils.config import (
    page_header, get_items, get_total, status_badge, mono, empty_state,
    toast_warning, render_pagination, export_csv, init_page_state, PAGE_SIZE,
    show_response_dialog,
)

PAGE_KEY = "page_users"


@st.dialog("Confirm User Deletion")
def _delete_user_dialog():
    target = st.session_state.get("delete_user_target", {})
    user_id = str(target.get("id", "")).strip()
    email = str(target.get("email", "")).strip() or user_id

    if not user_id:
        st.warning("No user selected for deletion.")
        if st.button("Close", use_container_width=True, key="close_del_user_dialog"):
            st.session_state.deleting_user = False
            st.session_state.pop("delete_user_target", None)
            st.rerun()
        return

    st.markdown("You are about to permanently remove this user account.")
    st.markdown(f"**User:** `{email}`")
    st.caption("This action is irreversible and will remove access for this account immediately.")
    dc1, dc2 = st.columns(2)
    with dc1:
        if st.button("Delete User", use_container_width=True, key="confirm_del_user_dialog"):
            r = APIClient.delete(f"/user/{user_id}")
            st.session_state.deleting_user = False
            st.session_state.pop("delete_user_target", None)
            if r["success"]:
                show_response_dialog(
                    True,
                    "User Deleted",
                    f"{email} has been permanently deleted.",
                )
            else:
                show_response_dialog(False, "Delete Failed", r.get("error", "Unknown error"))
            st.rerun()
    with dc2:
        if st.button("Keep User", use_container_width=True, key="cancel_del_user_dialog"):
            st.session_state.deleting_user = False
            st.session_state.pop("delete_user_target", None)
            st.rerun()


def _render_user_list(data: list):
    st.markdown('<div class="section-label">Users List</div>', unsafe_allow_html=True)

    h1, h2, h3, h4, h5, h6, h7 = st.columns([2.2, 2.6, 1.2, 1.2, 1.1, 0.6, 0.6])
    with h1: st.caption("ID")
    with h2: st.caption("Email")
    with h3: st.caption("Role")
    with h4: st.caption("Status")
    with h5: st.caption("Created")
    with h6: st.caption("Edit")
    with h7: st.caption("Delete")

    for u in data:
        user_id = str(u.get("id", ""))
        c1, c2, c3, c4, c5, c6, c7 = st.columns([2.2, 2.6, 1.2, 1.2, 1.1, 0.6, 0.6])
        with c1:
            st.markdown(mono(user_id), unsafe_allow_html=True)
        with c2:
            st.markdown(f"**{u.get('email', '—')}**")
        with c3:
            st.markdown(status_badge(u.get("role", "")), unsafe_allow_html=True)
        with c4:
            st.markdown(status_badge(u.get("status", "")), unsafe_allow_html=True)
        with c5:
            st.markdown(f"`{str(u.get('created_at', '—'))[:10]}`")
        with c6:
            if st.button("✏️", key=f"edit_user_{user_id}", use_container_width=True, help="Update user"):
                st.session_state.selected_user_id = user_id
                st.session_state.editing_user = True
                st.session_state.deleting_user = False
        with c7:
            if st.button("🗑️", key=f"delete_user_{user_id}", use_container_width=True, help="Delete user"):
                st.session_state.selected_user_id = user_id
                st.session_state.delete_user_target = {
                    "id": user_id,
                    "email": str(u.get("email", "")),
                }
                st.session_state.deleting_user = True
                st.session_state.editing_user = False
        st.divider()


def show():
    init_page_state(PAGE_KEY)
    page_header("👨🏻‍💼", "Users", "Manage admin and user accounts")

    tab_list, tab_create = st.tabs(["  All Users  ", "  Create User  "])

    with tab_list:
        fc1, fc2, fc3, fc4 = st.columns([2, 1, 1, 0.5])
        with fc1: search = st.text_input("Search", placeholder="Search by email…",  label_visibility="collapsed")
        with fc2: role_f = st.selectbox("Role",   ["All", "admin", "user"],          label_visibility="collapsed")
        with fc3: stat_f = st.selectbox("Status", ["All", "active", "inactive"],     label_visibility="collapsed")
        with fc4:
            if st.button("⟳", use_container_width=True):
                st.session_state[PAGE_KEY] = 1
                st.rerun()

        cur_page = st.session_state.get(PAGE_KEY, 1)
        params = {"page": cur_page, "size": PAGE_SIZE}
        if search:          params["search"] = search
        if role_f != "All": params["role"]   = role_f
        if stat_f != "All": params["status"] = stat_f

        with st.spinner("Loading users…"):
            result = APIClient.get("/user", params=params)

        if not result["success"]:
            show_response_dialog(False, "Failed to Load", result.get("error", "Unknown error"))
            return

        data  = get_items(result["data"])
        total = get_total(result["data"]) or len(data)

        if not data:
            empty_state("👨🏻‍💼", "No users found", "Try adjusting the filters or create a new user.")
        else:
            tc1, tc2 = st.columns([5, 1])
            with tc2: export_csv(data, "users.csv")

            _render_user_list(data)
            if st.session_state.get("deleting_user"):
                _delete_user_dialog()
            render_pagination(PAGE_KEY, total, PAGE_SIZE)

            sel = next((u for u in data if str(u.get("id", "")) == str(st.session_state.get("selected_user_id", ""))), None)

            if sel:
                st.markdown('<div class="section-label">Selected User</div>', unsafe_allow_html=True)
                st.markdown(f"""
                <div class="info-card" style="margin-bottom:1rem">
                    <div class="info-row"><span class="info-key">User ID</span><span class="info-value mono">{sel.get('id','')}</span></div>
                    <div class="info-row"><span class="info-key">Email</span><span class="info-value">{sel.get('email','')}</span></div>
                    <div class="info-row"><span class="info-key">Role</span><span class="info-value">{status_badge(sel.get('role',''))}</span></div>
                    <div class="info-row"><span class="info-key">Status</span><span class="info-value">{status_badge(sel.get('status',''))}</span></div>
                </div>""", unsafe_allow_html=True)

                # ── Edit form ──────────────────────────────────────────────────
                if st.session_state.get("editing_user"):
                    st.divider()
                    st.markdown('<div class="section-label">Edit User</div>', unsafe_allow_html=True)
                    with st.form("edit_user_form"):
                        c1, c2 = st.columns(2)
                        with c1:
                            new_email  = st.text_input("New Email",    placeholder="Leave blank to keep current")
                            new_status = st.selectbox("Status", ["", "active", "inactive"])
                        with c2:
                            new_pw = st.text_input("New Password", type="password", placeholder="Leave blank to keep current")
                        if st.form_submit_button("Save Changes", use_container_width=True):
                            payload = {}
                            if new_email:  payload["email"]    = new_email
                            if new_pw:
                                if len(new_pw) < 6:
                                    show_response_dialog(False, "Validation Error", "Password must be at least 6 characters.")
                                    st.stop()
                                payload["password"] = new_pw
                            if new_status: payload["status"] = new_status
                            if not payload:
                                toast_warning("No changes provided.")
                            else:
                                r = APIClient.put(f"/user/{sel.get('id')}", payload)
                                if r["success"]:
                                    st.session_state.editing_user = False
                                    show_response_dialog(
                                        True, "User Updated",
                                        f"{sel.get('email')} has been updated successfully.",
                                        details={"Email": new_email or sel.get("email"), "Status": new_status or sel.get("status")},
                                    )
                                else:
                                    show_response_dialog(False, "Update Failed", r.get("error", "Unknown error"))

    with tab_create:
        st.markdown('<div class="section-label">New User Details</div>', unsafe_allow_html=True)
        with st.form("create_user_form"):
            c1, c2 = st.columns(2)
            with c1:
                email    = st.text_input("Email Address", placeholder="user@example.com")
                role     = st.selectbox("Role", ["user", "admin"])
            with c2:
                password = st.text_input("Password", type="password", placeholder="Min. 6 characters")
                status   = st.selectbox("Status", ["active", "inactive"])
            if st.form_submit_button("Create User", use_container_width=True):
                if not email or not password:
                    show_response_dialog(False, "Validation Error", "Email and password are required.")
                elif len(password) < 6:
                    show_response_dialog(False, "Validation Error", "Password must be at least 6 characters.")
                else:
                    r = APIClient.post("/user", {"email": email, "password": password, "role": role, "status": status})
                    if r["success"]:
                        data_out = r.get("data", {}).get("data", {})
                        show_response_dialog(
                            True, "User Created",
                            f"Account for {email} has been created successfully.",
                            details={"Email": email, "Role": role, "Status": status, "ID": str(data_out.get("id", ""))},
                        )
                    else:
                        show_response_dialog(False, "Create Failed", r.get("error", "Unknown error"))
