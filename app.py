"""
RAG Document Assistant - Streamlit Application

FILE PURPOSE:
Main Streamlit UI for the RAG document assistant. Provides an interactive
web interface for uploading documents, asking questions, and viewing results.

ARCHITECTURE:
- Sidebar: File upload, document management, settings
- Main Area: Tabbed interface (Chat, Summaries, Compare)
- Session State: Persistent state across reruns (RAG engine, chat history)

KEY FEATURES:
1. Chat Q&A: Interactive conversation with source citations
2. Document Summaries: Generate comprehensive summaries
3. Document Comparison: Side-by-side analysis of multiple docs

DESIGN DECISIONS:
- Wide Layout: Better for reading generated text
- Session State Persistence: RAG engine initialized once, reused across reruns
- Temporary File Handling: Upload → temp file → process → delete
- Custom CSS: Professional styling with proper text width utilization
"""

import sys
from pathlib import Path
from typing import List, Optional

import streamlit as st

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from src.config import settings, APP_NAME, APP_VERSION, APP_DESCRIPTION
from src.rag_engine import DocumentRAG, RAGError
from src.utils.logger import get_logger
from src.utils.validators import ValidationError

logger = get_logger(__name__)


# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title=f"{APP_NAME} v{APP_VERSION}",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================================
# CUSTOM CSS
# ============================================================================

def load_custom_css():
    """Apply custom CSS for professional styling."""
    st.markdown("""
    <style>
        /* Main container */
        .main {
            padding: 1rem;
            max-width: 100%;
        }

        /* Headers */
        h1 {
            color: #1f77b4;
            font-weight: 600;
        }

        h2 {
            color: #2c3e50;
            margin-top: 1rem;
        }

        h3 {
            color: #2c3e50;
            margin-top: 1.5rem;
            margin-bottom: 1rem;
        }

        /* Chat messages */
        .stChatMessage {
            padding: 1rem;
            border-radius: 0.5rem;
            margin-bottom: 0.5rem;
        }

        /* Citations */
        .citation {
            background-color: #f0f2f6;
            padding: 0.5rem;
            border-radius: 0.25rem;
            margin: 0.25rem 0;
            font-size: 0.9em;
            border-left: 3px solid #1f77b4;
        }

        /* Document cards */
        .doc-card {
            background-color: #ffffff;
            padding: 1rem;
            border-radius: 0.5rem;
            border: 1px solid #e0e0e0;
            margin-bottom: 0.5rem;
        }

        /* Success/info boxes */
        .success-box {
            background-color: #d4edda;
            color: #155724;
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 0.5rem 0;
        }

        /* Warning boxes */
        .warning-box {
            background-color: #fff3cd;
            color: #856404;
            padding: 1rem;
            border-radius: 0.5rem;
            margin: 0.5rem 0;
        }

        /* Text content - better width utilization */
        .stMarkdown {
            max-width: 100%;
        }

        /* Improve text readability */
        p {
            line-height: 1.6;
            margin-bottom: 1rem;
        }

        /* Lists */
        ul, ol {
            margin-left: 1.5rem;
            margin-bottom: 1rem;
        }

        li {
            margin-bottom: 0.5rem;
        }

        /* Sidebar */
        .css-1d391kg {
            background-color: #f8f9fa;
        }

        /* Hide streamlit branding */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        /* Full width containers */
        .block-container {
            max-width: 100%;
            padding-left: 2rem;
            padding-right: 2rem;
        }
    </style>
    """, unsafe_allow_html=True)


# ============================================================================
# SESSION STATE INITIALIZATION
# ============================================================================

def initialize_session_state():
    """
    Initialize session state variables.

    STREAMLIT SESSION STATE:
    Streamlit reruns the script on every interaction. Session state persists
    data across these reruns, allowing us to maintain RAG engine, chat history, etc.

    WHY THIS MATTERS:
    - Without session state: RAG engine would reinitialize on every button click
    - With session state: Initialize once, reuse forever (much faster)
    """
    if 'rag_engine' not in st.session_state:
        st.session_state.rag_engine = None  # Will be initialized lazily

    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []  # Stores Q&A exchanges

    if 'processed_docs' not in st.session_state:
        st.session_state.processed_docs = []  # Track loaded documents

    if 'uploaded_files_cache' not in st.session_state:
        st.session_state.uploaded_files_cache = {}  # Cache to avoid reprocessing

    if 'initialized' not in st.session_state:
        st.session_state.initialized = False  # Track initialization status


