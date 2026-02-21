"""Authentication pages: login and logout."""

import streamlit as st

from utils.api_client import APIClient, UserAPIClient


def login_page():
    st.markdown(
        """
    <style>
    [data-testid="stSidebar"] { display: none !important; }
    [data-testid="stSidebarNav"] { display: none !important; }
    [data-testid="collapsedControl"] { display: none !important; }
    .login-logo-icon {
        width: 42px; height: 42px;
        background: var(--accent-dim);
        border: 1px solid var(--accent);
        border-radius: 10px;
        display: flex; align-items: center; justify-content: center;
        font-size: 1.3rem;
    }
    .login-logo-text { font-size: 1.3rem; font-weight: 700; letter-spacing: -0.02em; }
    .login-logo-sub  { font-size: 0.75rem; color: var(--text-muted); font-weight: 500; }
    .login-title { font-size: 1.4rem; font-weight: 700; letter-spacing: -0.02em; margin-bottom: 0.3rem; }
    .login-sub   { font-size: 0.87rem; color: var(--text-muted); margin-bottom: 1.75rem; }
    </style>
    """,
        unsafe_allow_html=True,
    )

    _, col, _ = st.columns([1, 2, 1])
    with col:
        st.markdown(
            """
        <div style="text-align:center; padding: 1.5rem 0 1.5rem;">
            <div style="display:inline-flex;align-items:center;gap:12px;margin-bottom:1.5rem;">
                <div class="login-logo-icon">A</div>
                <div>
                    <div class="login-logo-text">Ad Manager</div>
                    <div class="login-logo-sub">Secure Access</div>
                </div>
            </div>
            <div class="login-title">Welcome back</div>
            <div class="login-sub">Sign in with your account credentials</div>
        </div>
        """,
            unsafe_allow_html=True,
        )

        with st.form("login_form", clear_on_submit=False):
            email = st.text_input("Email Address", placeholder="you@example.com")
            password = st.text_input("Password", type="password", placeholder="********")
            submitted = st.form_submit_button("Sign In", use_container_width=True)

            if submitted:
                if not email or not password:
                    st.error("Please enter your email and password.")
                else:
                    with st.spinner("Authenticating..."):
                        payload = {"email": email, "password": password}
                        # Auto-detect portal: try admin auth first, then user auth.
                        result = APIClient.post("/auth/login", payload)
                        if not result["success"]:
                            result = UserAPIClient.post("/auth/login", payload)

                    if result["success"]:
                        data = result.get("data", {}).get("data", {})
                        st.session_state.logged_in = True
                        st.session_state.access_token = data.get("access_token")
                        st.session_state.refresh_token = data.get("refresh_token")
                        st.session_state.user_email = data.get("email")
                        st.session_state.user_id = data.get("id")
                        st.session_state.user_role = data.get("role")
                        st.session_state.active_page = "Dashboard"
                        st.rerun()
                    else:
                        st.error(f"Authentication failed: {result.get('error')}")

        st.markdown(
            """
        <div style="text-align:center;margin-top:1.2rem;">
            <span style="font-size:0.78rem;color:var(--text-muted);">
                Secured by JWT · TLS encrypted
            </span>
        </div>
        """,
            unsafe_allow_html=True,
        )


def logout_user():
    with st.spinner("Signing out..."):
        role = st.session_state.get("user_role", "admin")
        if role == "user":
            UserAPIClient.post("/auth/logout", {})
        else:
            APIClient.post("/auth/logout", {})

    for key in [
        "logged_in",
        "access_token",
        "refresh_token",
        "user_email",
        "user_id",
        "user_role",
        "active_page",
    ]:
        st.session_state[key] = None if "token" in key else (False if key == "logged_in" else "")
    st.session_state.active_page = "Dashboard"
    st.rerun()
