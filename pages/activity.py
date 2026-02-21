"""Activity log page."""

from collections import Counter
from datetime import datetime
from html import escape
import json
import time
from textwrap import dedent

import streamlit as st

from utils.api_client import APIClient
from utils.config import (
    PAGE_SIZE,
    empty_state,
    export_csv,
    get_items,
    get_total,
    init_page_state,
    render_pagination,
    toast_error,
)
 
PAGE_KEY = "page_activity"

ACTION_COLORS = {
    "create": "green",
    "update": "blue",
    "delete": "red",
    "view": "gray",
}

ACTION_LABELS = {
    "create": "Create",
    "update": "Update",
    "delete": "Delete",
    "view": "View",
    "login": "Login",
    "logout": "Logout",
}

MODULE_LABELS = {
    "auth": "Auth",
    "user": "User",
    "application": "Application",
    "ad_master": "Ad Master",
    "ad_type": "Ad Type",
    "ad_field": "Ad Field",
}


def _page_header():
    st.markdown(
        """
        <div class="page-banner">
            <div>
                <h1>Activity Log</h1>
                <p>Full audit trail of every action in the system</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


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
        display = _user_display_name(user) or str(user.get("email", "")).strip()
        mapping[user_id] = display
    return mapping


def _resolve_actor_name(actor_id: str, user_map: dict[str, str]) -> str:
    actor_id = str(actor_id).strip()
    if not actor_id:
        return "Unknown User"
    if actor_id in user_map and user_map[actor_id]:
        return user_map[actor_id]

    result = APIClient.get(f"/user/{actor_id}")
    if result.get("success"):
        data = result.get("data", {})
        user = data.get("data", data) if isinstance(data, dict) else {}
        if isinstance(user, dict):
            display = _user_display_name(user) or str(user.get("email", "")).strip() or actor_id
            user_map[actor_id] = display
            return display

    return actor_id


def _format_ts(value) -> str:
    if not value:
        return "-"
    text = str(value)
    try:
        dt = datetime.fromisoformat(text.replace("Z", "+00:00"))
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return text.replace("T", " ")[:19]


def _normalize_description(row: dict) -> str:
    raw = (
        row.get("description")
        or row.get("message")
        or row.get("detail")
        or row.get("action_detail")
        or row.get("action_details")
    )
    if raw is None:
        return "No description provided."
    if isinstance(raw, str):
        text = raw.strip()
        return text or "No description provided."
    if isinstance(raw, (dict, list)):
        try:
            return json.dumps(raw, ensure_ascii=False)
        except Exception:
            return str(raw)
    return str(raw)


def _description_payload(row: dict):
    return (
        row.get("description")
        or row.get("message")
        or row.get("detail")
        or row.get("action_detail")
        or row.get("action_details")
    )


def _to_pretty_json(value):
    if isinstance(value, (dict, list)):
        return json.dumps(value, indent=2, ensure_ascii=False)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            parsed = json.loads(text)
            return json.dumps(parsed, indent=2, ensure_ascii=False)
        except Exception:
            return None
    return None


@st.dialog("Activity Log Details")
def _activity_details_dialog():
    row = st.session_state.get("activity_view_row")
    if not isinstance(row, dict):
        st.info("No activity selected.")
        return

    module = MODULE_LABELS.get(str(row.get("module", "")).lower(), str(row.get("module", "")).title() or "Unknown")
    action = ACTION_LABELS.get(str(row.get("action", "")).lower(), str(row.get("action", "")).title() or "Unknown")
    st.markdown(f"**{module} · {action}**")
    st.caption(_format_ts(row.get("created_at")))

    payload = _description_payload(row)
    pretty = _to_pretty_json(payload)
    st.markdown("**Description Payload**")
    if pretty:
        st.code(pretty, language="json")
    else:
        st.code(_normalize_description(row), language="text")

    st.markdown("**Raw Log**")
    st.code(json.dumps(row, indent=2, ensure_ascii=False, default=str), language="json")

    if st.button("Close", key="close_activity_details", use_container_width=True):
        st.session_state.pop("activity_view_row", None)
        st.rerun()


def _inject_styles():
    st.markdown(
        """
        <style>
        .al-card {
            display: flex;
            background: var(--bg-card);
            border: 1px solid var(--border);
            border-radius: var(--radius-lg);
            margin-bottom: 0.7rem;
            overflow: hidden;
        }
        .al-card:hover {
            box-shadow: 0 4px 18px rgba(0, 0, 0, 0.35);
        }
        .al-card-left {
            width: 4px;
            flex-shrink: 0;
        }
        .al-left-green { background: #00C896; }
        .al-left-blue { background: #4DA6FF; }
        .al-left-red { background: #FF4D6A; }
        .al-left-gray { background: #8A96A8; }
        .al-left-purple { background: #A78BFA; }
        .al-left-amber { background: #F59E0B; }
        .al-card-body {
            padding: 0.7rem 0.85rem;
            flex: 1;
            min-width: 0;
        }
        .al-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.6rem;
            margin-bottom: 0.35rem;
        }
        .al-header-left {
            display: flex;
            align-items: center;
            gap: 0.5rem;
            min-width: 0;
        }
        .al-module {
            font-size: 0.8rem;
            font-weight: 600;
            color: var(--text-primary);
        }
        .al-timestamp {
            font-size: 0.72rem;
            color: var(--text-faint);
            font-family: var(--font-mono);
            white-space: nowrap;
        }
        .al-description {
            font-size: 0.84rem;
            color: var(--text-primary);
            margin-bottom: 0.45rem;
            line-height: 1.45;
            word-break: break-word;
        }
        .al-meta {
            display: flex;
            flex-wrap: wrap;
            gap: 0.7rem;
        }
        .al-meta-item {
            display: flex;
            flex-direction: column;
            gap: 2px;
        }
        .al-meta-label {
            font-size: 0.64rem;
            font-weight: 600;
            color: var(--text-faint);
            text-transform: uppercase;
            letter-spacing: 0.07em;
        }
        .al-meta-value {
            font-size: 0.74rem;
            color: var(--text-muted);
            font-weight: 500;
        }
        .mono-sm {
            font-family: var(--font-mono);
            font-size: 0.7rem;
            color: var(--text-faint);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_summary_cards(data: list):
    counts = Counter(row.get("action", "") for row in data)
    cols = st.columns(len(ACTION_COLORS))

    for idx, (action, color) in enumerate(ACTION_COLORS.items()):
        label = ACTION_LABELS.get(action, action.capitalize())
        with cols[idx]:
            st.markdown(
                f"""
                <div class="stat-card" style="padding:0.65rem 0.8rem;text-align:center">
                    <div class="stat-value" style="font-size:1.2rem">{counts.get(action, 0)}</div>
                    <div class="stat-label">{label}</div>
                    <div style="margin-top:4px"><span class="badge badge-{color}">{label}</span></div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def _render_cards(data: list, user_map: dict[str, str]):
    for idx, row in enumerate(data):
        action = str(row.get("action", "")).lower()
        module = str(row.get("module", "")).lower()

        action_label = ACTION_LABELS.get(action, action.title() or "Unknown")
        module_label = MODULE_LABELS.get(module, module.replace("_", " ").title() or "Unknown")
        color = ACTION_COLORS.get(action, "gray")

        actor_id = str(row.get("user_id", "")).strip()
        actor = _resolve_actor_name(actor_id, user_map)
        ref_id = str(row.get("reference_id") or "").strip()
        ip = row.get("ip_address") or "-"
        ts = _format_ts(row.get("created_at"))
        log_id = str(row.get("id", "")).strip()

        safe_module_label = escape(module_label)
        safe_action_label = escape(action_label)
        safe_ts = escape(ts)
        safe_actor = escape(str(actor))
        safe_ip = escape(str(ip))
        safe_log_id = escape(log_id[:24])

        meta_parts = [
            (
                "<div class='al-meta-item'>"
                "<span class='al-meta-label'>Actor</span>"
                f"<span class='al-meta-value'>{safe_actor}</span>"
                "</div>"
            ),
            (
                "<div class='al-meta-item'>"
                "<span class='al-meta-label'>IP</span>"
                f"<span class='al-meta-value mono-sm'>{safe_ip}</span>"
                "</div>"
            ),
        ]
        if ref_id:
            meta_parts.append(
                "<div class='al-meta-item'>"
                "<span class='al-meta-label'>Ref ID</span>"
                f"<span class='al-meta-value mono-sm'>{escape(ref_id[:36])}</span>"
                "</div>"
            )
        meta_parts.append(
            "<div class='al-meta-item'>"
            "<span class='al-meta-label'>Log ID</span>"
            f"<span class='al-meta-value mono-sm'>{safe_log_id}</span>"
            "</div>"
        )
        meta_html = "".join(meta_parts)

        card_html = dedent(
            f"""
            <div class="al-card">
                <div class="al-card-left al-left-{color}"></div>
                <div class="al-card-body">
                    <div class="al-header">
                        <div class="al-header-left">
                            <span class="al-module">{safe_module_label}</span>
                            <span class="badge badge-{color}">{safe_action_label}</span>
                        </div>
                        <div class="al-timestamp">{safe_ts}</div>
                    </div>
                    <div class="al-meta">{meta_html}</div>
                </div>
            </div>
            """
        ).strip()

        left_col, right_col = st.columns([18, 1])
        with left_col:
            st.markdown(card_html, unsafe_allow_html=True)
        with right_col:
            icon_key = f"activity_view_{log_id or idx}"
            if st.button("👁️", key=icon_key, use_container_width=True, help="View log JSON details"):
                st.session_state["activity_view_row"] = dict(row)
                _activity_details_dialog()


def show():
    init_page_state(PAGE_KEY)
    _inject_styles()
    _page_header()

    fc1, fc2, fc3, fc4, fc5 = st.columns([2, 1, 1, 1, 0.7])
    with fc1:
        user_filter = st.text_input(
            "User ID",
            placeholder="Filter by user UUID...",
            label_visibility="collapsed",
            key="activity_user_filter",
        )
    with fc2:
        mod_filter = st.selectbox(
            "Module",
            ["All", "auth", "user", "application", "ad_type", "ad_field"],
            label_visibility="collapsed",
            key="activity_module_filter",
        )
    with fc3:
        act_filter = st.selectbox(
            "Action",
            ["All", "create", "update", "delete", "view"],
            label_visibility="collapsed",
            key="activity_action_filter",
        )
    with fc4:
        page_size = st.selectbox(
            "Per page",
            [10, 25, 50, 100],
            label_visibility="collapsed",
            key="activity_page_size",
        )
    with fc5:
        if st.button("Reset", use_container_width=True, key="activity_reset_btn"):
            st.session_state[PAGE_KEY] = 1
            st.rerun()

    page = st.session_state.get(PAGE_KEY, 1)
    params = {"page": page, "size": page_size}
    if user_filter:
        params["user_id"] = user_filter
    if mod_filter != "All":
        params["module"] = mod_filter
    if act_filter != "All":
        params["action"] = act_filter

    with st.spinner("Loading activity logs..."):
        result = APIClient.get("/logs/activity", params=params)
        user_map = _load_user_display_map()

    if not result["success"]:
        error = result.get("error", "Unknown error")
        toast_error(f"Error loading logs: {error}")
        st.error(f"Error: {error}")
        return

    data = get_items(result["data"])
    total = get_total(result["data"]) or len(data)

    if not data:
        empty_state("Logs", "No activity records found", "Admin actions will appear here.")
        return

    _render_summary_cards(data)
    st.markdown("<div style='height:0.9rem'></div>", unsafe_allow_html=True)

    _, export_col = st.columns([5, 1])
    with export_col:
        export_csv(data, f"activity_p{page}.csv")

    _render_cards(data, user_map)
    render_pagination(PAGE_KEY, total, page_size)
    st.caption(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    time.sleep(10)
    st.rerun()
