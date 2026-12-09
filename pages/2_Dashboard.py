"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.
"""
import base64
import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login



st.set_page_config(page_title="📋 DASHBOARD", layout="wide")

with st.sidebar:
    st.image(
        "/Users/user/Desktop/CST1510/CST1510_CW2/Covid-19 or Coronavirus with copy space 3D Render.jpg",
        use_container_width=True
    )
    st.markdown("### 🦠 CovidPedia")
    st.caption("COVID-19 Data Explorer")
    
require_login()

image_path = "/Users/user/Desktop/CST1510/CST1510_CW2/KMINE 2022_ Pandemie upozornila na důležitost infek... _ preLekára.sk.jpg"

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

st.title("COVID-19 📊DASHBOARD")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c not in ["row_id", "updated"]]

category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# filter
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("ROWS", len(df))
c2.metric(f"AVERAGE {value}", round(df[value].mean(), 2))
c3.metric(f"HIGHEST {value}", df[value].max())

# charts
left, right = st.columns(2)
left.subheader(f"TOP 10 COUNTRIES BY RECORD COUNT")
country_counts = df[category].value_counts().head(10)
left.bar_chart(country_counts)

right.subheader(f"TOP 10 COUNTRIES BY AVERAGE {value}")

average_cases = df.groupby(category)[value].mean().sort_values(ascending=False).head(10)
right.bar_chart(average_cases)

st.subheader(f"EVERY ROW: {value}")
st.line_chart(df[value].reset_index(drop=True))

st.subheader(f"TOP TEN COUNTRIES BY RECORD COUNT")
pie_data = df[category].value_counts().head(10)
st.pyplot(
    pie_data.plot.pie(
        title=f"Distribution of {category}",
        ylabel="",
        autopct="%1.1f%%",
        legend=False,
        figsize=(6, 6)
    ).get_figure())

