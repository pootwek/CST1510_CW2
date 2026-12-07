# Question: Which magnitude type has the highest average earthquake magnitude?
"""Week 11 Dashboard page: show summary numbers and charts."""

import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Earthquake Dashboard")
st.caption("Question: Which magnitude type has the highest average magnitude?")

conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [column for column in df.select_dtypes("number").columns if column != "row_id"]

category_default = text_columns.index("mag_type") if "mag_type" in text_columns else 0
value_default = number_columns.index("mag") if "mag" in number_columns else 0
category = st.sidebar.selectbox("Group by (text column)", text_columns, index=category_default)
value = st.sidebar.selectbox("Measure (number column)", number_columns, index=value_default)

choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

col1, col2, col3 = st.columns(3)
col1.metric("Rows", len(df))
col2.metric(f"Average {value}", round(df[value].mean(), 2))
col3.metric(f"Highest {value}", df[value].max())

left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())

st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))
