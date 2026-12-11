import streamlit as st
from assistant import MedicalRecordsAssistant

st.set_page_config(page_title="Medical Records Request Assistant", page_icon="🗂️", layout="centered")
st.title("🗂️ Medical Records Request Assistant")
st.caption("Group 6 · Conversational AI · Phase I prototype")
st.warning("Educational prototype only. Use synthetic examples. Do not enter real patient information. No request is submitted to a provider.")

if "mrra" not in st.session_state:
    st.session_state.mrra = MedicalRecordsAssistant()
if "messages" not in st.session_state:
    st.session_state.messages = []
if "started" not in st.session_state:
    st.session_state.started = False

col1, col2 = st.columns([1, 1])
with col1:
    if st.button("Start a new request", use_container_width=True):
        st.session_state.mrra = MedicalRecordsAssistant()
        st.session_state.messages = []
        greeting = st.session_state.mrra.start()
        st.session_state.messages.append(("assistant", greeting))
        st.session_state.started = True
with col2:
    if st.button("Reset conversation", use_container_width=True):
        response = st.session_state.mrra.reset()
        st.session_state.messages = [("assistant", response)]
        st.session_state.started = False

for role, content in st.session_state.messages:
    with st.chat_message(role):
        st.markdown(content)

if not st.session_state.started and not st.session_state.messages:
    st.info("Select **Start a new request** to begin.")
prompt = st.chat_input("Enter a detail, correction, or date range…", disabled=not st.session_state.started)
if prompt:
    st.session_state.messages.append(("user", prompt))
    answer = st.session_state.mrra.respond(prompt)
    st.session_state.messages.append(("assistant", answer))
    st.rerun()

with st.expander("Current draft state (demo/debug view)"):
    st.json(st.session_state.mrra.get_state())
