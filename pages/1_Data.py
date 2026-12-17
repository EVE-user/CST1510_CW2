
"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st
import base64
from pathlib import Path

from app_model.db import connect_database
from app_model.records import (
    count_records,
    get_all_records,
    get_columns,
    search_records,
    load_csv
)
from app_model.session import require_login


st.set_page_config(
    page_title="📑 DATA",
    layout="wide",
    page_icon="📑"
)


# CHECK LOGIN
require_login()


# PROJECT FOLDER
PROJECT_FOLDER = Path(__file__).resolve().parent.parent


# BACKGROUND IMAGE
image_path = (
    PROJECT_FOLDER
    / "Cutaneous Manifestations of COVID-19 in Special Populations.jpg"
)

if image_path.is_file():

    with open(image_path, "rb") as image:
        encoded_image = base64.b64encode(image.read()).decode()

    st.markdown(
        f"""
        <style>
        [data-testid="stAppViewContainer"] {{
            background-image:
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
        "Please check that the image is uploaded to GitHub."
    )


# PAGE TITLE
st.title("DATA 🗃️")


# CONNECT TO DATABASE
conn = connect_database()

# CREATE RECORDS TABLE IF MISSING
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
columns = get_columns(conn)

if df.empty:
    st.info("The database has no data yet.")
    conn.close()
    st.stop()


# SEARCH
left, right = st.columns([1, 2])

search_column = left.selectbox(
    "Search in column",
    columns
)

search_text = right.text_input("Contains")

if search_text:
    df = search_records(conn, search_column, search_text)


# SORT
if not df.empty:

    sort_column = st.selectbox(
        "Sort by",
        df.columns
    )

    largest_first = st.checkbox(
        "Largest first",
        value=True
    )

    df = df.sort_values(
        sort_column,
        ascending=not largest_first
    )

else:
    st.warning("No records match your search.")
    conn.close()
    st.stop()


# DATA OVERVIEW
st.subheader("📊 DATA OVERVIEW")

col1, col2, col3 = st.columns(3)

col1.metric("TOTAL RECORDS", len(df))
col2.metric("TOTAL COLUMNS", len(df.columns))
col3.metric("MISSING VALUES", df.isnull().sum().sum())


st.caption(f"Showing {len(df)} of {count_records(conn)} rows")


# STYLE DATAFRAME
styled_df = df.style.set_table_styles(
    [
        {
            "selector": "th",
            "props": [
                ("background-color", "#263B5A"),
                ("color", "#FFFFFF"),
                ("font-weight", "bold")
            ]
        },
        {
            "selector": "td",
            "props": [
                ("color", "#263B5A")
            ]
        }
    ]
).map(
    lambda value: "color: #263B5A;"
).apply(
    lambda row: [
        "background-color: #EAF2F8"
        if row.name % 2 == 0
        else "background-color: #FFFFFF"
        for _ in row
    ],
    axis=1
)


# DISPLAY DATA
st.dataframe(
    styled_df,
    hide_index=True,
    width="stretch"
)


# CLOSE DATABASE
conn.close()
