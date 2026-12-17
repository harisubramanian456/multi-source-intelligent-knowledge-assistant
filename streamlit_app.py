
import html
import requests
import streamlit as st


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="NEXUS AI | Knowledge Assistant",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)

API_URL = "http://127.0.0.1:8000"
REQUEST_TIMEOUT = 120


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "upload_notice" not in st.session_state:
    st.session_state.upload_notice = None

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #0B1120;
    color: #E5E7EB;
}

/* Hide Streamlit Deploy button and toolbar */

[data-testid="stToolbar"] {
    visibility: hidden !important;
    height: 0 !important;
    position: fixed !important;
}

.stDeployButton {
    display: none !important;
}

/* Hide header background */

[data-testid="stHeader"] {
    background: transparent !important;
    height: 0 !important;
}

/* Main layout */

.block-container {
    padding-top: 1rem !important;
    padding-bottom: 2rem;
    max-width: 1450px;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #263449;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 2rem;
}

/* Sidebar brand */

.brand {
    font-size: 25px;
    font-weight: 800;
    color: #F8FAFC;
    letter-spacing: 1px;
}

.brand span {
    color: #60A5FA;
}

.brand-caption {
    color: #94A3B8;
    font-size: 11px;
    letter-spacing: 2px;
    margin-top: 5px;
}

/* Hero */

.hero-tag {
    display: inline-block;
    color: #60A5FA;
    background: rgba(59, 130, 246, 0.10);
    border: 1px solid rgba(96, 165, 250, 0.25);
    border-radius: 30px;
    padding: 8px 15px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 1.8px;
    margin-bottom: 20px;
}

.hero-title {
    font-size: 43px;
    font-weight: 800;
    color: #F8FAFC;
    line-height: 1.25;
    letter-spacing: -1.5px;
}

.hero-description {
    color: #94A3B8;
    font-size: 15px;
    line-height: 1.8;
    max-width: 750px;
    margin-top: 15px;
    margin-bottom: 30px;
}

/* Metric cards */

.metric-card {
    background: #151F32;
    border: 1px solid #263449;
    border-radius: 14px;
    padding: 20px;
    min-height: 115px;
}

.metric-label {
    color: #94A3B8;
    font-size: 12px;
    font-weight: 600;
    margin-bottom: 12px;
}

.metric-value {
    color: #F8FAFC;
    font-size: 27px;
    font-weight: 800;
}

.metric-description {
    color: #64748B;
    font-size: 11px;
    margin-top: 5px;
}

/* Section headings */

.section-heading {
    font-size: 20px;
    font-weight: 700;
    color: #F8FAFC;
    margin-bottom: 5px;
}

.section-caption {
    font-size: 13px;
    color: #94A3B8;
    margin-bottom: 18px;
}

/* Document cards */

.document-card {
    background: #151F32;
    border: 1px solid #263449;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
}

.document-name {
    color: #E2E8F0;
    font-size: 14px;
    font-weight: 600;
}

.document-info {
    color: #94A3B8;
    font-size: 12px;
    margin-top: 7px;
}

/* Source cards */

.source-card {
    background: #111D30;
    border: 1px solid #293B54;
    border-left: 3px solid #3B82F6;
    border-radius: 9px;
    padding: 13px;
    margin-top: 9px;
}

.source-title {
    color: #E2E8F0;
    font-size: 13px;
    font-weight: 600;
}

.source-info {
    color: #94A3B8;
    font-size: 11px;
    margin-top: 5px;
}

/* Buttons */

.stButton > button {
    border-radius: 9px;
    border: 1px solid #334155;
    background: #1E293B;
    color: #E2E8F0;
    font-weight: 600;
    transition: 0.2s;
}

.stButton > button:hover {
    background: #2563EB;
    border-color: #3B82F6;
    color: white;
}

.stButton > button[kind="primary"] {
    background: #2563EB;
    border: none;
    color: white;
}

/* Inputs */

