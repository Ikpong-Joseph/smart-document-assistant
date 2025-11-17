"""
Quick structure verification for the RAG engine.

This script displays the RAG engine structure and validates imports.
Run this before full testing to ensure everything is properly set up.
"""

import inspect
from pathlib import Path

# Add src to path for imports
import sys
sys.path.insert(0, str(Path(__file__).parent))

from src.rag_engine import DocumentRAG, RAGError
from src.utils.logger import get_logger
from src.utils.validators import ValidationError
from src.config import settings

logger = get_logger(__name__)


def show_class_structure():
    """Display the DocumentRAG class structure."""
    print("=" * 80)
    print("DOCUMENTRAG CLASS STRUCTURE")
    print("=" * 80)
    print()

    # Get all methods
    methods = [
        (name, method)
        for name, method in inspect.getmembers(DocumentRAG, predicate=inspect.isfunction)
        if not name.startswith('__') or name == '__init__'
    ]

    # Categorize methods
    public_methods = [(n, m) for n, m in methods if not n.startswith('_') or n == '__init__']
    private_methods = [(n, m) for n, m in methods if n.startswith('_') and n != '__init__']

    print("PUBLIC METHODS:")
    print("-" * 80)
    for name, method in public_methods:
        sig = inspect.signature(method)
        doc = inspect.getdoc(method)
        first_line = doc.split('\n')[0] if doc else "No description"

        print(f"\n  {name}{sig}")
        print(f"    → {first_line}")

    print("\n")
    print("PRIVATE METHODS (Internal):")
    print("-" * 80)
    for name, method in private_methods:
        sig = inspect.signature(method)
        doc = inspect.getdoc(method)
        first_line = doc.split('\n')[0] if doc else "No description"

        print(f"\n  {name}{sig}")
        print(f"    → {first_line}")

    print("\n")


def verify_imports():
    """Verify all required imports are available."""
    print("=" * 80)
    print("VERIFYING IMPORTS")
    print("=" * 80)
    print()

    imports_to_check = [
        ("LangChain Core", "langchain.chains", "RetrievalQA"),
        ("LangChain Community", "langchain_community.vectorstores", "Chroma"),
        ("LangChain OpenAI", "langchain_openai", "ChatOpenAI"),
        ("LangChain Ollama", "langchain_community.llms", "Ollama"),
        ("Text Splitters", "langchain_text_splitters", "RecursiveCharacterTextSplitter"),
        ("PyPDF", "pypdf", "PdfReader"),
        ("Loguru", "loguru", "logger"),
    ]

    all_ok = True
    for name, module, obj in imports_to_check:
        try:
            mod = __import__(module, fromlist=[obj])
            getattr(mod, obj)
            print(f"  ✓ {name:<25} OK")
        except ImportError as e:
            print(f"  ✗ {name:<25} FAILED: {e}")
            all_ok = False
        except AttributeError as e:
            print(f"  ✗ {name:<25} FAILED: {e}")
            all_ok = False

    print()
    if all_ok:
        print("  All imports successful! ✓")
    else:
        print("  Some imports failed. Run: pip install -r requirements.txt")

    print()


def verify_config():
    """Verify configuration is loaded correctly."""
    print("=" * 80)
    print("VERIFYING CONFIGURATION")
    print("=" * 80)
    print()

    print(f"  LLM Provider:        {settings.get_llm_provider()}")
    print(f"  Chunk Size:          {settings.chunk_size}")
    print(f"  Chunk Overlap:       {settings.chunk_overlap}")
    print(f"  Vector Store Type:   {settings.vector_store_type}")
    print(f"  Persist Directory:   {settings.persist_directory}")
    print(f"  Supported Types:     {settings.supported_file_types}")
    print(f"  Max Upload Size:     {settings.max_upload_size_mb} MB")
    print(f"  Log Level:           {settings.log_level}")
    print()

    # Check if Ollama is configured
    if settings.get_llm_provider() == "ollama":
        print(f"  Ollama Base URL:     {settings.ollama_base_url}")
        print(f"  Ollama Model:        {settings.ollama_model}")
        print(f"  Ollama Embeddings:   {settings.ollama_embedding_model}")
    else:
        print(f"  OpenAI Model:        {settings.openai_model}")
        print(f"  OpenAI Embeddings:   {settings.openai_embedding_model}")

    print()


def show_example_usage():
    """Show example usage code."""
    print("=" * 80)
    print("EXAMPLE USAGE")
    print("=" * 80)
    print()

    example_code = '''
# Initialize the RAG engine
rag = DocumentRAG()

# Load and process a document
text, metadata = rag.load_document("path/to/document.pdf")
num_chunks = rag.process_document(text, "My Document", metadata)
print(f"Processed {num_chunks} chunks")

# Query the document
result = rag.query("What is the main topic?", k=4)
print(f"Answer: {result['answer']}")
print(f"Sources: {result['sources']}")

# Summarize a document
summary = rag.summarize_document("My Document")
print(f"Summary: {summary}")

# Compare multiple documents
comparison = rag.compare_documents(["Doc1", "Doc2"])
print(f"Comparison: {comparison}")

# Get document information
doc_count = rag.get_document_count()
doc_list = rag.get_document_list()
print(f"Total documents: {doc_count}")
print(f"Documents: {doc_list}")

# Clear vector store (careful!)
# rag.clear_vector_store()
    '''

    print(example_code)
    print()


def main():
    """Run all verification checks."""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 20 + "RAG ENGINE STRUCTURE VERIFICATION" + " " * 25 + "║")
    print("╚" + "=" * 78 + "╝")
    print("\n")

    try:
        verify_imports()
        verify_config()
        show_class_structure()
        show_example_usage()

        print("=" * 80)
        print("VERIFICATION COMPLETE")
        print("=" * 80)
        print()
        print("✓ RAG engine is ready for testing!")
        print()
        print("Next steps:")
        print("  1. Ensure Ollama is running (or configure OpenAI API key)")
        print("  2. Test with sample documents in test_data/")
        print("  3. Run the Streamlit app: streamlit run app.py")
        print()

    except Exception as e:
        logger.error(f"Verification failed: {e}")
        print(f"\n✗ Verification failed: {e}\n")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
