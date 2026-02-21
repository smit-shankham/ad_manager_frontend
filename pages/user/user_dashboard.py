"""User dashboard — overview of assigned applications and ad data."""

import streamlit as st
from utils.api_client import UserAPIClient
from utils.config import page_header, get_items, status_badge, empty_state


def show():
    page_header("🏠", "My Dashboard", "Overview of your assigned applications and ad data")

    # ── Quick stats row ───────────────────────────────────────────────────────
    col1, col2, col3, col4 = st.columns(4)

    # Applications count
    r_apps = UserAPIClient.get("/application", {"page": 1, "size": 100})
    apps   = get_items(r_apps.get("data", {})) if r_apps["success"] else []

    # Ad types count
    r_types  = UserAPIClient.get("/ad-type")
    ad_types = get_items(r_types.get("data", {})) if r_types["success"] else []

    # Ad fields count
    r_fields  = UserAPIClient.get("/ad-field")
    ad_fields = get_items(r_fields.get("data", {})) if r_fields["success"] else []

    # Ad masters count
    r_masters  = UserAPIClient.get("/ad-master")
    ad_masters = get_items(r_masters.get("data", {})) if r_masters["success"] else []

    with col1:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon">📱</div>
            <div class="stat-value">{len(apps)}</div>
            <div class="stat-label">My Applications</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon">🏷️</div>
            <div class="stat-value">{len(ad_types)}</div>
            <div class="stat-label">Ad Types</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon">📝</div>
            <div class="stat-value">{len(ad_fields)}</div>
            <div class="stat-label">Ad Fields</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon">📋</div>
            <div class="stat-value">{len(ad_masters)}</div>
            <div class="stat-label">Ad Masters</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:1.5rem'></div>", unsafe_allow_html=True)

    # ── My Applications table ─────────────────────────────────────────────────
    st.markdown('<div class="section-label">My Applications</div>', unsafe_allow_html=True)
    if not apps:
        empty_state("📱", "No applications assigned", "Contact your admin to get applications assigned to you.")
    else:
        rows = ""
        for a in apps[:5]:
            rows += f"""
            <tr>
                <td style="font-weight:600">{a.get('name','—')}</td>
                <td>{a.get('package_name') or '—'}</td>
                <td>{status_badge(a.get('type',''))}</td>
                <td>{status_badge(a.get('status',''))}</td>
            </tr>"""
        st.markdown(f"""
        <div class="tbl-wrap"><table>
          <thead><tr><th>Name</th><th>Package</th><th>Platform</th><th>Status</th></tr></thead>
          <tbody>{rows}</tbody>
        </table></div>""", unsafe_allow_html=True)
        if len(apps) > 5:
            st.caption(f"Showing 5 of {len(apps)} — go to **My Applications** for the full list.")
