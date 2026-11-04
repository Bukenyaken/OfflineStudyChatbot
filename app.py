import streamlit as st
from chatbot import generate_answer

st.set_page_config(
    page_title="Student Study Portal",
    page_icon="📚"
)

st.title("📚 Offline Study Chatbot")
st.write("Welcome! Ask questions using your teacher's uploaded learning materials.")

# Student chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

        if message["role"] == "assistant":
            if message.get("supported"):
                st.success("Evidence check: Supported")
            elif message.get("supported") is False:
                st.warning("Evidence check: Insufficient support")

            if message.get("sources"):
                st.write("Sources:")
                for source in message["sources"]:
                    st.write("-", source)

# Student asks a question
question = st.chat_input("Ask your study question...")

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):

        with st.spinner("Searching your study materials..."):
            result = generate_answer(question)

        st.write(result["answer"])

        if result["supported"]:
            st.success("Evidence check: Supported")
        else:
            st.warning("Evidence check: Insufficient support")

        st.caption(f"Evidence score: {result['score']}")

        if result["sources"]:
            st.write("Sources:")
            for source in result["sources"]:
                st.write("-", source)

    st.session_state.messages.append({
        "role": "assistant",
        "content": result["answer"],
        "supported": result["supported"],
        "sources": result["sources"]
    })

# Clear chat history
if st.sidebar.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()

st.sidebar.title("Student Portal")
st.sidebar.write("Study using approved learning materials.")