.stTextInput input,
.stTextArea textarea {
    background: #111D30;
    border: 1px solid #334155;
    border-radius: 9px;
    color: #F8FAFC;
}

/* Chat input */

[data-testid="stChatInput"] {
    border-color: #334155;
}

/* Tabs */

.stTabs [data-baseweb="tab-list"] {
    gap: 20px;
    border-bottom: 1px solid #263449;
}

.stTabs [data-baseweb="tab"] {
    color: #94A3B8;
    font-weight: 600;
}

.stTabs [aria-selected="true"] {
    color: #60A5FA !important;
}

/* Chat messages */

[data-testid="stChatMessage"] {
    background: #111D30;
    border: 1px solid #263449;
    border-radius: 12px;
    padding: 14px;
}

/* Divider */

hr {
    border-color: #263449;
}

/* Footer */

.footer {
    text-align: center;
    color: #64748B;
    font-size: 11px;
    padding: 25px 0 10px 0;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# API FUNCTIONS
# ============================================================

def check_api():
    try:
        response = requests.get(
            f"{API_URL}/health",
            timeout=5
        )
        return response.status_code == 200

    except requests.RequestException:
        return False


def ask_question(question):
    try:
        response = requests.post(
            f"{API_URL}/chat",
            json={"question": question},
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        st.error(f"Unable to get an answer from the API: {error}")
        return None


def upload_document(uploaded_file):
    try:
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                uploaded_file.type or "application/octet-stream"
            )
        }

        response = requests.post(
            f"{API_URL}/documents/upload",
            files=files,
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()
        return response.json()

    except requests.HTTPError:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text

        st.error(f"Upload failed: {detail}")
        return None

    except requests.RequestException as error:
        st.error(f"Unable to upload document: {error}")
        return None


def get_uploaded_documents():
    try:
        response = requests.get(
            f"{API_URL}/documents/uploaded",
            timeout=10
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException:
        return []


def get_indexed_documents():
    try:
        response = requests.get(
            f"{API_URL}/documents",
            timeout=10
        )

        response.raise_for_status()
        return response.json()

    except requests.RequestException:
        return []


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def get_document_list(data):

    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        return data.get("documents", [])

    return []


def display_sources(sources):

    if not sources:
        return

    with st.expander(
        f"📚 View sources ({len(sources)})",
        expanded=False
    ):

        for index, source in enumerate(sources, start=1):

            file_name = html.escape(
                str(source.get("file_name") or "Unknown document")
            )

            section = html.escape(
                str(source.get("section") or "General section")
            )

            page = source.get("page")

            page_text = (
                f" | Page {page}"
                if page is not None
                else ""
            )

            st.markdown(
                f"""
                <div class="source-card">
                    <div class="source-title">
                        [S{index}] {file_name}
                    </div>
                    <div class="source-info">
                        Section: {section}{page_text}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )


def display_document_card(document):

    file_name = html.escape(
        str(document.get("file_name", "Unknown document"))
    )

    chunks = document.get("chunks", 0)

    st.markdown(
        f"""
        <div class="document-card">
            <div class="document-name">
                📄 {file_name}
            </div>
            <div class="document-info">
                {chunks} indexed chunks
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("""
    <div class="brand">NEXUS <span>AI</span></div>
    <div class="brand-caption">
        INTELLIGENT KNOWLEDGE PLATFORM
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("### System Status")

    api_online = check_api()

    if api_online:
        st.success("● Backend API Connected")
    else:
        st.error("● Backend API Offline")

    st.markdown("---")

    st.markdown("### Upload Documents")

    uploaded_file = st.file_uploader(
        "Choose a document",
        type=["pdf", "docx", "txt"],
        help="Upload PDF, DOCX or TXT documents."
    )

    if st.button(
        "Upload & Process",
        type="primary",
        use_container_width=True,
        disabled=(uploaded_file is None or not api_online)
    ):

        with st.spinner(
            "Uploading, chunking and indexing document..."
        ):

            result = upload_document(uploaded_file)

        if result:
            st.session_state.upload_notice = result
            st.rerun()

    if st.session_state.upload_notice:

        notice = st.session_state.upload_notice

        st.success(
            f"Successfully processed: {notice.get('file_name', 'Document')}"
        )

        st.caption(
            f"Chunks created: {notice.get('chunks_created', 0)}"
        )

        if st.button("Dismiss notification"):
            st.session_state.upload_notice = None
            st.rerun()

    st.markdown("---")

    st.markdown("### Document Library")

    uploaded_documents = get_uploaded_documents()
    uploaded_documents = get_document_list(uploaded_documents)

    if uploaded_documents:

        for document in uploaded_documents:

            if isinstance(document, dict):
                name = document.get(
                    "file_name",
                    document.get("name", "Unknown document")
                )
            else:
                name = str(document)

            st.markdown(f"📄 {html.escape(str(name))}")

    else:
        st.caption("No uploaded documents yet.")

    st.markdown("---")

    if st.button(
        "＋ New Conversation",
        use_container_width=True
    ):

        st.session_state.messages = []
        st.session_state.pending_question = None
        st.rerun()

    st.markdown("""
    <div class="footer">
        Powered by Gemini & RAG
    </div>
    """, unsafe_allow_html=True)


# ============================================================
# HERO SECTION
# ============================================================

st.markdown("""
<div class="hero-tag">
    ✦ AI POWERED KNOWLEDGE ASSISTANT
</div>

<div class="hero-title">
    Your documents.<br>
    One intelligent conversation.
</div>

<div class="hero-description">
    Search, understand and interact with your documents
    using advanced Retrieval-Augmented Generation.
    Get contextual answers backed by document sources.
</div>
""", unsafe_allow_html=True)


# ============================================================
# DASHBOARD METRICS
# ============================================================

indexed_documents = get_indexed_documents()
indexed_documents = get_document_list(indexed_documents)

total_documents = len(indexed_documents)

total_chunks = sum(
    int(document.get("chunks", 0))
    for document in indexed_documents
    if isinstance(document, dict)
)

metric1, metric2, metric3 = st.columns(3)

with metric1:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">INDEXED DOCUMENTS</div>
            <div class="metric-value">{total_documents}</div>
            <div class="metric-description">Documents in knowledge base</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with metric2:
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">TOTAL CHUNKS</div>
            <div class="metric-value">{total_chunks}</div>
            <div class="metric-description">Processed knowledge segments</div>
        </div>
        """,
        unsafe_allow_html=True
    )

with metric3:
    st.markdown(
        """
        <div class="metric-card">
            <div class="metric-label">AI ENGINE</div>
            <div class="metric-value">Gemini</div>
            <div class="metric-description">LLM-powered answer generation</div>
        </div>
        """,
        unsafe_allow_html=True
    )


st.markdown("<br>", unsafe_allow_html=True)


# ============================================================
# MAIN NAVIGATION TABS
# ============================================================

tab_chat, tab_knowledge, tab_about = st.tabs([
    "✦ AI Assistant",
    "▤ Knowledge Base",
    "ⓘ About Project"
])


# ============================================================
# TAB 1: AI ASSISTANT
# ============================================================

with tab_chat:

    st.markdown(
        '<div class="section-heading">Ask your documents</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-caption">'
        'Ask questions and receive context-aware answers with source references.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("#### Try asking")

    suggestion_columns = st.columns(3)

    suggestions = [
        "What is the leave policy?",
        "How many casual leave days are available?",
        "How should employees request leave?"
    ]

    for index, suggestion in enumerate(suggestions):

        with suggestion_columns[index]:

            if st.button(
                suggestion,
                key=f"suggestion_{index}",
                use_container_width=True
            ):

                st.session_state.pending_question = suggestion

    st.markdown("---")

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message["role"] == "assistant":
                display_sources(message.get("sources", []))

    typed_question = st.chat_input(
        "Ask something about your documents..."
    )

    question = (
        st.session_state.pending_question
        or typed_question
    )

    if question:

        st.session_state.pending_question = None

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            if not api_online:

                answer = "The backend API is offline. Please start the FastAPI server and try again."
                sources = []

                st.error(answer)

            else:

                with st.spinner(
                    "Searching documents and generating an answer..."
                ):

                    result = ask_question(question)

                if result:

                    answer = result.get(
                        "answer",
                        "No answer was generated."
                    )

                    sources = result.get("sources", [])

                    st.markdown(answer)

                    display_sources(sources)

                else:

                    answer = "Sorry, I couldn't process your question. Please try again."
                    sources = []

                    st.warning(answer)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "sources": sources
        })

        st.rerun()


# ============================================================
# TAB 2: KNOWLEDGE BASE
# ============================================================

with tab_knowledge:

    st.markdown(
        '<div class="section-heading">Knowledge Base</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-caption">'
        'Explore documents that have been processed and indexed.'
        '</div>',
        unsafe_allow_html=True
    )

    if indexed_documents:

        st.markdown(
            f"**{total_documents} documents** · **{total_chunks} chunks indexed**"
        )

        for document in indexed_documents:

            if isinstance(document, dict):
                display_document_card(document)

    else:

        st.info(
            "Your knowledge base is currently empty. "
            "Upload a PDF, DOCX or TXT document from the sidebar."
        )


# ============================================================
# TAB 3: ABOUT PROJECT
# ============================================================

with tab_about:

    st.markdown(
        '<div class="section-heading">About NEXUS AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="section-caption">'
        'An intelligent document question-answering platform powered by RAG.'
        '</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    ### What is NEXUS AI?

    NEXUS AI is a Multi-Source Intelligent Knowledge Assistant.
    It allows users to upload multiple documents and ask natural-language
    questions. The system retrieves relevant information from the documents
    and generates contextual answers using a Large Language Model.

    ### Core Capabilities

    - Multi-format document ingestion: PDF, DOCX and TXT.
    - Text cleaning and structure-aware chunking.
    - Semantic chunking and contextual enrichment.
    - Vector embeddings and ChromaDB storage.
    - Hybrid retrieval using dense search and BM25.
    - Reciprocal Rank Fusion (RRF).
    - Cross-encoder reranking.
    - Gemini-powered answer generation.
    - Source-based answers and citations.
    - FastAPI backend and Streamlit frontend.

    ### Technology Stack
    """)

    technology_columns = st.columns(3)

    technologies = [
        ("Frontend", "Streamlit"),
        ("Backend", "FastAPI"),
        ("LLM", "Google Gemini"),
        ("Embeddings", "Sentence Transformers"),
        ("Vector Database", "ChromaDB"),
        ("Retrieval", "BM25 + Dense Search"),
        ("Ranking", "RRF + Cross Encoder"),
        ("Framework", "LangChain"),
        ("Language", "Python")
    ]

    for index, (category, technology) in enumerate(technologies):

        with technology_columns[index % 3]:

            st.markdown(
                f"""
                <div class="document-card">
                    <div class="document-info">{category}</div>
                    <div class="document-name">{technology}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

    st.markdown("---")

    st.markdown("""
    ### How it works

    1. Upload documents.
    2. Extract and clean document text.
    3. Split documents into meaningful chunks.
    4. Generate embeddings and store them in ChromaDB.
    5. Retrieve relevant information using hybrid search.
    6. Rerank the retrieved chunks.
    7. Generate answers with Gemini.
    8. Display answers with source references.
    """)


# ============================================================
# FOOTER
# ============================================================

st.markdown("""
<div class="footer">
    NEXUS AI · Multi-Source Intelligent Knowledge Assistant
    <br>
    Built with Python, Streamlit, FastAPI and Google Gemini
</div>
""", unsafe_allow_html=True)
