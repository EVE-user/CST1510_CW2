

"""
pages/4_Ask_AI.py - Week 12: chat with an AI about your data.
"""

import os
import base64
from pathlib import Path

import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records, load_csv
from app_model.session import require_login


st.set_page_config(page_title="🤔 Ask AI", layout="wide")


# CHECK LOGIN
require_login()


# PROJECT FOLDER
PROJECT_FOLDER = Path(__file__).resolve().parent.parent


# FULL-PAGE BACKGROUND IMAGE
image_path = (
    PROJECT_FOLDER
    / "How AI Chatbots Can Improve Patient Support in Clinics - TIB.jpg"
)

if image_path.is_file():

    with open(image_path, "rb") as image_file:
        encoded_image = base64.b64encode(image_file.read()).decode()

    st.markdown(
        f"""
        <style>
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

else:
    st.warning(
        "Background image not found. "
        "Please check that the image is uploaded to your GitHub repository."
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
        "2. Add your AI_API_KEY to Streamlit Cloud secrets.\n"
        "3. Restart the app."
    )
    st.stop()


# LOAD DATABASE
conn = connect_database()

cur = conn.cursor()
cur.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type = 'table' AND name = 'records'
""")

if cur.fetchone() is None:

    csv_path = PROJECT_FOLDER / "DATA" / "raw.csv"

    if csv_path.is_file():
        load_csv(conn, csv_path)
    else:
        conn.close()
        st.error("COVID-19 dataset DATA/raw.csv not found.")
        st.stop()

df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty.")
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
