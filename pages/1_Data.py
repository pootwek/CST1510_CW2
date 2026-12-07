"""Week 11 Data page: view, search, sort and filter the earthquake data."""

import sqlite3

import streamlit as st

from app_model.db import connect_database
from app_model.records import count_records, get_all_records, get_columns, search_records
from app_model.session import require_login

st.set_page_config(page_title="Data", layout="wide")
require_login()

st.title("Data")
conn = connect_database()

try:
    df = get_all_records(conn)
    total_rows = count_records(conn)
    columns = get_columns(conn)
except sqlite3.OperationalError:
    conn.close()
    st.info("The database has no data yet. Run `python load_data.py` in the terminal first.")
    st.stop()

left, right = st.columns([1, 2])
search_column = left.selectbox("Search in column", columns)
search_text = right.text_input("Contains")
if search_text:
    df = search_records(conn, search_column, search_text)
conn.close()

if df.empty:
    st.info("No rows match your search.")
    st.stop()

# Filter by the earthquake magnitude.
if "mag" in df.columns:
    low = float(df["mag"].min())
    high = float(df["mag"].max())
    if low < high:
        chosen_range = st.slider("Magnitude range", low, high, (low, high))
        df = df[df["mag"].between(chosen_range[0], chosen_range[1])]

sort_column = st.selectbox("Sort by", df.columns)
largest_first = st.checkbox("Largest first", value=True)
df = df.sort_values(sort_column, ascending=not largest_first)

st.caption(f"Showing {len(df)} of {total_rows} total rows")
st.dataframe(df, hide_index=True)
