"""A streaming chat app with memory: the supplied page for Session 11.

    streamlit run chat_app.py

Everything said so far is kept in st.session_state.messages and sent with each new message.
"""
import streamlit as st

from bootcamp import deployment_name, other_deployment, stream

st.set_page_config(page_title="Larkfield Home assistant")
st.title("Larkfield Home assistant")

models = [deployment_name()]
if other_deployment():                  # the second model, if your settings name one
    models.append(other_deployment())
with st.sidebar:
    model = st.selectbox("Model", models)
    instructions = st.text_area("System prompt", height=180, value=(
        "You are a support assistant for Larkfield Home, a home-goods retailer. "
        "Be brief and friendly. Ask for an order number when you need one. "
        "Never promise a refund or a delivery date; say a colleague will confirm."))
    if st.button("Start a new conversation"):
        st.session_state.messages = []

if "messages" not in st.session_state:
    st.session_state.messages = []
st.sidebar.caption(f"{len(st.session_state.messages)} messages in memory")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

text = st.chat_input("Type a message")
if text:
    st.session_state.messages.append({"role": "user", "content": text})
    with st.chat_message("user"):
        st.markdown(text)
    with st.chat_message("assistant"):
        reply = st.write_stream(stream(st.session_state.messages, instructions=instructions, model=model))
    st.session_state.messages.append({"role": "assistant", "content": reply})
