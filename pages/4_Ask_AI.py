
"""
pages/4_Ask_AI.py - Week 12: chat with an AI about your data.
"""

import os
import base64
import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login


st.set_page_config(page_title="🤔 Ask AI", layout="wide")

# CHECK LOGIN
require_login()


# FULL-PAGE BACKGROUND IMAGE
image_path = "/Users/user/Desktop/CST1510/CST1510_CW2/How AI Chatbots Can Improve Patient Support in Clinics - TIB.jpg"

with open(image_path, "rb") as image_file:
    encoded_image = base64.b64encode(image_file.read()).decode()

st.markdown(
    f"""
    <style>
    /* Keep the background image visible across the page */
    [data-testid="stAppViewContainer"] {{
        background-image:
            linear-gradient(
                rgba(0, 0, 0, 0.55),
                rgba(0, 0, 0, 0.55)
            ),
            url("data:image/jpeg;base64,{encoded_image}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}

    /* Remove solid backgrounds hiding the image */
    [data-testid="stMain"],
    [data-testid="stMainBlockContainer"],
    .block-container {{
        background: transparent !important;
    }}

    [data-testid="stHeader"] {{
        background: transparent !important;
    }}
    </style>
    """,
    unsafe_allow_html=True
)


# FIND API KEY
def find_api_key():
    """Look in an environment variable first, then secrets.toml."""
    key = os.environ.get("AI_API_KEY")

    if key:
        return key

    try:
        return st.secrets["AI_API_KEY"]
    except Exception:
        return None


# PAGE TITLE
st.title("Ask AI about your data 🤔")
st.caption(f"Provider: {AI_PROVIDER}")


# CHECK API KEY
api_key = find_api_key()

if not api_key:
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free Gemini API key at aistudio.google.com/apikey.\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()


# LOAD DATABASE
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` first.")
    st.stop()


# CHAT HISTORY
if "chat" not in st.session_state:
    st.session_state["chat"] = []


# DISPLAY PREVIOUS MESSAGES
for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])


# ASK A QUESTION
question = st.chat_input("Ask a question about the data")

if question:
    with st.chat_message("user"):
        st.write(question)

    with st.spinner("Thinking..."):
        answer = ask_ai(
            question,
            df,
            api_key,
            st.session_state["chat"]
        )

    with st.chat_message("assistant"):
        st.write(answer)

    st.session_state["chat"] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]


# CLEAR CHAT
if st.session_state["chat"] and st.button("Clear chat"):
    st.session_state["chat"] = []
    st.rerun()
