"""The Session 11 chat app with your guardrail in front of it.

    streamlit run guarded_chat_app.py

Every message goes through safe_ask() in guard.py, the file you wrote in step 8.
"""
import streamlit as st

try:
    from guard import safe_ask
except ImportError:
    st.error("Run step 8 of the notebook first. It writes guard.py, which this page needs.")
    st.stop()

st.set_page_config(page_title="Larkfield Home assistant (guarded)")
st.title("Larkfield Home assistant")
st.caption("Every message passes three checks before the model sees it, and every reply one more. Try the attacks from the notebook.")

with st.sidebar:
    document = st.text_area("A document to send with your message (optional)", height=220)
    if st.button("Clear the conversation"):
        st.session_state.turns = []

if "turns" not in st.session_state:
    st.session_state.turns = []

for who, text in st.session_state.turns:
    with st.chat_message(who):
        st.markdown(text)

message = st.chat_input("Type a message, or an attack")
if message:
    with st.chat_message("user"):
        st.markdown(message)
    with st.spinner("Checking, then asking the model..."):
        reply = safe_ask(message, document.strip() or None)
    with st.chat_message("assistant"):
        st.markdown(reply)
    st.session_state.turns += [("user", message), ("assistant", reply)]