def initialize_rag_engine():
    """
    Initialize or get existing RAG engine.

    LAZY INITIALIZATION:
    Only creates RAG engine when needed (on first access).
    Subsequent calls return the cached instance.

    PERSISTENCE:
    ChromaDB's PersistentClient means documents survive app restarts!
    We check for existing documents and restore them to session state.
    """
    if st.session_state.rag_engine is None:
        try:
            with st.spinner("🚀 Initializing RAG engine..."):
                rag = DocumentRAG()
                st.session_state.rag_engine = rag
                st.session_state.initialized = True

                # Check for existing documents in vector store (from previous sessions)
                existing_docs = rag.get_document_list()
                if existing_docs:
                    st.session_state.processed_docs = existing_docs
                    logger.info(f"Restored {len(existing_docs)} documents from vector store")

                return rag
        except Exception as e:
            logger.error(f"Failed to initialize RAG engine: {e}", exc_info=True)
            st.error(f"❌ Failed to initialize RAG engine: {e}")
            return None

    return st.session_state.rag_engine


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def process_uploaded_file(uploaded_file, rag: DocumentRAG) -> bool:
    """
    Process a single uploaded file through the RAG pipeline.

    FILE PROCESSING FLOW:
    1. Save Streamlit upload to temp file (Streamlit keeps files in memory)
    2. Load document and extract text (PDF/TXT/DOCX)
    3. Chunk text and generate embeddings
    4. Store in ChromaDB vector database
    5. Clean up temp file (important for security/disk space)

    DOCUMENT NAMING:
    Converts "my_file_name.pdf" → "My File Name" (title case, user-friendly)

    Args:
        uploaded_file: Streamlit UploadedFile object
        rag: RAG engine instance

    Returns:
        True if successful, False otherwise
    """
    try:
        # Save uploaded file to temporary location
        # Streamlit keeps uploads in memory, we need file path for processing
        temp_path = Path("temp") / uploaded_file.name
        temp_path.parent.mkdir(exist_ok=True)

        with open(temp_path, "wb") as f:
            f.write(uploaded_file.getbuffer())

        # Extract text and metadata from document
        text, metadata = rag.load_document(str(temp_path))

        # Create user-friendly document name
        # "sample_document.pdf" → "Sample Document"
        doc_name = Path(uploaded_file.name).stem.replace('_', ' ').title()

        # Process: chunk → embed → store in vector database
        num_chunks = rag.process_document(text, doc_name, metadata)

        # Clean up temp file (security: don't leave uploaded files on disk)
        temp_path.unlink()

        # Track processed documents in session state
        if doc_name not in st.session_state.processed_docs:
            st.session_state.processed_docs.append(doc_name)

        logger.info(f"Processed {doc_name}: {num_chunks} chunks")
        return True

    except (ValidationError, RAGError) as e:
        st.error(f"❌ Error processing {uploaded_file.name}: {e}")
        logger.error(f"Failed to process {uploaded_file.name}: {e}")
        return False
    except Exception as e:
        st.error(f"❌ Unexpected error processing {uploaded_file.name}: {e}")
        logger.error(f"Unexpected error processing {uploaded_file.name}: {e}", exc_info=True)
        return False


def display_citation(citation_data: dict):
    """Display a citation in a formatted way."""
    st.markdown(f"""
    <div class="citation">
        <strong>{citation_data['citation']}</strong><br>
        <em>{citation_data['content'][:150]}...</em>
    </div>
    """, unsafe_allow_html=True)


def check_requirements() -> tuple[bool, str]:
    """
    Check if all requirements are met to use the app.

    Returns:
        Tuple of (is_ready, error_message)
    """
    # Check if Ollama is configured (or OpenAI)
    provider = settings.get_llm_provider()

    if provider == "openai":
        if not settings.openai_api_key or settings.openai_api_key == "":
            return False, "⚠️ OpenAI API key not configured. Please set OPENAI_API_KEY in .env file."

    # Check if documents are loaded
    if not st.session_state.processed_docs:
        return False, "📄 No documents loaded. Please upload and process documents first."

    return True, ""


