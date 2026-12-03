import streamlit as st
from agent import ask

st.set_page_config(page_title="SAP MM P2P AI Agent", page_icon="📦")
st.title("📦 SAP MM Procure-to-Pay AI Agent")
st.caption("Ask about overdue Purchase Orders, Goods Receipts, or Invoice Price Variances.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask a question (e.g., Which purchase orders are overdue?)"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Checking SAP MM records..."):
            reply = ask(prompt)
        st.markdown(reply)

    st.session_state.messages.append({"role": "assistant", "content": reply})