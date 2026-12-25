"""Feedback dashboard: the supplied page for Session 8.

    streamlit run dashboard.py

It shows the tags and the brief your notebook saved in the outputs folder.
Until you have run the notebook, it shows the saved tags for all 300 complaints.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

HERE = Path(__file__).parent
st.set_page_config(page_title="Customer feedback", layout="wide")
st.title("Customer feedback: Larkfield Home")

complaints = pd.read_csv(HERE / "data" / "complaints_300.csv")
tags_file = HERE / "outputs" / "tags.csv"
if not tags_file.is_file():
    tags_file = HERE / "data" / "tags_300.csv"          # the saved tags, until the notebook has made its own
if not tags_file.is_file():
    st.info("There are no tags yet. Run the Session 8 notebook first: it makes them.")
    st.stop()
tags = pd.read_csv(tags_file)
table = complaints.merge(tags, on="id")

urgent = table[table["model_urgency"] == "urgent"]
first, second, third = st.columns(3)
first.metric("Complaints", len(table))
second.metric("Marked urgent", len(urgent))
third.metric("Top theme", table["model_theme"].value_counts().idxmax().replace("_", " "))

left, right = st.columns(2)
with left:
    st.subheader("Themes")
    st.bar_chart(table["model_theme"].value_counts())
with right:
    st.subheader("Delivery complaints by postcode area")
    delivery = table.dropna(subset=["postcode_area"])    # the rows that have a postcode area
    st.bar_chart(delivery["postcode_area"].value_counts())

st.subheader("The brief")
brief = HERE / "outputs" / "brief.md"
if brief.is_file():
    language = st.radio("Language", ["English", "Español"], horizontal=True)
    spanish = HERE / "outputs" / "brief_es.md"
    if language == "Español" and spanish.is_file():
        brief = spanish
    st.markdown(brief.read_text(encoding="utf-8"))
else:
    st.info("Run the notebook to write the brief. It will appear here.")

st.subheader("Urgent complaints")
theme = st.selectbox("Theme", ["all"] + sorted(urgent["model_theme"].unique()))
shown = urgent
if theme != "all":
    shown = urgent[urgent["model_theme"] == theme]
st.dataframe(shown[["id", "date", "model_theme", "text"]], hide_index=True)
