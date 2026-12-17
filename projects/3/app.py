"""The policy assistant: the supplied app shell for Project 3.

    streamlit run app.py

It answers with your pieces through engine.py, and shows the sources under each answer.
"""
import os
import sys
import time
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))   # a web host has not installed the course helper: use this repository's copy

import engine

st.set_page_config(page_title="Policy assistant")
st.title("Policy assistant")
st.caption("Answers come from the project's documents, with their sources. Each question is answered by itself. "
           "This is a course project, not official advice.")

# On the web the app asks for an access code, so that strangers cannot spend your Azure budget.
# The hosting service hands the app APP_ACCESS_CODE as a secret. In your Codespace it is not set, and nothing is asked.
code = os.environ.get("APP_ACCESS_CODE")
if code and st.session_state.get("code") != code:
    entered = st.text_input("Access code", type="password")
    if entered == code:
        st.session_state.code = code
        st.rerun()
    if entered:
        st.error("That is not the code.")
    st.stop()

if "turns" not in st.session_state:
    st.session_state.turns = []


def show_sources(sources, cited):
    with st.expander(f"Sources: {len(cited)} of {len(sources)} cited"):
        for number, source in enumerate(sources, start=1):
            st.markdown(f"**[{number}] {source['title']}** ({'cited' if number in cited else 'not cited'})")
            st.text(source["text"][:900])


for turn in st.session_state.turns:
    with st.chat_message("user"):
        st.markdown(turn["question"])
    with st.chat_message("assistant"):
        st.markdown(turn["text"])
        show_sources(turn["sources"], turn["cited"])

question = st.chat_input("Ask about leave or telework for federal employees")
if question:
    with st.chat_message("user"):
        st.markdown(question)
    started = time.perf_counter()
    with st.spinner("Searching the documents..."):
        sources, pieces = engine.answer_live(question)
    with st.chat_message("assistant"):
        try:
            text = st.write_stream(pieces)
        except RuntimeError as problem:
            if not engine.refused(problem):
                raise
            text = engine.BLOCKED
            st.warning(text)
        result = engine.result_for(question, sources, text, started)      # works out the citations and writes the log
        show_sources(sources, result["cited"])
    st.session_state.turns.append(result)
