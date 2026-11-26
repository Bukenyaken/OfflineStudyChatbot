
import os
import json
import streamlit as st
import faiss

from document_processor import read_document_sections
from text_chunker import split_document_sections
from retriever import search_documents
from chatbot import generate_answer


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Offline Study Chatbot | Process Dashboard",
    page_icon="⚙️",
    layout="wide"
)

DOCUMENT_FOLDER = "documents"
DATABASE_FOLDER = "database"
METADATA_PATH = os.path.join(DATABASE_FOLDER, "metadata.json")
INDEX_PATH = os.path.join(DATABASE_FOLDER, "index.faiss")


# ==================================================
# SESSION PERFORMANCE TRACKING
# ==================================================

if "total_questions" not in st.session_state:
    st.session_state.total_questions = 0

if "supported_answers" not in st.session_state:
    st.session_state.supported_answers = 0

if "unsupported_answers" not in st.session_state:
    st.session_state.unsupported_answers = 0

if "retrieval_failures" not in st.session_state:
    st.session_state.retrieval_failures = 0

if "processing_errors" not in st.session_state:
    st.session_state.processing_errors = 0


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def get_documents():

    os.makedirs(DOCUMENT_FOLDER, exist_ok=True)

    return sorted([
        file for file in os.listdir(DOCUMENT_FOLDER)
        if file.lower().endswith((".pdf", ".pptx"))
        and os.path.isfile(os.path.join(DOCUMENT_FOLDER, file))
    ])


def get_knowledge_base():

    chunk_count = 0
    vector_count = 0
    metadata_available = False
    index_available = False

    if os.path.exists(METADATA_PATH):

        try:
            with open(
                METADATA_PATH, "r", encoding="utf-8"
            ) as file:

                metadata = json.load(file)

            chunk_count = len(metadata)
            metadata_available = True

        except (OSError, json.JSONDecodeError, TypeError):

            metadata_available = False

    if os.path.exists(INDEX_PATH):

        try:
            index = faiss.read_index(INDEX_PATH)
            vector_count = index.ntotal
            index_available = True

        except Exception:

            index_available = False

    return {
        "chunks": chunk_count,
        "vectors": vector_count,
        "metadata_available": metadata_available,
        "index_available": index_available
    }


def get_file_size(file_path):

    size = os.path.getsize(file_path)

    if size < 1024:
        return f"{size} bytes"

    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"

    return f"{size / (1024 * 1024):.2f} MB"


def show_model_information():

    st.header("Model and Technology Information")

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Embedding Model")

        st.markdown("**all-MiniLM-L6-v2**")

        st.write(
            "Converts document passages and student questions "
            "into numerical embeddings for semantic retrieval."
        )

        st.subheader("Vector Search Engine")

        st.markdown("**FAISS — IndexFlatIP**")

        st.write(
            "Stores and searches document vectors. "
            "Normalized vectors allow inner product search "
            "to represent cosine similarity."
        )

        st.subheader("Document Processing")

        st.markdown("**PyMuPDF and python-pptx**")

        st.write(
            "Extracts text from PDF and PowerPoint learning materials."
        )

    with col2:

        st.subheader("Language Model")

        st.markdown("**Llama 3.2:3B**")

        st.write(
            "Generates answers from retrieved learning materials "
            "through the local Ollama runtime."
        )

        st.subheader("Answer Generation")

        st.markdown("**Ollama**")

        st.write(
            "Runs the language model locally without requiring "
            "an online AI service for answer generation."
        )

        st.subheader("Evidence Checker")

        st.markdown("**Lexical Overlap Heuristic**")

        st.write(
            "Compares answer sentences with retrieved passages "
            "using word overlap and the configured 0.30 threshold. "
            "It is a support-checking heuristic, not a guarantee "
            "of factual correctness."
        )


# ==================================================
# SIDEBAR NAVIGATION
# ==================================================

st.sidebar.title("⚙️ System Dashboard")

st.sidebar.success("Local Processing Architecture")

st.sidebar.caption("Offline Study Chatbot")

st.sidebar.divider()

st.sidebar.subheader("System Components")

st.sidebar.write("**Embedding Model**")
st.sidebar.code("all-MiniLM-L6-v2")

st.sidebar.write("**Language Model**")
st.sidebar.code("llama3.2:3b")

st.sidebar.write("**Vector Database**")
st.sidebar.code("FAISS")

st.sidebar.write("**Runtime**")
st.sidebar.code("Ollama")

