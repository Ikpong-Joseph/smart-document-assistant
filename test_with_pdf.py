"""
Test the RAG engine with real PDF files.

This script allows you to:
1. Upload and process any PDF file
2. Ask questions about it
3. Generate summaries
4. Compare multiple PDFs

Usage:
  python3 test_with_pdf.py path/to/your/document.pdf
  python3 test_with_pdf.py --interactive  # Interactive mode
"""

import argparse
import sys
from pathlib import Path

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from src.rag_engine import DocumentRAG, RAGError
from src.utils.logger import get_logger
from src.utils.validators import ValidationError

logger = get_logger(__name__)


def print_header(text: str) -> None:
    """Print a formatted header."""
    print("\n" + "=" * 80)
    print(f"  {text}")
    print("=" * 80 + "\n")


def process_pdf(rag: DocumentRAG, file_path: str) -> str:
    """Process a PDF file and return the document name."""
    print_header(f"Processing: {Path(file_path).name}")

    try:
        # Load document
        print("Loading document...")
        text, metadata = rag.load_document(file_path)
        print(f"✓ Loaded {len(text):,} characters")
        print(f"✓ Pages: {metadata.get('page_count', 'N/A')}")

        # Process document
        doc_name = Path(file_path).stem.replace('_', ' ').title()
        print(f"\nProcessing as: {doc_name}")
        num_chunks = rag.process_document(text, doc_name, metadata)
        print(f"✓ Created {num_chunks} chunks")

        return doc_name

    except (ValidationError, RAGError) as e:
        print(f"✗ Error: {e}")
        return None
    except Exception as e:
        print(f"✗ Unexpected error: {e}")
        logger.error(f"Failed to process {file_path}", exc_info=True)
        return None


def interactive_qa(rag: DocumentRAG, doc_names: list[str]) -> None:
    """Interactive question-answering session."""
    print_header("Interactive Q&A Mode")

    print("Available documents:")
    for i, name in enumerate(doc_names, 1):
        print(f"  {i}. {name}")

    print("\nType your questions (or 'quit' to exit)")
    print("Special commands:")
    print("  - 'summary <doc_name>' : Summarize a document")
    print("  - 'compare' : Compare all loaded documents")
    print("  - 'list' : Show available documents")
    print("  - 'quit' : Exit")
    print()

    while True:
        try:
            question = input("\n> ").strip()

            if not question:
                continue

            if question.lower() == 'quit':
                print("Goodbye!")
                break

            if question.lower() == 'list':
                print("\nAvailable documents:")
                for i, name in enumerate(doc_names, 1):
                    info = rag.get_document_info(name)
                    print(f"  {i}. {name} ({info['chunk_count']} chunks)")
                continue

            if question.lower().startswith('summary'):
                parts = question.split(maxsplit=1)
                if len(parts) < 2:
                    if len(doc_names) == 1:
                        doc_name = doc_names[0]
                    else:
                        print("Please specify document name: summary <doc_name>")
                        continue
                else:
                    doc_name = parts[1]

                print(f"\nGenerating summary for: {doc_name}")
                try:
                    summary = rag.summarize_document(doc_name)
                    print(f"\nSummary:\n{summary}\n")
                except RAGError as e:
                    print(f"✗ Error: {e}")
                continue

            if question.lower() == 'compare':
                if len(doc_names) < 2:
                    print("Need at least 2 documents for comparison")
                    continue

                print(f"\nComparing {len(doc_names)} documents...")
                try:
                    comparison = rag.compare_documents(doc_names)
                    print(f"\nComparison:\n{comparison}\n")
                except RAGError as e:
                    print(f"✗ Error: {e}")
                continue

            # Regular question
            print("\nSearching for answer...")
            try:
                result = rag.query(question, k=5, return_sources=True)

                print("\nAnswer:")
                print("-" * 80)
                print(result['answer'])
                print()

                if 'sources' in result and result['sources']:
                    print("Sources:")
                    for i, source in enumerate(result['sources'], 1):
                        print(f"  [{i}] {source['citation']}")
                    print()

            except RAGError as e:
                print(f"✗ Error: {e}")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"✗ Error: {e}")
            logger.error("Interactive mode error", exc_info=True)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Test RAG engine with PDF files",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Process a single PDF and ask questions interactively
  python3 test_with_pdf.py research_paper.pdf

  # Process multiple PDFs
  python3 test_with_pdf.py doc1.pdf doc2.pdf doc3.pdf

  # Interactive mode (loads existing vector store)
  python3 test_with_pdf.py --interactive
        """
    )

    parser.add_argument(
        'files',
        nargs='*',
        help='PDF files to process'
    )

    parser.add_argument(
        '--interactive', '-i',
        action='store_true',
        help='Start interactive mode with existing documents'
    )

    parser.add_argument(
        '--clear',
        action='store_true',
        help='Clear vector store before processing'
    )

    args = parser.parse_args()

    print("\n")
    print("╔" + "=" * 78 + "╗")
    print("║" + " " * 25 + "PDF RAG Testing" + " " * 38 + "║")
    print("╚" + "=" * 78 + "╝")
    print("\n")

    # Initialize RAG engine
    print("Initializing RAG engine...")
    try:
        rag = DocumentRAG()
        print("✓ RAG engine initialized\n")
    except Exception as e:
        print(f"✗ Failed to initialize RAG engine: {e}")
        return 1

    # Clear vector store if requested
    if args.clear:
        print("Clearing vector store...")
        rag.clear_vector_store()
        print("✓ Vector store cleared\n")

    # Process files
    doc_names = []

    if args.files:
        for file_path in args.files:
            doc_name = process_pdf(rag, file_path)
            if doc_name:
                doc_names.append(doc_name)

    # Get existing documents if in interactive mode
    if args.interactive:
        existing_docs = rag.get_document_list()
        if existing_docs:
            print(f"\nFound {len(existing_docs)} existing documents in vector store")
            doc_names.extend([d for d in existing_docs if d not in doc_names])
        else:
            print("\nNo documents in vector store. Please provide PDF files.")
            return 1

    # Ensure we have documents
    if not doc_names:
        print("\nNo documents to query. Please provide PDF files.")
        parser.print_help()
        return 1

    # Start interactive Q&A
    interactive_qa(rag, doc_names)

    return 0


if __name__ == "__main__":
    exit(main())