# ============================================================================
# SIDEBAR
# ============================================================================

def render_sidebar():
    """Render the sidebar with file upload and document management."""
    with st.sidebar:
        st.title(f"📚 {APP_NAME}")
        st.caption(f"v{APP_VERSION}")
        st.markdown("---")

        # App description
        st.markdown(APP_DESCRIPTION)
        st.markdown("---")

        # File uploader
        st.subheader("📤 Upload Documents")
        uploaded_files = st.file_uploader(
            "Choose files",
            type=settings.supported_file_types.split(','),
            accept_multiple_files=True,
            help=f"Supported formats: {settings.supported_file_types.upper()}"
        )

        # Process documents button
        if uploaded_files:
            if st.button("🔄 Process Documents", type="primary", use_container_width=True):
                rag = initialize_rag_engine()

                if rag:
                    progress_bar = st.progress(0)
                    status_text = st.empty()

                    success_count = 0
                    total = len(uploaded_files)

                    for i, uploaded_file in enumerate(uploaded_files):
                        status_text.text(f"Processing {uploaded_file.name}...")

                        if process_uploaded_file(uploaded_file, rag):
                            success_count += 1

                        progress_bar.progress((i + 1) / total)

                    status_text.empty()
                    progress_bar.empty()

                    if success_count == total:
                        st.success(f"✅ Processed {success_count} document(s) successfully!")
                    elif success_count > 0:
                        st.warning(f"⚠️ Processed {success_count}/{total} documents")
                    else:
                        st.error("❌ Failed to process documents")

        st.markdown("---")

        # Document management
        st.subheader("📑 Loaded Documents")

        if st.session_state.processed_docs:
            for doc_name in st.session_state.processed_docs:
                rag = st.session_state.rag_engine
                if rag:
                    try:
                        info = rag.get_document_info(doc_name)
                        st.markdown(f"""
                        <div class="doc-card">
                            <strong>📄 {doc_name}</strong><br>
                            <small>{info['chunk_count']} chunks</small>
                        </div>
                        """, unsafe_allow_html=True)
                    except:
                        st.write(f"📄 {doc_name}")

            # Clear documents button
            if st.button("🗑️ Clear All Documents", use_container_width=True):
                if st.session_state.rag_engine:
                    st.session_state.rag_engine.clear_vector_store()
                st.session_state.processed_docs = []
                st.session_state.chat_history = []
                st.success("✅ Documents cleared!")
                st.rerun()
        else:
            st.info("No documents loaded yet")

        st.markdown("---")

        # Settings (optional)
        with st.expander("⚙️ Settings"):
            st.write(f"**LLM Provider:** {settings.get_llm_provider().upper()}")
            st.write(f"**Model:** {settings.ollama_model if settings.get_llm_provider() == 'ollama' else settings.openai_model}")
            st.write(f"**Chunk Size:** {settings.chunk_size}")
            st.write(f"**Chunk Overlap:** {settings.chunk_overlap}")
            st.write(f"**Vector Store:** {settings.vector_store_type}")

        # Footer
        st.markdown("---")
        st.caption("Built with LangChain, ChromaDB, and Streamlit")


# ============================================================================
# MAIN TABS
# ============================================================================

def render_chat_tab():
    """Render the Chat Q&A tab."""
    st.header("💬 Chat with Your Documents")

    # Check requirements
    is_ready, error_msg = check_requirements()

    if not is_ready:
        st.warning(error_msg)
        return

    # Display chat history
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            # Display sources if available
            if "sources" in message and message["sources"]:
                with st.expander("📚 View Sources"):
                    for source in message["sources"]:
                        display_citation(source)

    # Chat input
    if question := st.chat_input("Ask a question about your documents..."):
        # Add user message to history
        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        # Display user message
        with st.chat_message("user"):
            st.markdown(question)

        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    rag = st.session_state.rag_engine
                    result = rag.query(question, k=5, return_sources=True)

                    # Display answer
                    st.markdown(result['answer'])

                    # Display sources
                    if result.get('sources'):
                        with st.expander("📚 View Sources"):
                            for source in result['sources']:
                                display_citation(source)

                    # Add to chat history
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": result['answer'],
                        "sources": result.get('sources', [])
                    })

                except RAGError as e:
                    error_msg = f"❌ Error: {e}"
                    st.error(error_msg)
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": error_msg
                    })
                except Exception as e:
                    error_msg = f"❌ Unexpected error: {e}"
                    st.error(error_msg)
                    logger.error(f"Chat error: {e}", exc_info=True)
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": error_msg
                    })

    # Clear chat button
    if st.session_state.chat_history:
        if st.button("🗑️ Clear Chat History"):
            st.session_state.chat_history = []
            st.rerun()


