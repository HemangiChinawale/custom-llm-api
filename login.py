import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def validate_login(username: str, password: str) -> bool:
    expected_username = os.getenv("WRAPPER_USERNAME", "admin").strip()
    expected_password = os.getenv("WRAPPER_PASSWORD", "admin123").strip()

    return username.strip() == expected_username and password == expected_password


def render_login_page() -> None:
    st.set_page_config(page_title="AI Wrapper Login", page_icon="🔐", layout="centered")

    st.title("🔐 AI Wrapper Login")
    st.caption("Sign in to continue to the local LLM wrapper.")

    if "authenticated" not in st.session_state:
        st.session_state.authenticated = False

    if not st.session_state.authenticated:
        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("Username", placeholder="admin")
            password = st.text_input("Password", type="password", placeholder="Enter password")
            submitted = st.form_submit_button("Login", use_container_width=True)

        if submitted:
            if validate_login(username, password):
                st.session_state.authenticated = True
                st.session_state.username = username.strip()
                st.success(f"Welcome back, {username.strip()}!")
                st.rerun()
            else:
                st.error("Invalid username or password.")

        else:
            st.info("Default credentials: admin / admin123")
            st.caption("You can override these using WRAPPER_USERNAME and WRAPPER_PASSWORD in your .env file.")

    if st.session_state.authenticated:
        st.success("Access granted.")
        st.subheader(f"Welcome, {st.session_state.username}")
        st.markdown("### Wrapper ready")
        st.write("Use the chat interface to start sending prompts to your local LLM.")

        st.code("streamlit run frontend.py", language="bash")

        if st.button("Logout", type="secondary"):
            st.session_state.authenticated = False
            st.session_state.username = ""
            st.rerun()


if __name__ == "__main__":
    render_login_page()
