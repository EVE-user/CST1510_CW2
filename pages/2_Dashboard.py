"""
pages/2_Dashboard.py - Week 11: numbers and charts about the data.
"""

import base64
from pathlib import Path

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

from app_model.db import connect_database
from app_model.records import get_all_records, load_csv
from app_model.session import require_login


st.set_page_config(
    page_title="DASHBOARD",
    layout="wide",
    page_icon="📋"
)


# CHECK LOGIN
require_login()


# PROJECT FOLDER
PROJECT_FOLDER = Path(__file__).resolve().parent.parent


# DASHBOARD STYLING
st.markdown("""
<style>
div[data-testid="stMetric"] {
    min-height: 125px;
    height: 125px;
    padding: 20px;
    border: 1px solid rgba(128, 128, 128, 0.3);
    border-radius: 12px;
    display: flex;
    flex-direction: column;
    justify-content: center;
}
</style>
""", unsafe_allow_html=True)


# BACKGROUND IMAGE
image_path = (
    PROJECT_FOLDER
    / "KMINE 2022_ Pandemie upozornila na důležitost infek... _ preLekára.sk.jpg"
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
    st.warning("Background image not found. Please check its filename.")


# DASHBOARD TITLE
st.title("COVID-19 📊 DASHBOARD")


# LOAD DATA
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


# IDENTIFY COUNTRY COLUMN
if "country" in df.columns:
    category = "country"
else:
    text_columns = list(
        df.select_dtypes(exclude="number").columns
    )

    if not text_columns:
        st.warning("No country or text column was found.")
        st.stop()

    category = text_columns[0]


# NUMERIC COLUMNS
number_columns = [
    column
    for column in df.select_dtypes("number").columns
    if column not in ["row_id", "updated"]
]

if not number_columns:
    st.warning("The dataset has no numeric columns.")
    st.stop()


# SIDEBAR FILTERS
st.sidebar.header("Dashboard filters")

value = st.sidebar.selectbox(
    "Select a measure",
    number_columns,
    index=number_columns.index("cases")
    if "cases" in number_columns else 0
)

choices = sorted(df[category].dropna().unique())

chosen = st.sidebar.multiselect(
    "Select countries",
    choices,
    default=choices
)

df = df[df[category].isin(chosen)].copy()
df[value] = pd.to_numeric(df[value], errors="coerce")
df = df.dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()


# HEADLINE NUMBERS
c1, c2, c3 = st.columns(3)

c1.metric(
    "🌍 COUNTRIES",
    f"{df[category].nunique():,}"
)

c2.metric(
    f"📊 AVERAGE {value.upper()}",
    f"{df[value].mean():,.2f}"
)

c3.metric(
    f"📈 HIGHEST {value.upper()}",
    f"{df[value].max():,.0f}"
)


# TOP 10 COUNTRIES
top_countries = (
    df.groupby(category)[value]
    .sum()
    .sort_values(ascending=False)
    .head(10)
)


# BAR AND PIE CHARTS
left, right = st.columns(2, gap="large")

with left:
    st.subheader(f"TOP 10 COUNTRIES BY {value.upper()}")

    figure, ax = plt.subplots(figsize=(7, 6))

    top_countries.sort_values().plot(
        kind="barh",
        ax=ax
    )

    ax.set_xlabel(
        "Number of cases"
        if value == "cases"
        else value.replace("_", " ").title()
    )
    ax.set_ylabel("Country")
    ax.set_title("Countries with the highest values")

    ax.xaxis.set_major_formatter(
        FuncFormatter(lambda x, _: f"{x:,.0f}")
    )

    ax.grid(axis="x", linestyle="--", alpha=0.4)
    ax.set_axisbelow(True)

    figure.tight_layout()

    st.pyplot(figure, use_container_width=True)
    plt.close(figure)


with right:
    st.subheader(f"SHARE OF TOP 10 COUNTRIES BY {value.upper()}")

    figure, ax = plt.subplots(figsize=(7, 6))

    ax.pie(
        top_countries.values,
        labels=top_countries.index,
        autopct="%1.1f%%",
        startangle=90,
        labeldistance=1.15,
        pctdistance=0.75
    )

    ax.set_title(
        "Percentage distribution",
        pad=30
    )

    ax.axis("equal")

    figure.subplots_adjust(
        top=0.82,
        bottom=0.08,
        left=0.05,
        right=0.95
    )

    st.pyplot(figure, use_container_width=True)
    plt.close(figure)


# LINE CHART
st.subheader(f"{value.upper()} COMPARISON ACROSS TOP 20 COUNTRIES")

top_twenty = (
    df.groupby(category)[value]
    .sum()
    .nlargest(20)
    .reset_index()
    .sort_values(category)
    .set_index(category)
)

st.line_chart(
    top_twenty,
    height=350
)

st.caption(
    "This chart compares the selected measure across the 20 countries "
    "with the highest values, arranged alphabetically. It does not show "
    "changes over time."
)