"""
Demo Readiness Test Script

This script tests all core functionality to ensure the app is demo-ready.
Run this before presenting to catch any issues.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.rag_engine import DocumentRAG, RAGError
from src.utils.logger import get_logger

logger = get_logger(__name__)


def print_section(title):
    """Print a formatted section header."""
    print("\n" + "=" * 80)
    print(f"  {title}")
    print("=" * 80 + "\n")


def test_document_loading():
    """Test loading the demo documents."""
    print_section("TEST 1: Loading Demo Documents")

    rag = DocumentRAG()

    # Clear vector store for fresh test
    print("Clearing vector store...")
    rag.clear_vector_store()
    print("✓ Vector store cleared\n")

    documents = [
        "test_data/ml_overview.txt",
        "test_data/llm_guide.txt",
        # "test_data/1706.03762v7.pdf", # Invalid file to test system robustness
        # "test_data/2307.08621v4.pdf",
    ]

    for doc_path in documents:
        try:
            print(f"Loading: {doc_path}")
            text, metadata = rag.load_document(doc_path)
            doc_name = Path(doc_path).stem.replace('_', ' ').title()

            print(f"  Characters: {len(text)}")
            print(f"  Pages: {metadata.get('page_count', 'N/A')}")

            chunks = rag.process_document(text, doc_name, metadata)
            print(f"  Chunks: {chunks}")
            print(f"  ✓ Successfully processed: {doc_name}\n")

        except Exception as e:
            print(f"  ✗ Error: {e}\n")
            return False

    print(f"✓ Total documents loaded: {rag.get_document_count()}")
    print(f"✓ Documents: {', '.join(rag.get_document_list())}")

    return rag


def test_queries(rag):
    """Test Q&A functionality with demo queries."""
    print_section("TEST 2: Testing Q&A with Demo Queries")

    test_queries = [
        "What are the main differences between supervised and unsupervised learning?",
        "How do transformers work in LLMs?",
        "What are the key challenges in deploying ML models?",
    ]

    for i, question in enumerate(test_queries, 1):
        print(f"\nQuery {i}: {question}")
        print("-" * 80)

        try:
            result = rag.query(question, k=5, return_sources=True)

            # Check answer quality
            answer = result['answer']
            sources = result.get('sources', [])

            print(f"Answer length: {len(answer)} chars")
            print(f"Sources found: {len(sources)}")

            # Validate answer
            if len(answer) < 50:
                print("⚠ Warning: Answer seems too short")
            elif "Based on the provided context, I don't have enough information" in answer:
                print("⚠ Warning: LLM couldn't find relevant information")
            else:
                print("✓ Good answer received")

            # Validate sources
            if len(sources) == 0:
                print("⚠ Warning: No sources returned")
            else:
                print(f"✓ Sources: {[s['citation'] for s in sources[:2]]}")

            # Show answer preview
            print(f"\nAnswer preview:\n{answer[:200]}...")

        except Exception as e:
            print(f"✗ Error: {e}")
            logger.error(f"Query error: {e}", exc_info=True)
            return False

    print("\n✓ All queries completed successfully")
    return True


def test_summarization(rag):
    """Test document summarization."""
    print_section("TEST 3: Testing Document Summarization")

    docs = rag.get_document_list()

    if not docs:
        print("✗ No documents available")
        return False

    doc_to_summarize = docs[0]
    print(f"Summarizing: {doc_to_summarize}")

    try:
        summary = rag.summarize_document(doc_to_summarize)

        print(f"\nSummary length: {len(summary)} chars")

        # Validate summary
        if len(summary) < 100:
            print("⚠ Warning: Summary seems too short")
            return False
        else:
            print("✓ Summary generated successfully")

        print(f"\nSummary preview:\n{summary[:300]}...")

        return True

    except Exception as e:
        print(f"✗ Error: {e}")
        logger.error(f"Summary error: {e}", exc_info=True)
        return False


def test_comparison(rag):
    """Test multi-document comparison."""
    print_section("TEST 4: Testing Document Comparison")

    docs = rag.get_document_list()

    if len(docs) < 2:
        print("✗ Need at least 2 documents")
        return False

    print(f"Comparing: {docs[0]} vs {docs[1]}")

    try:
        comparison = rag.compare_documents(docs[:2])

        print(f"\nComparison length: {len(comparison)} chars")

        # Validate comparison
        if len(comparison) < 200:
            print("⚠ Warning: Comparison seems too short")
            return False
        else:
            print("✓ Comparison generated successfully")

        print(f"\nComparison preview:\n{comparison[:300]}...")

        return True

    except Exception as e:
        print(f"✗ Error: {e}")
        logger.error(f"Comparison error: {e}", exc_info=True)
        return False


def test_file_structure():
    """Verify all demo files exist."""
    print_section("TEST 5: Verifying Demo Files")

    required_files = [
        "test_data/ml_overview.txt",
        "test_data/llm_guide.txt",
        "test_data/sample_ml_document.txt",
        "test_data/sample_rag_guide.txt",
        "docs/example_queries.txt",
        "docs/demo_script.md",
        "docs/ARCHITECTURE.md",
        "README.md",
        "app.py",
        "requirements.txt",
        ".env.example",
    ]

    missing = []
    for file_path in required_files:
        path = Path(file_path)
        if path.exists():
            print(f"✓ {file_path}")
        else:
            print(f"✗ {file_path} - MISSING")
            missing.append(file_path)

    if missing:
        print(f"\n⚠ Warning: {len(missing)} files missing")
        return False

    print("\n✓ All required files present")
    return True


def main():
    """Run all tests."""
    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 25 + "DEMO READINESS TEST" + " " * 34 + "║")
    print("╚" + "=" * 78 + "╝")
    print("\n")

    results = {
        "file_structure": False,
        "document_loading": False,
        "queries": False,
        "summarization": False,
        "comparison": False,
    }

    try:
        # Test 1: File structure
        results["file_structure"] = test_file_structure()

        # Test 2: Document loading
        rag = test_document_loading()
        if rag:
            results["document_loading"] = True

            # Test 3: Queries
            results["queries"] = test_queries(rag)

            # Test 4: Summarization
            results["summarization"] = test_summarization(rag)

            # Test 5: Comparison
            results["comparison"] = test_comparison(rag)

        # Final report
        print_section("FINAL REPORT")

        all_passed = all(results.values())

        for test_name, passed in results.items():
            status = "✓ PASS" if passed else "✗ FAIL"
            print(f"{status:8} - {test_name.replace('_', ' ').title()}")

        print()

        if all_passed:
            print("🎉 ALL TESTS PASSED - DEMO READY!")
            print("\nRecommendations:")
            print("1. Start Streamlit: streamlit run app.py")
            print("2. Upload the demo documents (ml_overview.txt, llm_guide.txt)")
            print("3. Review docs/demo_script.md")
            print("4. Practice with docs/example_queries.txt")
            print()
            return 0
        else:
            print("⚠ SOME TESTS FAILED - REVIEW ERRORS ABOVE")
            print()
            return 1

    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        logger.error("Test suite error", exc_info=True)
        return 1


if __name__ == "__main__":
    exit(main())
