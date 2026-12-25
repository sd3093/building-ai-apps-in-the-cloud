"""Claims tracker: the supplied app shell for Project 1.

    streamlit run app.py

It imports your five pieces from claims.py, so it does whatever they do.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

import claims
from run_tracker import tracker_row

HERE = Path(__file__).parent
FORMS = HERE / "data" / "forms"
UPLOADS = HERE / "outputs" / "uploads"

st.set_page_config(page_title="Claims tracker", layout="wide")
st.title("Claims tracker")

if "tracker" not in st.session_state:
    st.session_state.tracker = []

read_tab, tracker_tab = st.tabs(["Read a form", "Tracker"])

with read_tab:
    left, right = st.columns(2)
    with left:
        uploaded = st.file_uploader("Upload a claim form", type=["jpg", "jpeg", "png"])
        samples = []
        for path in sorted(FORMS.glob("*.jpg")):
            samples.append(path.name)
        sample = None
        if samples:
            sample = st.selectbox("or pick a project form", samples)
        form = None
        if uploaded is not None:
            UPLOADS.mkdir(parents=True, exist_ok=True)
            form = UPLOADS / uploaded.name
            form.write_bytes(uploaded.getvalue())
        elif sample:
            form = FORMS / sample
        if form is not None:
            st.image(str(form), caption=form.name)
        else:
            st.info("Upload a form to begin.")
    with right:
        if form is not None and st.button("Read this form", type="primary"):
            with st.spinner("Reading the form"):
                claim = claims.extract_claim(form)
            row = tracker_row(form, claim)
            kept = []
            for old in st.session_state.tracker:
                if old["file"] != form.name:            # a form read again replaces its old row
                    kept.append(old)
            st.session_state.tracker = kept + [row]
            st.session_state.latest = row
        latest = st.session_state.get("latest")
        if latest:
            if latest["needs_a_person"] == "yes":
                st.warning("Needs a person: " + latest["why"])
            else:
                st.success("No follow-up needed")
            fields = {}
            for key, value in latest.items():
                if key not in ("file", "needs_a_person", "why"):
                    fields[key] = str(value)
            st.table(pd.DataFrame({"value": fields}))

with tracker_tab:
    if st.session_state.tracker:
        tracker = pd.DataFrame(st.session_state.tracker)
        st.metric("Claims that need a person", len(tracker[tracker["needs_a_person"] == "yes"]))
        st.dataframe(tracker, hide_index=True)
        st.download_button("Download the tracker as CSV", tracker.to_csv(index=False), "tracker.csv", "text/csv")
    else:
        st.write("No claims read yet.")
