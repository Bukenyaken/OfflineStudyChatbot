import streamlit as st
import os
from chatbot import generate_answer
from retriever import build_search_index

st.set_page_config(
    page_title="Offline Study Chatbot",
    page_icon="📚",
    layout="centered"
)

DOCUMENT_FOLDER = "documents"
os.makedirs(DOCUMENT_FOLDER, exist_ok=True)

TEACHER_USERNAME = "teacher"
TEACHER_PASSWORD = "admin123"

# SESSION STATE
if "messages" not in st.session_state:
    st.session_state.messages = []

if "teacher_logged_in" not in st.session_state:
    st.session_state.teacher_logged_in = False


# SIDEBAR NAVIGATION
st.sidebar.title("📚 Offline Study Portal")

page = st.sidebar.radio(
    "Navigation",
    ["Student Chat", "Admin Upload"]
)

st.sidebar.divider()
st.sidebar.write("Offline learning support.")


# ==================================
# STUDENT CHAT
# ==================================

if page == "Student Chat":

    st.title("📚 Offline Study Chatbot")

    st.write(
        "Ask questions using learning materials "
        "uploaded by your teacher."
    )

    def display_message(message):

        st.write(message["content"])

        if message["role"] == "assistant":

            if message.get("supported"):
                st.success("Evidence check: Supported")
            else:
                st.warning("Evidence check: Insufficient support")

            st.caption(message.get("message", ""))

            if message.get("sentence_results"):

                with st.expander("View sentence-level evidence"):

                    for item in message["sentence_results"]:

                        st.write(item["sentence"])
                        st.write(
                            f"Evidence score: {item['score']}"
                        )

                        if item["supported"]:
                            st.success("Supported")
                        else:
                            st.warning("Not sufficiently supported")

            if message.get("sources"):

                st.write("**Source documents and locations:**")

                for source in message["sources"]:

                    st.write(
                        f"- {source['source']} — "
                        f"{source['location']}"
                    )


    # DISPLAY PREVIOUS CONVERSATIONS
    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            display_message(message)


    # STUDENT QUESTION INPUT
    question = st.chat_input("Ask your study question...")

    if question:

        user_message = {
            "role": "user",
            "content": question
        }

        st.session_state.messages.append(user_message)

        with st.chat_message("user"):
            st.write(question)

        with st.chat_message("assistant"):

            with st.spinner(
                "Searching study materials and checking evidence..."
            ):

                result = generate_answer(question)

            assistant_message = {
                "role": "assistant",
                "content": result["answer"],
                "supported": result["supported"],
                "score": result["score"],
                "message": result["message"],
                "sentence_results": result["sentence_results"],
                "sources": result["sources"]
            }

            display_message(assistant_message)

            st.session_state.messages.append(assistant_message)


    if st.sidebar.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()


# ==================================
# ADMIN UPLOAD
# ==================================

elif page == "Admin Upload":

    st.title("👩‍🏫 Teacher Dashboard")

    st.write(
        "Manage learning materials for the Offline Study Chatbot."
    )

    # TEACHER LOGIN
    if not st.session_state.teacher_logged_in:

        st.subheader("Teacher Login")

        username = st.text_input("Username")

        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login"):

            if (
                username == TEACHER_USERNAME
                and password == TEACHER_PASSWORD
            ):

                st.session_state.teacher_logged_in = True
                st.rerun()

            else:
                st.error("Incorrect username or password.")

    # TEACHER DASHBOARD
    else:

        st.success("Welcome, Teacher!")

        st.subheader("Upload Learning Materials")

        uploaded_files = st.file_uploader(
            "Select PDF or PowerPoint files",
            type=["pdf", "pptx"],
            accept_multiple_files=True
        )

        if st.button("Upload Documents"):

            if uploaded_files:

                for uploaded_file in uploaded_files:

                    file_path = os.path.join(
                        DOCUMENT_FOLDER,
                        os.path.basename(uploaded_file.name)
                    )

                    with open(file_path, "wb") as file:
                        file.write(uploaded_file.getbuffer())

                st.success("Documents uploaded successfully!")

            else:
                st.warning("Please select at least one document.")

        st.divider()

        st.subheader("Update Chatbot Knowledge Base")

        st.write(
            "After uploading learning materials, click below "
            "to make them available to the chatbot."
        )

        if st.button("Update Knowledge Base"):

            with st.spinner("Processing learning materials..."):

                build_search_index()

            st.success(
                "Chatbot knowledge base updated successfully!"
            )

        st.divider()

        st.subheader("Uploaded Learning Materials")

        files = [
            file for file in os.listdir(DOCUMENT_FOLDER)
            if file.lower().endswith((".pdf", ".pptx"))
        ]

        if files:

            for file in files:
                st.write("📄", file)

        else:
            st.info("No learning materials uploaded yet.")

        if st.button("Logout"):

            st.session_state.teacher_logged_in = False
            st.rerun()