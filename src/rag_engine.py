"""
Core RAG Engine for Document Question Answering.

FILE PURPOSE:
This is the heart of the application - the main DocumentRAG class orchestrates
the complete RAG pipeline from document ingestion to question answering.

ARCHITECTURE:
1. Document Loading: PDF/TXT/DOCX → Text extraction
2. Text Chunking: RecursiveCharacterTextSplitter (800 tokens, 100 overlap)
3. Embedding: nomic-embed-text (Ollama) or text-embedding-3-small (OpenAI)
4. Vector Store: ChromaDB with persistent SQLite backend
5. Retrieval: Top-K similarity search (default k=4)
6. Generation: llama3.1 (Ollama) or gpt-4o-mini (OpenAI) with custom prompts

KEY DESIGN DECISIONS:
- ChromaDB with PersistentClient: Survives application restarts
- Dual LLM Support: Flexible provider switching (OpenAI/Ollama)
- Metadata Tracking: Document-level and chunk-level metadata
- Source Citations: Track provenance for transparency
- Error Handling: Custom RAGError with detailed logging
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import pypdf
import chromadb
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from langchain.schema import Document
from langchain_community.vectorstores import Chroma
from langchain_ollama import OllamaEmbeddings, OllamaLLM
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.config import settings, QA_PROMPT_TEMPLATE, SUMMARY_PROMPT_TEMPLATE, COMPARISON_PROMPT_TEMPLATE
from src.utils.helpers import (
    ensure_directory,
    extract_page_number,
    format_citation,
    generate_doc_id,
)
from src.utils.logger import get_logger
from src.utils.validators import (
    ValidationError,
    validate_document_names,
    validate_file,
    validate_query,
    validate_top_k,
)

logger = get_logger(__name__)


class RAGError(Exception):
    """Custom exception for RAG engine errors."""
    pass


class DocumentRAG:
    """
    Document RAG engine for intelligent question answering with citations.

    This class handles the complete RAG pipeline:
    - Document loading and parsing (PDF, TXT, DOCX)
    - Text chunking and embedding generation
    - Vector store management
    - Question answering with source citations
    - Document summarization and comparison
    """

    def __init__(
        self,
        persist_directory: Optional[str] = None,
        collection_name: str = "documents",
    ):
        """
        Initialize the RAG engine with embeddings, vector store, and LLM.

        Args:
            persist_directory: Directory for vector store persistence
            collection_name: Name of the vector store collection

        Raises:
            RAGError: If initialization fails
        """
        logger.info("Initializing DocumentRAG engine...")

        self.persist_directory = persist_directory or str(settings.persist_directory)
        self.collection_name = collection_name
        self.documents_metadata: Dict[str, Dict[str, Any]] = {}

        # Ensure persist directory exists
        ensure_directory(self.persist_directory)

        # Initialize components
        try:
            self._initialize_embeddings()
            self._initialize_llm()
            self._initialize_vector_store()
            self._initialize_text_splitter()

            logger.info("DocumentRAG engine initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize RAG engine: {e}")
            raise RAGError(f"Initialization failed: {e}") from e

    def _initialize_embeddings(self) -> None:
        """Initialize embedding model based on configuration."""
        provider = settings.get_llm_provider()

        if provider == "openai":
            logger.info(f"Using OpenAI embeddings: {settings.openai_embedding_model}")
            self.embeddings = OpenAIEmbeddings(
                model=settings.openai_embedding_model,
                openai_api_key=settings.openai_api_key,
            )
        else:  # ollama
            logger.info(f"Using Ollama embeddings: {settings.ollama_embedding_model}")
            self.embeddings = OllamaEmbeddings(
                base_url=settings.ollama_base_url,
                model=settings.ollama_embedding_model,
            )

    def _initialize_llm(self) -> None:
        """Initialize LLM based on configuration."""
        provider = settings.get_llm_provider()

        if provider == "openai":
            logger.info(f"Using OpenAI LLM: {settings.openai_model}")
            self.llm = ChatOpenAI(
                model=settings.openai_model,
                temperature=settings.openai_temperature,
                openai_api_key=settings.openai_api_key,
            )
        else:  # ollama
            logger.info(f"Using Ollama LLM: {settings.ollama_model}")
            self.llm = OllamaLLM(
                base_url=settings.ollama_base_url,
                model=settings.ollama_model,
            )

    def _initialize_vector_store(self) -> None:
        """
        Initialize or load existing vector store.

        DESIGN NOTE:
        We use chromadb.PersistentClient directly (not Chroma's from_documents)
        because it gives us better control over the SQLite backend and avoids
        the "no such table: collections" error that occurred with older approaches.

        ChromaDB 0.5+ uses SQLite as the backend and automatically persists data.
        No need to call .persist() manually.
        """
        # Create persistent ChromaDB client with explicit settings
        client = chromadb.PersistentClient(
            path=self.persist_directory,
            settings=chromadb.Settings(
                anonymized_telemetry=False,  # Privacy: disable usage tracking
                allow_reset=True,  # Allow clearing vector store for testing
            )
        )

        # Try to get existing collection or create new one
        try:
            # Try to get existing collection (loads from disk)
            client.get_collection(name=self.collection_name)
            logger.info(f"Loaded existing collection: {self.collection_name}")
        except Exception:
            # Create new collection if it doesn't exist yet
            logger.info(f"Creating new collection: {self.collection_name}")

        # Initialize LangChain's Chroma wrapper with our client
        # This provides the LangChain interface while using our persistent client
        self.vector_store = Chroma(
            client=client,
            collection_name=self.collection_name,
            embedding_function=self.embeddings,
        )

        logger.info(f"Vector store initialized at {self.persist_directory}")

    def _initialize_text_splitter(self) -> None:
        """
        Initialize text splitter for chunking documents.

        CHUNKING STRATEGY:
        - chunk_size=800: Provides enough context for LLM to understand
        - chunk_overlap=100: Prevents information loss at chunk boundaries
        - RecursiveCharacterTextSplitter: Tries to split on natural boundaries
          (paragraphs → sentences → words) instead of arbitrary character positions

        SEPARATOR PRIORITY:
        1. "\n\n" - Split on paragraph breaks (best for maintaining context)
        2. "\n" - Split on line breaks
        3. ". " - Split on sentence ends
        4. " " - Split on word boundaries
        5. "" - Character-level split (last resort)
        """
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,  # 800 tokens (optimized after testing)
            chunk_overlap=settings.chunk_overlap,  # 100 tokens overlap
            length_function=len,  # Use character count (simple but effective)
            separators=["\n\n", "\n", ". ", " ", ""],  # Priority order for splitting
        )
        logger.info(
            f"Text splitter initialized: chunk_size={settings.chunk_size}, "
            f"overlap={settings.chunk_overlap}"
        )

    def load_document(self, file_path: str | Path) -> Tuple[str, Dict[str, Any]]:
        """
        Load and extract text from a document.

        Supports PDF, TXT, and DOCX formats.

        Args:
            file_path: Path to the document file

        Returns:
            Tuple of (extracted_text, metadata)

        Raises:
            ValidationError: If file validation fails
            RAGError: If document loading fails
        """
        logger.info(f"Loading document: {file_path}")

        # Validate file
        try:
            path = validate_file(file_path)
        except ValidationError as e:
            logger.error(f"File validation failed: {e}")
            raise

        # Extract text based on file type
        try:
            extension = path.suffix.lower()

            if extension == ".pdf":
                text, metadata = self._load_pdf(path)
            elif extension == ".txt":
                text, metadata = self._load_txt(path)
            elif extension == ".docx":
                text, metadata = self._load_docx(path)
            else:
                raise RAGError(f"Unsupported file type: {extension}")

            # Add common metadata
            metadata.update({
                "source": path.name,
                "file_path": str(path),
                "file_type": extension,
                "doc_id": generate_doc_id(path),
            })

            logger.info(f"Successfully loaded document: {path.name} ({len(text)} chars)")
            return text, metadata

        except Exception as e:
            logger.error(f"Failed to load document {file_path}: {e}")
            raise RAGError(f"Document loading failed: {e}") from e

    def _load_pdf(self, path: Path) -> Tuple[str, Dict[str, Any]]:
        """Load text from PDF file."""
        text_parts = []
        metadata = {"page_count": 0}

        with open(path, "rb") as file:
            pdf_reader = pypdf.PdfReader(file)
            metadata["page_count"] = len(pdf_reader.pages)

            for page_num, page in enumerate(pdf_reader.pages, start=1):
                text = page.extract_text()
                if text.strip():
                    text_parts.append(text)

        return "\n\n".join(text_parts), metadata

    def _load_txt(self, path: Path) -> Tuple[str, Dict[str, Any]]:
        """Load text from TXT file."""
        with open(path, "r", encoding="utf-8", errors="ignore") as file:
            text = file.read()

        metadata = {"page_count": 1}
        return text, metadata

    def _load_docx(self, path: Path) -> Tuple[str, Dict[str, Any]]:
        """Load text from DOCX file."""
        try:
            from docx import Document as DocxDocument
        except ImportError:
            raise RAGError(
                "python-docx is required for DOCX support. "
                "Install with: pip install python-docx"
            )

        doc = DocxDocument(path)
        text_parts = [paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()]
        metadata = {"page_count": len(doc.sections)}

        return "\n\n".join(text_parts), metadata

    def process_document(
        self,
        text: str,
        doc_name: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> int:
        """
        Process document text: chunk, embed, and store in vector database.

        Args:
            text: Document text content
            doc_name: Name/identifier for the document
            metadata: Optional metadata to attach to chunks

        Returns:
            Number of chunks created

        Raises:
            RAGError: If processing fails
        """
        logger.info(f"Processing document: {doc_name}")

        if not text or not text.strip():
            raise RAGError("Cannot process empty document")

        try:
            # Create chunks
            chunks = self.text_splitter.split_text(text)
            logger.info(f"Created {len(chunks)} chunks from {doc_name}")

            if len(chunks) == 0:
                raise RAGError("No chunks created from document")

            # Create Document objects with metadata
            documents = []
            base_metadata = metadata or {}

            for i, chunk in enumerate(chunks):
                chunk_metadata = {
                    **base_metadata,
                    "source": doc_name,
                    "chunk_id": i,
                    "total_chunks": len(chunks),
                }
                documents.append(
                    Document(page_content=chunk, metadata=chunk_metadata)
                )

            # Add to vector store
            self.vector_store.add_documents(documents)
            logger.info(f"Added {len(documents)} chunks to vector store")

            # Store document metadata
            self.documents_metadata[doc_name] = {
                "chunk_count": len(chunks),
                "metadata": base_metadata,
            }

            # Note: ChromaDB 0.4+ auto-persists, no need to call persist()

            return len(chunks)

        except Exception as e:
            logger.error(f"Failed to process document {doc_name}: {e}")
            raise RAGError(f"Document processing failed: {e}") from e

    def query(
        self,
        question: str,
        k: int = 4,
        return_sources: bool = True,
    ) -> Dict[str, Any]:
        """
        Query documents and return answer with citations.

        Args:
            question: User's question
            k: Number of relevant chunks to retrieve
            return_sources: Whether to include source citations

        Returns:
            Dictionary containing:
                - answer: Generated answer
                - sources: List of source citations (if return_sources=True)
                - source_documents: List of retrieved documents

        Raises:
            ValidationError: If query validation fails
            RAGError: If query processing fails
        """
        logger.info(f"Processing query: {question[:100]}...")

        # Validate inputs
        try:
            question = validate_query(question)
            k = validate_top_k(k)
        except ValidationError as e:
            logger.error(f"Query validation failed: {e}")
            raise

        try:
            # Retrieve relevant documents using similarity search
            # NOTE: ChromaDB 0.5+ doesn't support score_threshold in search_kwargs
            # We tried adding it but got "unexpected keyword argument" error
            retriever = self.vector_store.as_retriever(
                search_type="similarity",  # Cosine similarity between embeddings
                search_kwargs={"k": k}  # Number of chunks to retrieve
            )

            # Create QA chain with custom prompt from config.py
            # The prompt instructs the LLM to use ONLY the provided context
            qa_prompt = PromptTemplate(
                template=QA_PROMPT_TEMPLATE,
                input_variables=["context", "question"],
            )

            # Build the RAG chain using LangChain's RetrievalQA
            # chain_type="stuff": All retrieved docs stuffed into single prompt
            # Alternative: "map_reduce" for larger contexts (not needed here)
            qa_chain = RetrievalQA.from_chain_type(
                llm=self.llm,
                chain_type="stuff",  # Simple approach: stuff all context into prompt
                retriever=retriever,
                return_source_documents=return_sources,
                chain_type_kwargs={"prompt": qa_prompt},
            )

            # Get answer
            result = qa_chain({"query": question})

            # Format response
            response = {
                "answer": result["result"],
                "query": question,
            }

            if return_sources and "source_documents" in result:
                sources = []
                source_docs = result["source_documents"]

                for doc in source_docs:
                    metadata = doc.metadata
                    citation = format_citation(
                        doc_name=metadata.get("source", "Unknown"),
                        page=extract_page_number(metadata),
                        chunk_id=metadata.get("chunk_id"),
                    )
                    sources.append({
                        "citation": citation,
                        "content": doc.page_content[:200] + "...",
                        "metadata": metadata,
                    })

                response["sources"] = sources
                response["source_documents"] = source_docs

            logger.info(f"Query processed successfully, retrieved {k} sources")
            return response

        except Exception as e:
            logger.error(f"Query processing failed: {e}")
            raise RAGError(f"Query failed: {e}") from e

    def summarize_document(self, doc_name: str) -> str:
        """
        Generate a comprehensive summary of a document.

        Args:
            doc_name: Name of the document to summarize

        Returns:
            Generated summary

        Raises:
            RAGError: If summarization fails
        """
        logger.info(f"Generating summary for: {doc_name}")

        try:
            # Validate document exists
            validate_document_names([doc_name], list(self.documents_metadata.keys()))

            # Retrieve all chunks for this document
            docs = self.vector_store.similarity_search(
                doc_name,
                k=20,  # Get more chunks for comprehensive summary
                filter={"source": doc_name}
            )

            if not docs:
                raise RAGError(f"No content found for document: {doc_name}")

            # Combine chunks
            content = "\n\n".join([doc.page_content for doc in docs])

            # Generate summary
            prompt = SUMMARY_PROMPT_TEMPLATE.format(content=content)
            summary = self.llm.invoke(prompt)

            # Extract text from response
            if hasattr(summary, 'content'):
                summary = summary.content

            logger.info(f"Summary generated for {doc_name}")
            return str(summary)

        except ValidationError as e:
            logger.error(f"Document validation failed: {e}")
            raise RAGError(str(e)) from e
        except Exception as e:
            logger.error(f"Summarization failed for {doc_name}: {e}")
            raise RAGError(f"Summarization failed: {e}") from e

    def compare_documents(self, doc_names: List[str]) -> str:
        """
        Compare multiple documents and highlight key differences.

        Args:
            doc_names: List of document names to compare

        Returns:
            Comparison analysis

        Raises:
            RAGError: If comparison fails
        """
        logger.info(f"Comparing documents: {doc_names}")

        try:
            # Validate documents
            doc_names = validate_document_names(
                doc_names,
                list(self.documents_metadata.keys())
            )

            if len(doc_names) < 2:
                raise RAGError("Need at least 2 documents for comparison")

            # Retrieve content for each document
            doc_contents = {}
            for doc_name in doc_names:
                docs = self.vector_store.similarity_search(
                    doc_name,
                    k=10,
                    filter={"source": doc_name}
                )
                if docs:
                    doc_contents[doc_name] = "\n".join([d.page_content for d in docs[:5]])

            if len(doc_contents) < 2:
                raise RAGError("Insufficient content retrieved for comparison")

            # Format documents for comparison
            formatted_docs = "\n\n".join([
                f"Document: {name}\n{content}"
                for name, content in doc_contents.items()
            ])

            # Generate comparison
            prompt = COMPARISON_PROMPT_TEMPLATE.format(documents=formatted_docs)
            comparison = self.llm.invoke(prompt)

            # Extract text from response
            if hasattr(comparison, 'content'):
                comparison = comparison.content

            logger.info(f"Comparison completed for {len(doc_names)} documents")
            return str(comparison)

        except ValidationError as e:
            logger.error(f"Document validation failed: {e}")
            raise RAGError(str(e)) from e
        except Exception as e:
            logger.error(f"Comparison failed: {e}")
            raise RAGError(f"Comparison failed: {e}") from e

    def clear_vector_store(self) -> None:
        """
        Clear/reset the vector store and document metadata.

        Use with caution - this removes all stored documents.
        """
        logger.warning("Clearing vector store...")

        try:
            # Delete collection
            if hasattr(self.vector_store, '_client'):
                self.vector_store._client.delete_collection(self.collection_name)

            # Reinitialize vector store
            self._initialize_vector_store()

            # Clear metadata
            self.documents_metadata.clear()

            logger.info("Vector store cleared successfully")

        except Exception as e:
            logger.error(f"Failed to clear vector store: {e}")
            raise RAGError(f"Clear operation failed: {e}") from e

    def get_document_count(self) -> int:
        """Get the number of documents in the vector store."""
        return len(self.documents_metadata)

    def get_document_list(self) -> List[str]:
        """Get list of document names in the vector store."""
        return list(self.documents_metadata.keys())

    def get_document_info(self, doc_name: str) -> Dict[str, Any]:
        """
        Get metadata and statistics for a document.

        Args:
            doc_name: Name of the document

        Returns:
            Dictionary with document information

        Raises:
            RAGError: If document not found
        """
        if doc_name not in self.documents_metadata:
            raise RAGError(f"Document not found: {doc_name}")

        return self.documents_metadata[doc_name]
