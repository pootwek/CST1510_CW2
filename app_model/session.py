"""Remember login details while the Streamlit app is open."""

import streamlit as st


def init_session():
    """Set up the login values the first time the app runs."""
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""


def log_in(username, role):
    """Remember which user has logged in."""
    st.session_state["logged_in"] = True
    st.session_state["username"] = username
    st.session_state["role"] = role


def log_out():
    """Clear the saved login details."""
    st.session_state["logged_in"] = False
    st.session_state["username"] = ""
    st.session_state["role"] = ""


def require_login():
    """Stop a protected page from opening when the user is logged out."""
    init_session()
    if not st.session_state["logged_in"]:
        st.warning("Please log in first from the Home page.")
        st.stop()

    st.sidebar.write(f"Logged in as **{st.session_state['username']}**")