st.sidebar.write("**Evidence Checker**")
st.sidebar.code("Lexical overlap")

st.sidebar.divider()

page = st.sidebar.radio(
    "Dashboard Sections",
    [
        "System Overview",
        "Document Processing",
        "Question Processing"
    ]
)

st.sidebar.divider()

st.sidebar.caption("Prototype Demonstration")
st.sidebar.caption("Offline Evidence-Aware Learning")


# ==================================================
# SYSTEM OVERVIEW
# ==================================================

if page == "System Overview":

    st.title("⚙️ Offline Study Chatbot")

    st.subheader("System Process and Architecture")

    st.write(
        "An offline, evidence-aware study chatbot that processes "
        "lecturer-provided learning materials, retrieves relevant "
        "passages and checks whether generated answers are supported "
        "by the available evidence."
    )

    # ----------------------------------------------
    # SYSTEM STATUS
    # ----------------------------------------------

    st.header("System Overview")

    documents = get_documents()
    knowledge = get_knowledge_base()

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Uploaded Documents",
            len(documents)
        )

    with col2:
        st.metric(
            "Indexed Chunks",
            knowledge["chunks"]
        )

    with col3:
        st.metric(
            "FAISS Vectors",
            knowledge["vectors"]
        )

    with col4:
        st.metric(
            "Questions Processed",
            st.session_state.total_questions
        )

    if knowledge["index_available"] and knowledge["metadata_available"]:

        st.success("Knowledge base index and metadata files are available.")

    elif documents:

        st.warning(
            "Learning documents exist, but the knowledge base index "
            "or metadata may not be available."
        )

    else:

        st.info("No learning documents have been uploaded yet.")

    st.divider()

    # ----------------------------------------------
    # SYSTEM ARCHITECTURE
    # ----------------------------------------------

    st.header("System Architecture")

    st.subheader("Visual Processing Pipeline")

    st.graphviz_chart("""
    digraph G {

        rankdir=TB;

        node [
            shape=box,
            style="rounded,filled",
            fillcolor="#E8F0FE",
            color="#4169A1",
            fontname="Arial"
        ];

        A [label="Teacher uploads PDF / PPTX"];
        B [label="Text Extraction\\nPyMuPDF / python-pptx"];
        C [label="Text Chunking\\n500 words, 100 overlap"];
        D [label="Embedding Generation\\nall-MiniLM-L6-v2"];
        E [label="FAISS Vector Index"];

        F [label="Student enters question"];
        G [label="Question Embedding\\nall-MiniLM-L6-v2"];
        H [label="Retrieve Top 3 Chunks"];
        I [label="Answer Generation\\nLlama 3.2 (3B) via Ollama"];
        J [label="Evidence Checking\\nLexical overlap, threshold 0.30"];
        K [label="Final Answer or\\nInsufficient Evidence"];

        A -> B -> C -> D -> E;
        F -> G -> H -> I -> J -> K;
        E -> H [label="Relevant passages"];
    }
    """, use_container_width=True)

    st.caption(
        "The architecture illustrates document preparation "
        "and the student question-answering process."
    )

    st.divider()

    # ----------------------------------------------
    # HOW THE CHATBOT WORKS
    # ----------------------------------------------

    st.header("How the Chatbot Works")

    st.subheader("Document Preparation")

    st.markdown("""
    1. The teacher uploads PDF or PowerPoint learning materials.
    2. PyMuPDF or python-pptx extracts the document text.
    3. Extracted text is divided into chunks of 500 words.
    4. A 100-word overlap preserves context between chunks.
    5. SentenceTransformer generates numerical embeddings.
    6. FAISS indexes the document vectors for retrieval.
    """)

    st.subheader("Student Question Processing")

    st.markdown("""
    1. A student submits a question.
    2. The embedding model converts the question into a vector.
    3. FAISS retrieves the three most relevant document chunks.
    4. Llama 3.2 generates an answer using retrieved material.
    5. The evidence checker evaluates sentence-level support.
    6. The chatbot returns an answer or an insufficient-evidence response.
    """)

    st.divider()

    # ----------------------------------------------
    # DOCUMENT INTELLIGENCE
    # ----------------------------------------------

    st.header("Document Intelligence")

    st.write(
        "Overview of the learning materials available in the local "
        "document collection."
    )

    pdf_count = sum(
        1 for file in documents
        if file.lower().endswith(".pdf")
    )

    pptx_count = sum(
        1 for file in documents
        if file.lower().endswith(".pptx")
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("PDF Documents", pdf_count)
    col2.metric("PowerPoint Documents", pptx_count)
    col3.metric("Total Learning Materials", len(documents))

    if documents:

        with st.expander("View available learning materials"):

            for document in documents:

                file_path = os.path.join(
                    DOCUMENT_FOLDER, document
                )

                file_type = os.path.splitext(document)[1].upper()

                st.write(f"📄 **{document}**")

                st.caption(
                    f"Format: {file_type} | "
                    f"Size: {get_file_size(file_path)}"
                )

    else:

        st.info("Upload learning materials to populate the document collection.")

    st.divider()

    # ----------------------------------------------
    # RESEARCH PERFORMANCE RESULTS
    # ----------------------------------------------

    st.header("Research Performance Results")

    st.write(
        "Live statistics from question-processing demonstrations "
        "in the current dashboard session."
    )

    total = st.session_state.total_questions
    supported = st.session_state.supported_answers
    unsupported = st.session_state.unsupported_answers
    failures = st.session_state.retrieval_failures
    errors = st.session_state.processing_errors

    completed_checks = supported + unsupported

    support_rate = (
        (supported / completed_checks) * 100
        if completed_checks > 0 else 0
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Questions", total)

    col2.metric("Supported Answers", supported)

    col3.metric("Insufficient-Support Answers", unsupported)

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Evidence Support Rate",
        f"{support_rate:.1f}%"
    )

    col2.metric(
        "Retrieval Failures",
        failures
    )

    col3.metric(
        "Processing Errors",
        errors
    )

    if completed_checks > 0:

        st.progress(support_rate / 100)

    st.caption(
        "Evidence support rate is calculated from completed evidence "
        "checks. It is not a measure of overall model accuracy."
    )

    st.info(
        "These are live demonstration counters stored in the current "
        "Streamlit session. They are not permanent research results "
        "or a formal evaluation dataset."
    )

    st.divider()

    # ----------------------------------------------
    # MODEL INFORMATION
    # ----------------------------------------------

    show_model_information()


# ==================================================
# DOCUMENT PROCESSING
# ==================================================

elif page == "Document Processing":

    st.title("📄 Document Intelligence")

    st.subheader("Document Processing Pipeline")

    st.write(
        "Inspect how uploaded learning materials are detected, "
        "extracted and divided into smaller text chunks."
    )

    documents = get_documents()

    if not documents:

        st.warning(
            "No PDF or PowerPoint learning documents were found "
            "in the documents folder."
        )

    else:

        pdf_count = sum(
            1 for file in documents
            if file.lower().endswith(".pdf")
        )

        pptx_count = sum(
            1 for file in documents
            if file.lower().endswith(".pptx")
        )

        col1, col2, col3 = st.columns(3)

        col1.metric("Available Documents", len(documents))
        col2.metric("PDF Files", pdf_count)
        col3.metric("PPTX Files", pptx_count)

        st.divider()

        selected_document = st.selectbox(
            "Select a learning document",
            documents
        )

        file_path = os.path.join(
            DOCUMENT_FOLDER, selected_document
        )

        col1, col2 = st.columns(2)

        col1.metric(
            "File Format",
            os.path.splitext(selected_document)[1].upper()
        )

        col2.metric(
            "File Size",
            get_file_size(file_path)
        )

        if st.button(
            "Process Document",
            type="primary"
        ):

            try:

                with st.spinner("Extracting document text..."):

                    sections = read_document_sections(file_path)

                st.success("Document text extracted successfully.")

                st.metric(
                    "Pages or Slides Extracted",
                    len(sections)
                )

                with st.expander("View extracted document sections"):

                    for section in sections:

                        st.write(
                            f"**{section['location']}**"
                        )

                        st.write(section["text"])

                        st.divider()

                with st.spinner("Dividing text into chunks..."):

                    chunks = split_document_sections(
                        sections,
                        chunk_size=500,
                        overlap=100
                    )

                st.success("Text chunking completed successfully.")

                col1, col2, col3 = st.columns(3)

                col1.metric("Total Chunks", len(chunks))
                col2.metric("Chunk Size", "500 words")
                col3.metric("Overlap", "100 words")

                st.subheader("Generated Text Chunks")

                for number, chunk in enumerate(
                    chunks, start=1
                ):

                    with st.expander(f"View Chunk {number}"):

                        st.write(
                            "**Source Location:**",
                            chunk["location"]
                        )

                        st.write(chunk["text"])

                        st.caption(
                            f"Word count: {len(chunk['text'].split())}"
                        )

                st.info(
                    "This demonstration shows text extraction and chunking. "
                    "The existing knowledge-base indexing process is "
                    "managed separately by the chatbot's retrieval pipeline."
                )

            except Exception as error:

                st.error("Document processing failed.")

                st.code(str(error))


# ==================================================
# QUESTION PROCESSING
# ==================================================

elif page == "Question Processing":

    st.title("💬 Question Processing")

    st.subheader("Live Chatbot Process Demonstration")

    st.write(
        "Submit a question to inspect document retrieval, "
        "answer generation and evidence verification."
    )

    question = st.text_area(
        "Student Question",
        placeholder="For example: What is a problem-solving agent?",
        height=100
    )

    if st.button(
        "Run Chatbot Process",
        type="primary"
    ):

        if not question.strip():

            st.warning("Please enter a question.")

        else:

            st.session_state.total_questions += 1

            try:

                # ----------------------------------
                # STEP 1: DOCUMENT RETRIEVAL
                # ----------------------------------

                st.header("Step 1: Document Retrieval")

                with st.spinner("Searching the knowledge base..."):

                    retrieved = search_documents(
                        question,
                        top_k=3
                    )

                if not retrieved:

                    st.session_state.retrieval_failures += 1

                    st.warning(
                        "No relevant document sections were retrieved. "
                        "Check that the knowledge base has been updated."
                    )

                else:

                    st.success(
                        f"{len(retrieved)} relevant sections retrieved."
                    )

                    for number, result in enumerate(
                        retrieved, start=1
                    ):

                        with st.expander(
                            f"Retrieved Section {number}"
                        ):

                            st.write(
                                "**Source:**",
                                result["source"]
                            )

                            st.write(
                                "**Location:**",
                                result["location"]
                            )

                            st.metric(
                                "Similarity Score",
                                round(result["score"], 3)
                            )

                            st.write(result["text"])

                st.divider()

                # ----------------------------------
                # STEP 2: ANSWER GENERATION
                # ----------------------------------

                st.header("Step 2: Answer Generation")

                with st.spinner(
                    "Generating an answer using the local language model..."
                ):

                    result = generate_answer(question)

                st.write("**Generated Answer:**")

                st.info(result["answer"])

                st.divider()

                # ----------------------------------
                # STEP 3: EVIDENCE CHECKING
                # ----------------------------------

                st.header("Step 3: Evidence Verification")

                if result["supported"]:

                    st.session_state.supported_answers += 1

                    st.success("Evidence Check: Supported")

                else:

                    st.session_state.unsupported_answers += 1

                    st.warning(
                        "Evidence Check: Insufficient Support"
                    )

                st.write(result["message"])

                st.metric(
                    "Average Lexical Overlap Score",
                    round(result["score"], 3)
                )

                st.caption(
                    "The lexical overlap score measures word overlap "
                    "between generated answer sentences and retrieved "
                    "passages. It is not a probability of truth."
                )

                if result["sentence_results"]:

                    st.subheader("Sentence-Level Evidence Results")

                    for number, item in enumerate(
                        result["sentence_results"], start=1
                    ):

                        with st.expander(
                            f"Answer Sentence {number}"
                        ):

                            st.write(item["sentence"])

                            st.metric(
                                "Lexical Overlap Score",
                                round(item["score"], 3)
                            )

                            if item["supported"]:

                                st.success(
                                    "Sufficient lexical overlap"
                                )

                            else:

                                st.warning(
                                    "Insufficient lexical overlap"
                                )

                st.divider()

                # ----------------------------------
                # STEP 4: SOURCE REFERENCES
                # ----------------------------------

                st.header("Step 4: Source References")

                if result["sources"]:

                    for source in result["sources"]:

                        st.write(
                            f"📄 {source['source']} — "
                            f"{source['location']}"
                        )

                else:

                    st.info(
                        "No source references were returned."
                    )

                st.divider()

                st.success(
                    "Question processing demonstration completed."
                )

            except Exception as error:

                st.session_state.processing_errors += 1

                st.error(
                    "The question-processing operation encountered "
                    "an error."
                )

                st.code(str(error))


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "Offline Study Chatbot | Prototype Demonstration | "
    "Evidence-Aware Question Answering"
)
