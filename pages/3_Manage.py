
"""
pages/3_Manage.py - Week 11: add, edit and delete rows.
"""

import base64
from pathlib import Path

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import (
    add_record,
    delete_record,
    get_all_records,
    get_columns,
    load_csv,
    update_record
)
from app_model.session import require_login


PROJECT_FOLDER = Path(__file__).resolve().parent.parent

st.set_page_config(page_title="🗂️ MANAGE", layout="wide")

require_login()


# BACKGROUND IMAGE
image_path = PROJECT_FOLDER / "The Impact of EMR in Long-Term Care Settings.jpg"

with open(image_path, "rb") as image:
    encoded_image = base64.b64encode(image.read()).decode()

st.markdown(
    f"""
    <style>
    .stApp {{
        background-image: url("data:image/jpeg;base64,{encoded_image}");
        background-size: cover;
        background-position: center;
        background-repeat: no-repeat;
        background-attachment: fixed;
    }}
    </style>
    """,
    unsafe_allow_html=True
)


# PAGE TITLE
st.title("MANAGE THE DATA 📝")


# CONNECT TO DATABASE
conn = connect_database()


# CREATE RECORDS TABLE IF IT DOES NOT EXIST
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
        st.error("COVID-19 dataset DATA/raw.csv not found.")
        conn.close()
        st.stop()


df = get_all_records(conn)

if df.empty:
    st.info("The database is empty.")
    conn.close()
    st.stop()


columns = get_columns(conn)

is_number = {
    c: pd.api.types.is_numeric_dtype(df[c])
    for c in columns
}


# FIND A RECORD
st.subheader("🔎 Find a Record")

preview_id = st.number_input(
    "ENTER ROW ID TO PREVIEW 👁️ :",
    min_value=1,
    step=1,
    key="preview_id"
)

if st.button("Preview Record"):
    record = df[df["row_id"] == preview_id]

    if record.empty:
        st.warning("No row has that id.")
    else:
        st.dataframe(record, hide_index=True)


# ADD, EDIT AND DELETE
tab1, tab2, tab3, tab4 = st.tabs(
    ["➕ Add Record", "✏️ Edit Record", "🗑️ Delete Record", "📋 Preview Data"]
)


with tab1:
    st.subheader("Add a New Record")

    with st.form("add_record_form"):
        new_values = {}

        for column in columns:
            if is_number[column]:
                new_values[column] = st.number_input(
                    column,
                    value=0.0,
                    key=f"add_{column}"
                )
            else:
                new_values[column] = st.text_input(
                    column,
                    key=f"add_{column}"
                )

        submitted = st.form_submit_button("Add Record")

        if submitted:
            add_record(conn, new_values)
            st.success("Record added successfully!")
            st.rerun()


with tab2:
    st.subheader("Edit an Existing Record")

    row_id = st.number_input(
        "Enter the row ID to edit:",
        min_value=1,
        step=1,
        key="edit_row_id"
    )

    column_to_edit = st.selectbox(
        "Select a column:",
        columns,
        key="edit_column"
    )

    new_value = st.text_input("Enter the new value:")

    if st.button("Update Record"):
        update_record(conn, row_id, column_to_edit, new_value)
        st.success("Record updated successfully!")
        st.rerun()


with tab3:
    st.subheader("Delete a Record")

    delete_id = st.number_input(
        "Enter the row ID to delete:",
        min_value=1,
        step=1,
        key="delete_row_id"
    )

    if st.button("Delete Record"):
        delete_record(conn, delete_id)
        st.success("Record deleted successfully!")
        st.rerun()


with tab4:
    st.subheader("All Records")
    st.dataframe(get_all_records(conn), hide_index=True, use_container_width=True)


conn.close()