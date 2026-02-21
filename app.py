"""Main app entry point with role-based sidebar navigation."""

import streamlit as st
from utils.config import set_page_config, init_session
from pages import auth

set_page_config()
init_session()

if not st.session_state.get("logged_in", False):
    auth.login_page()
else:
    role = st.session_state.get("user_role", "admin")

    # ── ADMIN SIDEBAR ────────────────────────────────────────────────────────
    if role == "admin":
        with st.sidebar:
            st.markdown("""
            <div class="sidebar-brand">
                <div class="brand-icon">📊</div>
                <div>
                    <div class="brand-name">Ad Manager</div>
                    <div class="brand-sub">Admin Console</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("MAIN")
            if st.button("🏠  Dashboard",     key="nav_dashboard",     use_container_width=True): st.session_state.active_page = "Dashboard"
            if st.button("👨🏻‍💼  Users",          key="nav_users",          use_container_width=True): st.session_state.active_page = "Users"
            if st.button("📱  Applications",   key="nav_applications",   use_container_width=True): st.session_state.active_page = "Applications"

            st.markdown("AD SYSTEM")
            if st.button("📋  Ad Master",      key="nav_ad_master",      use_container_width=True): st.session_state.active_page = "Ad Master"
            if st.button("🏷️  Ad Type",        key="nav_ad_type",        use_container_width=True): st.session_state.active_page = "Ad Type"
            if st.button("📝  Ad Field",        key="nav_ad_field",       use_container_width=True): st.session_state.active_page = "Ad Field"

            st.markdown("SECURITY")
            if st.button("🔐  Login Logs",     key="nav_login_logs",     use_container_width=True): st.session_state.active_page = "Login Logs"
            if st.button("📈  Activity Log",   key="nav_activity",       use_container_width=True): st.session_state.active_page = "Activity"

            st.markdown("<div style='flex:1'></div>", unsafe_allow_html=True)
            st.divider()

            email = st.session_state.get("user_email", "")
            r     = st.session_state.get("user_role", "").upper()
            st.markdown(f"""
            <div class="sidebar-user">
                <div class="user-email">{email}</div>
                <div class="user-role">● {r}</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
            if st.button("⎋  Logout", key="nav_logout", use_container_width=True):
                auth.logout_user()

        # ── ADMIN PAGE ROUTING ────────────────────────────────────────────────
        page = st.session_state.get("active_page", "Dashboard")

        if page == "Dashboard":
            from pages import dashboard;     dashboard.show()
        elif page == "Users":
            from pages import users;         users.show()
        elif page == "Applications":
            from pages import applications;  applications.show()
        elif page == "Ad Master":
            from pages import ad_master;     ad_master.show()
        elif page == "Ad Type":
            from pages import ad_type;       ad_type.show()
        elif page == "Ad Field":
            from pages import ad_field;      ad_field.show()
        elif page == "Login Logs":
            from pages import login_logs;    login_logs.show()
        elif page == "Activity":
            from pages import activity;      activity.show()

    # ── USER SIDEBAR ─────────────────────────────────────────────────────────
    else:
        with st.sidebar:
            st.markdown("""
            <div class="sidebar-brand">
                <div class="brand-icon">📊</div>
                <div>
                    <div class="brand-name">Ad Manager</div>
                    <div class="brand-sub">User Portal</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("MAIN")
            if st.button("🏠  Dashboard",       key="nav_u_dashboard",    use_container_width=True): st.session_state.active_page = "Dashboard"
            if st.button("📱  My Applications", key="nav_u_applications", use_container_width=True): st.session_state.active_page = "My Applications"

            st.markdown("AD DATA")
            if st.button("📋  Ad Master",        key="nav_u_ad_master",    use_container_width=True): st.session_state.active_page = "Ad Master"
            if st.button("🏷️  Ad Types",         key="nav_u_ad_type",      use_container_width=True): st.session_state.active_page = "Ad Types"
            if st.button("📝  Ad Fields",         key="nav_u_ad_field",     use_container_width=True): st.session_state.active_page = "Ad Fields"

            st.markdown("<div style='flex:1'></div>", unsafe_allow_html=True)
            st.divider()

            email = st.session_state.get("user_email", "")
            r     = st.session_state.get("user_role", "").upper()
            st.markdown(f"""
            <div class="sidebar-user">
                <div class="user-email">{email}</div>
                <div class="user-role">● {r}</div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
            if st.button("⎋  Logout", key="nav_u_logout", use_container_width=True):
                auth.logout_user()

        # ── USER PAGE ROUTING ─────────────────────────────────────────────────
        page = st.session_state.get("active_page", "Dashboard")

        if page == "Dashboard":
            from pages.user import user_dashboard;    user_dashboard.show()
        elif page == "My Applications":
            from pages.user import user_applications; user_applications.show()
        elif page == "Ad Master":
            from pages.user import user_ad_master;    user_ad_master.show()
        elif page == "Ad Types":
            from pages.user import user_ad_type;      user_ad_type.show()
        elif page == "Ad Fields":
            from pages.user import user_ad_field;     user_ad_field.show()
        else:
            # Fallback to dashboard for any unknown page
            from pages.user import user_dashboard;    user_dashboard.show()
