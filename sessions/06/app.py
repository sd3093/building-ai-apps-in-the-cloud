"""Claims tracker: the app shell for Session 6 and Project 1.

    streamlit run app.py

The page is supplied. The reading and the rules come from my_claims.py,
the file your notebook writes, so the app does whatever your functions do.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

from my_claims import extract_claim, review_reasons

HERE = Path(__file__).parent
SAMPLES = HERE / "data" / "claims"
UPLOADS = HERE / "outputs" / "uploads"

st.set_page_config(page_title="Claims tracker", layout="wide")
st.title("Claims tracker")
st.caption("Read a delivery damage claim form, apply the rules, and add it to the tracker.")

if "tracker" not in st.session_state:
    st.session_state.tracker = []

left, right = st.columns(2)
with left:
    uploaded = st.file_uploader("Upload a claim form", type=["jpg", "jpeg", "png"])
    names = []
    for path in sorted(SAMPLES.glob("*.jpg")):
        names.append(path.name)
    sample = st.selectbox("or pick a sample form", names)
    if uploaded is not None:
        UPLOADS.mkdir(parents=True, exist_ok=True)
        form = UPLOADS / uploaded.name
        form.write_bytes(uploaded.getvalue())
    else:
        form = SAMPLES / sample
    st.image(str(form), caption=form.name)

with right:
    if st.button("Read this form", type="primary"):
        with st.spinner("Reading the form"):
            claim = extract_claim(form)
            reasons = review_reasons(claim)
        row = {"file": form.name}
        row.update(claim.model_dump())              # the claim's fields, as a dictionary
        if reasons:
            row["needs_a_person"] = "yes"
        else:
            row["needs_a_person"] = "no"
        row["why"] = "; ".join(reasons)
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

st.subheader("Tracker")
if st.session_state.tracker:
    tracker = pd.DataFrame(st.session_state.tracker)
    st.dataframe(tracker, hide_index=True)
    st.download_button("Download the tracker as CSV", tracker.to_csv(index=False), "tracker.csv", "text/csv")
else:
    st.write("No claims read yet.")
