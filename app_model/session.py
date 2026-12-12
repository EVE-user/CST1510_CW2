

"""
session.py - Week 11: remember who is logged in.
"""

import streamlit as st


def init_session():
    """Make sure login and 2FA values exist."""

    defaults = {
        "logged_in": False,
        "username": "",
        "role": "",
        "two_factor_verified": False,
        "pending_2fa_username": "",
        "pending_2fa_role": ""
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def log_in(username, role):
    """Log in after successful authentication."""

    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role
    st.session_state["two_factor_verified"] = True

    st.session_state["pending_2fa_username"] = ""
    st.session_state["pending_2fa_role"] = ""


def log_out():
    """Log out and clear authentication details."""

    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""

    st.session_state["two_factor_verified"] = False
    st.session_state["pending_2fa_username"] = ""
    st.session_state["pending_2fa_role"] = ""
    st.session_state.pop("setup_2fa_secret", None)


def require_login():
    """Check whether the user is authenticated."""

    from app_model.db import connect_database
    from app_model.users import get_user

    init_session()

    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()

    if not st.session_state["two_factor_verified"]:
        log_out()
        st.warning("Please complete two-factor authentication.")
        st.stop()

    conn = connect_database()

    try:
        user = get_user(conn, st.session_state["username"])
    finally:
        conn.close()

    if user is None:
        log_out()
        st.error("Your account could not be found. Please log in again.")
        st.stop()

    if bool(user[6]) and not st.session_state["two_factor_verified"]:
        log_out()
        st.warning("Please complete two-factor authentication.")
        st.stop()

    st.sidebar.write(
        f"Logged in as **{st.session_state['username']}**"
    )
