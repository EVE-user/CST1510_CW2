
"""
pages/3_Manage.py - Week 11: add, edit and delete rows.
"""

import base64
import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_login
from pathlib import Path


st.set_page_config(page_title="🗂️ MANAGE", layout="wide")


# CHECK LOGIN
require_login()


# BACKGROUND IMAGE
image_path = str(Path(__file__).resolve().parent.parent / "The Impact of EMR in Long-Term Care Settings.jpg")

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

df = get_all_records(conn)

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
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


# ADD, EDIT AND DELETE TABS
add_tab, edit_tab, delete_tab = st.tabs(
    ["Add a row", "Edit a value", "Delete a row"]
)


# ADD A ROW
with add_tab:

    with st.form("add_form"):

        values = {}

        for column in columns:

            if is_number[column]:
                values[column] = st.number_input(column, value=0.0)
            else:
                values[column] = st.text_input(column)

        if st.form_submit_button("Add row"):
            add_record(conn, values)
            st.success("Row added.")


# EDIT A VALUE
with edit_tab:

    row_id = st.number_input(
        "row_id (shown on the Data page)",
        min_value=1,
        step=1,
        key="edit_id"
    )

    column = st.selectbox(
        "Column to change",
        columns,
        key="edit_col"
    )

    if is_number[column]:
        new_value = st.number_input(
            "New value",
            value=0.0,
            key="edit_number"
        )
    else:
        new_value = st.text_input(
            "New value",
            key="edit_text"
        )

    if st.button("Save change"):

        if update_record(conn, int(row_id), column, new_value):
            st.success("Updated.")
        else:
            st.error("No row has that id.")


# DELETE A ROW
with delete_tab:

    delete_id = st.number_input(
        "row_id of the row to delete",
        min_value=1,
        step=1,
        key="delete_id"
    )

    sure = st.checkbox("Yes, delete it for good")

    if st.button("Delete row", disabled=not sure):

        if delete_record(conn, int(delete_id)):
            st.success("Deleted.")
        else:
            st.error("No row has that id.")


# CLOSE DATABASE
conn.close()
