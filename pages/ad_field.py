"""Ad Field management — CRUD with pagination, dialogs, and CSV export."""

import streamlit as st
from utils.api_client import APIClient
from utils.config import (
    page_header, get_items, badge, mono, empty_state,
    toast_warning, render_pagination, export_csv, init_page_state, PAGE_SIZE,
    show_response_dialog,
)

PAGE_KEY    = "page_adfield"
FIELD_TYPES = ["radio", "dropdown", "input", "textfield", "checkbox"]


@st.dialog("Confirm Ad Field Deletion")
def _delete_ad_field_dialog():
    target = st.session_state.get("delete_adf_target", {})
    field_id = str(target.get("id", "")).strip()

    if not field_id:
        st.warning("No ad field selected for deletion.")
        if st.button("Close", use_container_width=True, key="close_del_adf_dialog"):
            st.session_state.deleting_adf = False
            st.session_state.pop("delete_adf_target", None)
            st.rerun()
        return

    st.markdown("You are about to permanently remove this ad field.")
    st.markdown(f"**Ad Field ID:** `{field_id}`")
    st.caption("This action is irreversible.")
    dc1, dc2 = st.columns(2)
    with dc1:
        if st.button("Delete Ad Field", use_container_width=True, key="confirm_del_adf_dialog"):
            r = APIClient.delete(f"/adfield/{field_id}")
            st.session_state.deleting_adf = False
            st.session_state.pop("delete_adf_target", None)
            if r["success"]:
                show_response_dialog(
                    True,
                    "Ad Field Deleted",
                    "The ad field has been permanently deleted.",
                    details={"Deleted ID": field_id},
                )
            else:
                show_response_dialog(False, "Delete Failed", r.get("error", "Unknown error"))
            st.rerun()
    with dc2:
        if st.button("Keep Ad Field", use_container_width=True, key="cancel_del_adf_dialog"):
            st.session_state.deleting_adf = False
            st.session_state.pop("delete_adf_target", None)
            st.rerun()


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
        <th>ID</th><th>App ID</th><th>Ad Type ID</th><th>Field Type</th><th>Value</th><th>Created</th>
      </tr></thead>
      <tbody>{rows}</tbody>
    </table></div>""", unsafe_allow_html=True)


def _render_list(data: list):
    st.markdown('<div class="section-label">Ad Fields List</div>', unsafe_allow_html=True)
    h1, h2, h3, h4, h5, h6, h7, h8 = st.columns([1.6, 1.6, 1.6, 1.2, 1.4, 1.1, 0.6, 0.6])
    with h1: st.caption("ID")
    with h2: st.caption("App ID")
    with h3: st.caption("Ad Type ID")
    with h4: st.caption("Field Type")
    with h5: st.caption("Value")
    with h6: st.caption("Created")
    with h7: st.caption("Edit")
    with h8: st.caption("Delete")

    for a in data:
        field_id = str(a.get("id", ""))
        c1, c2, c3, c4, c5, c6, c7, c8 = st.columns([1.6, 1.6, 1.6, 1.2, 1.4, 1.1, 0.6, 0.6])
        with c1: st.markdown(mono(field_id), unsafe_allow_html=True)
        with c2: st.markdown(mono(a.get("app_id", "")), unsafe_allow_html=True)
        with c3: st.markdown(mono(a.get("ad_type_id", "")), unsafe_allow_html=True)
        with c4: st.markdown(_field_badge(a.get("type", "")), unsafe_allow_html=True)
        with c5: st.markdown(a.get("value") or "—")
        with c6: st.markdown(f"`{str(a.get('created_at', '—'))[:10]}`")
        with c7:
            if st.button("✏️", key=f"edit_adf_{field_id}", use_container_width=True, help="Edit ad field"):
                st.session_state.selected_adf_id = field_id
                st.session_state.editing_adf = True
                st.session_state.deleting_adf = False
        with c8:
            if st.button("🗑️", key=f"delete_adf_{field_id}", use_container_width=True, help="Delete ad field"):
                st.session_state.selected_adf_id = field_id
                st.session_state.delete_adf_target = {"id": field_id}
                st.session_state.deleting_adf = True
                st.session_state.editing_adf = False
        st.divider()


def _load_apps():
    r = APIClient.get("/application")
    if r["success"]:
        return [(a.get("name", ""), a.get("id", "")) for a in get_items(r["data"])]
    return []


def _load_ad_types():
    r = APIClient.get("/adtype")
    if r["success"]:
        items = get_items(r["data"])
        return [(str(a.get("id", ""))[:16] + "…", a.get("id", "")) for a in items]
    return []


def show():
    init_page_state(PAGE_KEY)
    page_header("📝", "Ad Field", "Define input fields for ad types")

    tab_list, tab_create = st.tabs(["  All Ad Fields  ", "  Create Ad Field  "])

    with tab_list:
        fc1, fc2, fc3 = st.columns([3, 1, 0.5])
        with fc2: type_f = st.selectbox("Field Type", ["All"] + FIELD_TYPES, label_visibility="collapsed")
        with fc3:
            if st.button("⟳", use_container_width=True):
                st.session_state[PAGE_KEY] = 1
                st.rerun()

        cur_page = st.session_state.get(PAGE_KEY, 1)
        params = {}
        if type_f != "All": params["type"] = type_f

        with st.spinner("Loading…"):
            result = APIClient.get("/adfield", params=params)

        if not result["success"]:
            show_response_dialog(False, "Failed to Load", result.get("error", "Unknown error"))
            return

        all_data = get_items(result["data"])
        total    = len(all_data)
        start    = (cur_page - 1) * PAGE_SIZE
        data     = all_data[start: start + PAGE_SIZE]

        if not data:
            empty_state("📝", "No ad fields found", "Create your first ad field to get started.")
        else:
            _, ec = st.columns([5, 1])
            with ec: export_csv(all_data, "ad_fields.csv")

            _render_list(data)
            if st.session_state.get("deleting_adf"):
                _delete_ad_field_dialog()
            render_pagination(PAGE_KEY, total, PAGE_SIZE)
            sel = next((a for a in data if str(a.get("id", "")) == str(st.session_state.get("selected_adf_id", ""))), None)

            if sel:
                st.markdown('<div class="section-label">Selected Ad Field</div>', unsafe_allow_html=True)
                st.markdown(f"""
                <div class="info-card" style="margin-bottom:1rem">
                    <div class="info-row"><span class="info-key">ID</span><span class="info-value mono">{sel.get('id','')}</span></div>
                    <div class="info-row"><span class="info-key">App ID</span><span class="info-value mono">{sel.get('app_id','')}</span></div>
                    <div class="info-row"><span class="info-key">Ad Type ID</span><span class="info-value mono">{sel.get('ad_type_id','')}</span></div>
                    <div class="info-row"><span class="info-key">Field Type</span><span class="info-value">{_field_badge(sel.get('type',''))}</span></div>
                    <div class="info-row"><span class="info-key">Value</span><span class="info-value">{sel.get('value') or '—'}</span></div>
                    <div class="info-row"><span class="info-key">Regex</span><span class="info-value mono">{sel.get('regex') or '—'}</span></div>
                </div>""", unsafe_allow_html=True)

                if st.session_state.get("editing_adf"):
                    st.divider()
                    with st.form("edit_adf_form"):
                        c1, c2 = st.columns(2)
                        with c1:
                            cur_idx   = FIELD_TYPES.index(sel.get("type", "radio")) if sel.get("type") in FIELD_TYPES else 0
                            new_type  = st.selectbox("Field Type", FIELD_TYPES, index=cur_idx)
                            new_value = st.text_input("Value", value=sel.get("value", "") or "")
                        with c2:
                            new_regex = st.text_input("Regex", value=sel.get("regex", "") or "")
                        if st.form_submit_button("Save Changes", use_container_width=True):
                            payload = {}
                            if new_type  != sel.get("type"):            payload["type"]  = new_type
                            if new_value != (sel.get("value")  or ""):  payload["value"] = new_value
                            if new_regex != (sel.get("regex")  or ""):  payload["regex"] = new_regex
                            if not payload:
                                toast_warning("No changes made.")
                            else:
                                r = APIClient.put(f"/adfield/{sel.get('id')}", payload)
                                st.session_state.editing_adf = False
                                if r["success"]:
                                    show_response_dialog(
                                        True, "Ad Field Updated",
                                        "The ad field has been updated successfully.",
                                        details={k: str(v) for k, v in payload.items()},
                                    )
                                else:
                                    show_response_dialog(False, "Update Failed", r.get("error", "Unknown error"))

    with tab_create:
        st.markdown('<div class="section-label">New Ad Field</div>', unsafe_allow_html=True)
        apps     = _load_apps()
        ad_types = _load_ad_types()

        with st.form("create_adf_form"):
            c1, c2 = st.columns(2)
            with c1:
                if apps:
                    app_lbl = st.selectbox("Application", [n for n, _ in apps])
                    app_id  = next((i for n, i in apps if n == app_lbl), None)
                else:
                    app_lbl = None
                    app_id  = st.text_input("App ID (UUID)")
                if ad_types:
                    at_lbl = st.selectbox("Ad Type", [n for n, _ in ad_types])
                    at_id  = next((i for n, i in ad_types if n == at_lbl), None)
                else:
                    at_lbl = None
                    at_id  = st.text_input("Ad Type ID (UUID)")
            with c2:
                field_type = st.selectbox("Field Type", FIELD_TYPES)
                value      = st.text_input("Default Value", placeholder="Optional")
                regex      = st.text_input("Validation Regex", placeholder="Optional")

            if st.form_submit_button("Create Ad Field", use_container_width=True):
                if not app_id or not at_id:
                    show_response_dialog(False, "Validation Error", "Application and Ad Type are required.")
                else:
                    payload = {"app_id": app_id, "ad_type_id": at_id, "type": field_type}
                    if value: payload["value"] = value
                    if regex: payload["regex"] = regex
                    r = APIClient.post("/adfield", payload)
                    if r["success"]:
                        data_out = r.get("data", {}).get("data", {})
                        show_response_dialog(
                            True, "Ad Field Created",
                            "New ad field has been created successfully.",
                            details={
                                "Application": app_lbl or app_id,
                                "Ad Type":     at_lbl or at_id,
                                "Field Type":  field_type,
                                "Value":       value or "—",
                                "ID":          str(data_out.get("id", "")),
                            },
                        )
                    else:
                        show_response_dialog(False, "Create Failed", r.get("error", "Unknown error"))
