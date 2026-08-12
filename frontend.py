import os
import streamlit as st
import requests
from dotenv import load_dotenv

from login import validate_login

load_dotenv()

API_URL = "http://127.0.0.1:8000/v1/chat/completions"
API_KEY = os.getenv("MY_CUSTOM_API_KEY")
st.set_page_config(page_title="My AI Assistant", page_icon="🤖", layout="wide")

# --- Initialize State Variables ---
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "messages" not in st.session_state:
    st.session_state.messages = []
if "prompt_history" not in st.session_state:
    st.session_state.prompt_history = []
if "edit_index" not in st.session_state:
    st.session_state.edit_index = None
if "trigger_new_prompt" not in st.session_state:
    st.session_state.trigger_new_prompt = None
if "trigger_regen" not in st.session_state:
    st.session_state.trigger_regen = False

if not st.session_state.authenticated:
    st.title("🔐 AI Wrapper Login")
    st.caption("Sign in to access the local LLM wrapper.")

    with st.form("login_form", clear_on_submit=False):
        username = st.text_input("Username", placeholder="admin")
        password = st.text_input("Password", type="password", placeholder="Enter password")
        submitted = st.form_submit_button("Login", use_container_width=True)

    if submitted:
        if validate_login(username, password):
            st.session_state.authenticated = True
            st.session_state.username = username.strip()
            st.success(f"Welcome back, {st.session_state.username}!")
            st.rerun()
        else:
            st.error("Invalid username or password.")

    st.info("Default credentials: admin / admin123")
    st.caption("These can be overridden using WRAPPER_USERNAME and WRAPPER_PASSWORD in your .env file.")
    st.stop()

# --- Sidebar: Top Controls ---
st.sidebar.title("🤖 Navigation & Settings")

if st.sidebar.button("🚪 Logout", type="secondary", use_container_width=True):
    st.session_state.authenticated = False
    st.session_state.username = ""
    st.rerun()

st.sidebar.markdown("---")

# 1. NEW CHAT BUTTON
if st.sidebar.button("➕ New Chat", type="primary", use_container_width=True):
    st.session_state.messages = []
    st.session_state.edit_index = None
    st.rerun()

st.sidebar.markdown("---")

# 2. AI PERSONAS & CONFIGURATIONS
PERSONAS = {
    "Math & Logic Tutor": "You explain math concepts step-by-step. When asked about multiple topics, provide a brief, equal explanation for EACH item without skipping any.",
    "Helpful Assistant": "You are a friendly, helpful, and concise AI assistant.",
    "Expert Developer": "You are a senior software engineer. Provide precise, clean code snippets with concise explanations."
}

selected_persona_name = st.sidebar.selectbox("Choose AI Persona:", list(PERSONAS.keys()))
system_prompt = PERSONAS[selected_persona_name]

max_tokens = st.sidebar.slider("Max Response Tokens:", min_value=50, max_value=2048, value=1024)

st.sidebar.markdown("---")

# 3. CLICKABLE PROMPT HISTORY SECTION
st.sidebar.subheader("📜 Prompt History")

if not st.session_state.prompt_history:
    st.sidebar.info("No chat history yet.")
else:
    # Reverse list to display newest prompts at the top
    reversed_history = list(reversed(st.session_state.prompt_history))
    
    recent_history = reversed_history[:10]
    older_history = reversed_history[10:]

    # Display recent 10 items as clickable buttons
    for idx, prompt_text in enumerate(recent_history, 1):
        preview_text = prompt_text[:35] + "..." if len(prompt_text) > 35 else prompt_text
        if st.sidebar.button(f"💭 {preview_text}", key=f"hist_recent_{idx}", use_container_width=True):
            # If clicked, trigger this prompt to be sent again
            st.session_state.trigger_new_prompt = prompt_text
            st.rerun()

    # "View All" expander for history > 10 items
    if older_history:
        with st.sidebar.expander("👁️ View All History"):
            for idx, prompt_text in enumerate(older_history, 11):
                preview_text = prompt_text[:35] + "..." if len(prompt_text) > 35 else prompt_text
                if st.button(f"💭 {preview_text}", key=f"hist_older_{idx}", use_container_width=True):
                    # If clicked, trigger this prompt to be sent again
                    st.session_state.trigger_new_prompt = prompt_text
                    st.rerun()

