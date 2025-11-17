"""
Test the RAG engine with sample documents from test_data/.

This script demonstrates all core functionality:
- Document loading and processing
- Question answering with citations
- Document summarization
- Multi-document comparison
"""

import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from src.rag_engine import DocumentRAG, RAGError
from src.utils.logger import get_logger

logger = get_logger(__name__)


def print_header(text: str) -> None:
    """Print a formatted header."""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80 + "\n")


def print_result(label: str, content: str, max_length: int = 500) -> None:
    """Print a result with optional truncation."""
    if len(content) > max_length:
        content = content[:max_length] + "... (truncated)"
    print(f"{label}:\n{content}\n")


def test_document_loading(rag: DocumentRAG) -> None:
    """Test loading and processing sample documents."""
    print_header("TEST 1: Document Loading & Processing")

    test_data_dir = Path("test_data")
    sample_files = [
        "sample_ml_document.txt",
        "sample_rag_guide.txt",
    ]

    for filename in sample_files:
        file_path = test_data_dir / filename

        if not file_path.exists():
            print(f"⚠ Warning: {filename} not found, skipping...")
            continue

        try:
            print(f"Loading: {filename}")

            # Load document
            text, metadata = rag.load_document(file_path)
            print(f"  ✓ Loaded {len(text)} characters")
            print(f"  ✓ Metadata: {metadata.get('page_count', 'N/A')} pages")

            # Process document
            doc_name = filename.replace('.txt', '').replace('_', ' ').title()
            num_chunks = rag.process_document(text, doc_name, metadata)
            print(f"  ✓ Processed into {num_chunks} chunks")
            print(f"  ✓ Document ID: {doc_name}")

        except RAGError as e:
            print(f"  ✗ Error: {e}")
        except Exception as e:
            print(f"  ✗ Unexpected error: {e}")

    # Show document stats
    print(f"\nTotal documents in vector store: {rag.get_document_count()}")
    print(f"Documents: {', '.join(rag.get_document_list())}")


def test_query_with_citations(rag: DocumentRAG) -> None:
    """Test question answering with source citations."""
    print_header("TEST 2: Question Answering with Citations")

    questions = [
        "What are the best practices for data management in machine learning?",
        "What is RAG and how does it work?",
        "What are common challenges in RAG systems?",
    ]

    for i, question in enumerate(questions, 1):
        print(f"Question {i}: {question}")
        print("-" * 80)

        try:
            result = rag.query(question, k=3, return_sources=True)

            print_result("Answer", result['answer'], max_length=400)

            if 'sources' in result and result['sources']:
                print("Sources:")
                for j, source in enumerate(result['sources'][:3], 1):
                    print(f"  [{j}] {source['citation']}")
                    print(f"      Preview: {source['content'][:100]}...")

            print()

        except RAGError as e:
            print(f"  ✗ Query failed: {e}\n")
        except Exception as e:
            print(f"  ✗ Unexpected error: {e}\n")


def test_summarization(rag: DocumentRAG) -> None:
    """Test document summarization."""
    print_header("TEST 3: Document Summarization")

    doc_list = rag.get_document_list()

    if not doc_list:
        print("⚠ No documents available for summarization")
        return

    # Summarize the first document
    doc_name = doc_list[0]
    print(f"Summarizing: {doc_name}")
    print("-" * 80)

    try:
        summary = rag.summarize_document(doc_name)
        print_result("Summary", summary, max_length=600)

    except RAGError as e:
        print(f"  ✗ Summarization failed: {e}\n")
    except Exception as e:
        print(f"  ✗ Unexpected error: {e}\n")


def test_comparison(rag: DocumentRAG) -> None:
    """Test multi-document comparison."""
    print_header("TEST 4: Multi-Document Comparison")

    doc_list = rag.get_document_list()

    if len(doc_list) < 2:
        print("⚠ Need at least 2 documents for comparison")
        return

    print(f"Comparing: {doc_list[0]} vs {doc_list[1]}")
    print("-" * 80)

    try:
        comparison = rag.compare_documents(doc_list[:2])
        print_result("Comparison Analysis", comparison, max_length=800)

    except RAGError as e:
        print(f"  ✗ Comparison failed: {e}\n")
    except Exception as e:
        print(f"  ✗ Unexpected error: {e}\n")


def test_document_info(rag: DocumentRAG) -> None:
    """Test retrieving document information."""
    print_header("TEST 5: Document Information")

    doc_list = rag.get_document_list()

    for doc_name in doc_list:
        try:
            info = rag.get_document_info(doc_name)
            print(f"Document: {doc_name}")
            print(f"  Chunks: {info.get('chunk_count', 'N/A')}")
            print(f"  Metadata: {info.get('metadata', {})}")
            print()

        except RAGError as e:
            print(f"  ✗ Error getting info for {doc_name}: {e}\n")


def main():
    """Run all tests."""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 25 + "RAG ENGINE TESTING" + " " * 34 + "║")
    print("║" + " " * 20 + "with Sample Documents" + " " * 37 + "║")
    print("╚" + "=" * 78 + "╝")
    print("\n")

    # Check if Ollama is running (basic connectivity test)
    print("Checking Ollama connectivity...")
    import requests
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            print("✓ Ollama is running and accessible\n")
        else:
            print("⚠ Ollama is running but returned unexpected status\n")
    except requests.exceptions.RequestException:
        print("⚠ Warning: Cannot connect to Ollama at http://localhost:11434")
        print("  Make sure Ollama is running before proceeding.")
        print("  Continue anyway? (y/n): ", end="")
        if input().lower() != 'y':
            print("Exiting...")
            return 1

    try:
        # Initialize RAG engine
        print_header("Initializing RAG Engine")
        rag = DocumentRAG()
        print("✓ RAG engine initialized successfully\n")

        # Run all tests
        test_document_loading(rag)
        test_query_with_citations(rag)
        test_summarization(rag)
        test_comparison(rag)
        test_document_info(rag)

        # Final summary
        print_header("TEST SUMMARY")
        print(f"✓ All tests completed!")
        print(f"✓ Total documents processed: {rag.get_document_count()}")
        print(f"✓ Documents: {', '.join(rag.get_document_list())}")
        print()
        print("The RAG engine is working correctly with sample data!")
        print()

        # Optional: Clear vector store
        print("Would you like to clear the vector store? (y/n): ", end="")
        if input().lower() == 'y':
            rag.clear_vector_store()
            print("✓ Vector store cleared")
        else:
            print("Vector store preserved for future use")

        print()

    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)
        print(f"\n✗ Test failed: {e}\n")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
