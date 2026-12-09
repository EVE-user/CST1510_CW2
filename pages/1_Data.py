"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st
import base64

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login


st.set_page_config(page_title="📑 DATA", layout="wide")

with st.sidebar:
    st.image(
        "/Users/user/Desktop/CST1510/CST1510_CW2/Covid-19 or Coronavirus with copy space 3D Render.jpg",
        use_container_width=True
    )
    st.markdown("### 🦠 CovidPedia")
    st.caption("COVID-19 Data Explorer")

require_login()

image_path = "/Users/user/Desktop/CST1510/CST1510_CW2/Cutaneous Manifestations of COVID-19 in Special Populations.jpg"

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

st.title("DATA 🗃️")
conn = connect_database()

try:
    df = get_all_records(conn)
except Exception:          # the records table does not exist yet
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

# search
left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", get_columns(conn))
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)

# sort
sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.subheader("📊DATA OVERVIEW")
col1,col2, col3 = st.columns(3)
col1.metric("TOTAL RECORDS", len(df))
col2.metric("TOTAL COLUMNS", len(df.columns))
col3.metric("MISSING VALUES", df.isnull().sum().sum())

st.caption(f"Showing {len(df)} of {count_records(conn)} rows")
styled_df = df.style.set_table_styles(
    [{"selector": "th", 
      "props": [("background-color",
                                   "#263B5A"),
                                   ("color", "#FFFFFF"),
                                     ("font-weight", "bold")]},
                                     {"selector": "td",
                                      "props":[
                                          ("color", "#263B5A"),
                                      ]}]).map(lambda value: "color: #263B5A;").apply(
                                          lambda row: ["background-color: #EAF2F8" 
                                                              if row.name % 2 == 0 else "background-color: #FFFFFF" for _ in row],
                                                                  axis=1)

st.dataframe(styled_df, hide_index=True)
conn.close()