st.sidebar.markdown("---")

# 4. CLEAR ALL HISTORY BUTTON
if st.sidebar.button("🗑️ Clear All History", type="secondary", use_container_width=True):
    st.session_state.messages = []
    st.session_state.prompt_history = []
    st.session_state.edit_index = None
    st.rerun()

# --- Main Interface ---
st.title("🤖 Custom Local LLM")
st.caption(f"Logged in as **{st.session_state.username}** | Active persona: **{selected_persona_name}**")

# --- Display Chat History & Action Buttons ---
for i, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.write(message["content"])
        
        # Action buttons for User messages
        if message["role"] == "user":
            if st.session_state.edit_index == i:
                new_prompt = st.text_input("Edit your prompt:", value=message["content"], key=f"edit_box_{i}")
                col_save, col_cancel, _ = st.columns([1, 1, 8])
                
                if col_save.button("✅ Save & Resend", key=f"save_{i}"):
                    st.session_state.messages = st.session_state.messages[:i]
                    st.session_state.trigger_new_prompt = new_prompt
                    st.session_state.edit_index = None
                    st.rerun()
                    
                if col_cancel.button("❌ Cancel", key=f"cancel_{i}"):
                    st.session_state.edit_index = None
                    st.rerun()
            else:
                col1, col2, col3, _ = st.columns([1.5, 1.5, 1.5, 5])
                
                if col1.button("✏️ Edit", key=f"btn_edit_{i}"):
                    st.session_state.edit_index = i
                    st.rerun()
                    
                if col2.button("🔄 Regen", key=f"btn_regen_{i}"):
                    st.session_state.messages = st.session_state.messages[:i+1]
                    st.session_state.trigger_regen = True
                    st.rerun()
                    
                with col3:
                    st.download_button(
                        label="💾 Save Text", 
                        data=message["content"], 
                        file_name=f"prompt_{i}.txt", 
                        key=f"btn_copy_{i}"
                    )

# --- Input & Generation Logic ---
chat_box_input = st.chat_input("Type your message...")

active_prompt = None

if chat_box_input:
    active_prompt = chat_box_input
    st.session_state.messages.append({"role": "user", "content": active_prompt})
    if active_prompt not in st.session_state.prompt_history:
        st.session_state.prompt_history.append(active_prompt)
    with st.chat_message("user"):
        st.write(active_prompt)
        
elif st.session_state.trigger_new_prompt:
    active_prompt = st.session_state.trigger_new_prompt
    st.session_state.messages.append({"role": "user", "content": active_prompt})
    # Move this prompt to the top of history if it already exists, or add it
    if active_prompt in st.session_state.prompt_history:
        st.session_state.prompt_history.remove(active_prompt)
    st.session_state.prompt_history.append(active_prompt)
    st.session_state.trigger_new_prompt = None
    
elif st.session_state.trigger_regen:
    active_prompt = st.session_state.messages[-1]["content"]
    st.session_state.trigger_regen = False

if active_prompt:
    headers = {
        "X-API-Key": API_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "messages": st.session_state.messages,
        "system_prompt": system_prompt,
        "max_tokens": max_tokens
    }

    with st.chat_message("assistant"):
        def stream_generator():
            try:
                response = requests.post(API_URL, headers=headers, json=payload, stream=True)
                if response.status_code == 200:
                    for chunk in response.iter_content(chunk_size=None, decode_unicode=True):
                        if chunk:
                            yield chunk
                else:
                    yield f"⚠️ API Error {response.status_code}: {response.text}"
            except requests.exceptions.ConnectionError:
                yield "🚨 Server connection failed! Ensure `app.py` is running."

        full_response = st.write_stream(stream_generator)

    st.session_state.messages.append({"role": "assistant", "content": full_response})
    st.rerun()