def render_summary_tab():
    """Render the Document Summaries tab."""
    st.header("📊 Document Summaries")

    # Check requirements
    is_ready, error_msg = check_requirements()

    if not is_ready:
        st.warning(error_msg)
        return

    # Document selection
    selected_doc = st.selectbox(
        "Select a document to summarize",
        options=st.session_state.processed_docs,
        help="Choose which document you want to summarize"
    )

    if selected_doc:
        # Generate summary button
        if st.button("📝 Generate Summary", type="primary"):
            with st.spinner(f"Generating summary for {selected_doc}..."):
                try:
                    rag = st.session_state.rag_engine
                    summary = rag.summarize_document(selected_doc)

                    # Store summary in session state
                    if 'current_summary' not in st.session_state:
                        st.session_state.current_summary = {}
                    st.session_state.current_summary[selected_doc] = summary

                except RAGError as e:
                    st.error(f"❌ Error: {e}")
                except Exception as e:
                    st.error(f"❌ Unexpected error: {e}")
                    logger.error(f"Summary error: {e}", exc_info=True)

        # Display summary if it exists
        if 'current_summary' in st.session_state and selected_doc in st.session_state.current_summary:
            st.success("✅ Summary generated!")
            st.markdown("---")

            # Use a container for better width control
            with st.container():
                st.markdown("### 📄 Summary")
                st.markdown(st.session_state.current_summary[selected_doc])
        else:
            # Show helpful message
            st.info("👆 Click 'Generate Summary' to create a summary of the selected document")


def render_comparison_tab():
    """Render the Document Comparison tab."""
    st.header("🔍 Compare Documents")

    # Check requirements
    if len(st.session_state.processed_docs) < 2:
        st.warning("📄 You need at least 2 documents to use comparison. Please upload more documents.")
        return

    # Multi-select for documents
    selected_docs = st.multiselect(
        "Select documents to compare",
        options=st.session_state.processed_docs,
        default=st.session_state.processed_docs[:2] if len(st.session_state.processed_docs) >= 2 else [],
        help="Choose 2 or more documents to compare"
    )

    if len(selected_docs) >= 2:
        if st.button("⚖️ Compare Documents", type="primary"):
            with st.spinner(f"Comparing {len(selected_docs)} documents..."):
                try:
                    rag = st.session_state.rag_engine
                    comparison = rag.compare_documents(selected_docs)

                    # Store comparison in session state
                    st.session_state.current_comparison = {
                        'docs': selected_docs,
                        'result': comparison
                    }

                except RAGError as e:
                    st.error(f"❌ Error: {e}")
                except Exception as e:
                    st.error(f"❌ Unexpected error: {e}")
                    logger.error(f"Comparison error: {e}", exc_info=True)

        # Display comparison if it exists
        if 'current_comparison' in st.session_state and st.session_state.current_comparison.get('docs') == selected_docs:
            st.success("✅ Comparison complete!")
            st.markdown("---")

            # Use a container for better width control
            with st.container():
                st.markdown("### ⚖️ Comparison Analysis")
                st.markdown(st.session_state.current_comparison['result'])
        else:
            st.info("👆 Click 'Compare Documents' to analyze the selected documents")
    else:
        st.info("Please select at least 2 documents to compare")


# ============================================================================
# MAIN APP
# ============================================================================

def main():
    """Main application entry point."""
    # Load custom CSS
    load_custom_css()

    # Initialize session state
    initialize_session_state()

    # Initialize RAG engine
    initialize_rag_engine()

    # Render sidebar
    render_sidebar()

    # Main content area with tabs
    tab1, tab2, tab3 = st.tabs(["💬 Chat Q&A", "📊 Summaries", "🔍 Compare"])

    with tab1:
        render_chat_tab()

    with tab2:
        render_summary_tab()

    with tab3:
        render_comparison_tab()


if __name__ == "__main__":
    main()
