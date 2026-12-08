"""Week 12 page for asking questions about the earthquake data."""

import os

import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Ask AI", layout="wide")
require_login()


def find_api_key():
    """Read the key from the environment or the private Streamlit secrets file."""
    key = os.environ.get("AI_API_KEY")
    if key:
        return key

    try:
        return st.secrets["AI_API_KEY"]
    except Exception:
        return None


st.title("Ask AI about the data")
st.caption(f"AI provider: {AI_PROVIDER}")

api_key = find_api_key()
if not api_key:
    st.info(
        "To use this page, copy `.streamlit/secrets.toml.example` to "
        "`.streamlit/secrets.toml`, add your private API key, then restart the app. "
        "The example file is safe to share; the real key file is ignored by Git."
    )
    st.stop()

conn = connect_database()
try:
    df = get_all_records(conn)
finally:
    conn.close()

if df.empty:
    st.info("There is no data in the database yet. Run `python load_data.py` first.")
    st.stop()

if "chat" not in st.session_state:
    st.session_state["chat"] = []

# Show earlier messages so the conversation stays visible after a page rerun.
for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Ask a question about the earthquake data")
if question:
    st.session_state["chat"].append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)

    with st.spinner("Getting an answer..."):
        # The helper sends the summary, earlier chat and new question to the model.
        answer = ask_ai(question, df, api_key, st.session_state["chat"][:-1])

    st.session_state["chat"].append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.write(answer)

if st.session_state["chat"] and st.button("Clear chat"):
    st.session_state["chat"] = []
    st.rerun()
