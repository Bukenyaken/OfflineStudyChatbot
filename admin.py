import streamlit as st
import os
from retriever import build_search_index

st.set_page_config(
    page_title="Teacher Dashboard",
    page_icon="👩‍🏫"
)

st.title("👩‍🏫 Teacher Dashboard")
st.write("Manage learning materials for the Offline Study Chatbot.")

TEACHER_USERNAME = "teacher"
TEACHER_PASSWORD = "admin123"

DOCUMENT_FOLDER = "documents"

os.makedirs(DOCUMENT_FOLDER, exist_ok=True)

if "teacher_logged_in" not in st.session_state:
    st.session_state.teacher_logged_in = False


# TEACHER LOGIN
if not st.session_state.teacher_logged_in:

    st.subheader("Teacher Login")

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username == TEACHER_USERNAME and password == TEACHER_PASSWORD:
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
                    uploaded_file.name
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

        st.success("Chatbot knowledge base updated successfully!")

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