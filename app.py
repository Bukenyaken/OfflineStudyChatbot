import streamlit as st

st.set_page_config(
    page_title="Offline Study Chatbot",
    page_icon="📚"
)

st.title("📚 Offline Study Assistant")

st.write("Welcome! Ask questions using your learning materials.")

st.sidebar.title("Study Assistant")
st.sidebar.write("Offline learning support")

question = st.chat_input("Ask a question...")

if question:
    st.chat_message("user").write(question)

    st.chat_message("assistant").write(
        "Your question has been received. "
        "The local AI model will be connected in the next stage."
    )