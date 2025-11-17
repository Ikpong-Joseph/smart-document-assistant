# System Architecture: RAG Document Assistant

This document provides a comprehensive overview of the RAG Document Assistant's architecture, component design, data flow, and API interfaces.

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Component Design](#component-design)
4. [Data Flow](#data-flow)
5. [API Reference](#api-reference)
6. [Database Schema](#database-schema)
7. [Configuration Management](#configuration-management)
8. [Error Handling Strategy](#error-handling-strategy)
9. [Logging & Monitoring](#logging--monitoring)
10. [Deployment Architecture](#deployment-architecture)

---

## System Overview

### Design Philosophy

The RAG Document Assistant follows **clean architecture principles** with clear separation of concerns:

- **Presentation Layer:** Streamlit UI components handle user interaction
- **Business Logic Layer:** RAG engine orchestrates document processing and retrieval
- **Data Layer:** Vector database and configuration management
- **Cross-Cutting Concerns:** Logging, validation, error handling

### Key Design Patterns

1. **Singleton Pattern** - RAG engine instance shared across app sessions
2. **Factory Pattern** - LLM provider selection (Ollama vs OpenAI)
3. **Strategy Pattern** - Document loaders for different file types
4. **Repository Pattern** - Vector store abstraction
5. **Template Method** - Query processing pipeline

---

## Architecture Diagram

### High-Level System Architecture

```
┌───────────────────────────────────────────────────────────────┐
│                       USER INTERFACE                          │
│                    (Browser - Port 8501)                      │
└───────────────────────────────────────────────────────────────┘
                              ▲
                              │ HTTP
                              ▼
┌───────────────────────────────────────────────────────────────┐
│                    STREAMLIT APPLICATION                      │
│                         (app.py)                              │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐          │
│  │  Sidebar    │  │   Chat UI   │  │  Summary/   │          │
│  │  Component  │  │  Component  │  │  Compare UI │          │
│  └─────────────┘  └─────────────┘  └─────────────┘          │
│         │                │                 │                  │
│         └────────────────┴─────────────────┘                  │
│                          │                                    │
│                   Session State                               │
│                  (st.session_state)                           │
└───────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌───────────────────────────────────────────────────────────────┐
│                      RAG ENGINE LAYER                         │
│                    (src/rag_engine.py)                        │
│  ┌───────────────────────────────────────────────────────┐   │
│  │  DocumentRAG Class                                    │   │
│  │  ├── load_document()      - Parse PDF/TXT/DOCX       │   │
│  │  ├── process_document()   - Chunk & embed            │   │
│  │  ├── query()              - Q&A with citations       │   │
│  │  ├── summarize_document() - Generate summaries       │   │
│  │  └── compare_documents()  - Multi-doc analysis       │   │
│  └───────────────────────────────────────────────────────┘   │
└───────────────────────────────────────────────────────────────┘
         │              │              │              │
         ▼              ▼              ▼              ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  Document    │ │     Text     │ │   Embedding  │ │     LLM      │
│  Loaders     │ │   Splitters  │ │   Generator  │ │   Provider   │
│              │ │              │ │              │ │              │
│ - PyPDF      │ │ - Recursive  │ │ - Ollama     │ │ - Ollama     │
│ - TXT        │ │   Character  │ │   nomic-     │ │   llama3.1   │
│ - DOCX       │ │   Splitter   │ │   embed-text │ │              │
│              │ │ - 800/100    │ │ - OpenAI     │ │ - OpenAI     │
│              │ │   tokens     │ │   ada-002    │ │   gpt-4o     │
└──────────────┘ └──────────────┘ └──────────────┘ └──────────────┘
                                         │
                                         ▼
                              ┌──────────────────────┐
                              │   VECTOR DATABASE    │
                              │     (ChromaDB)       │
                              │                      │
                              │ - Collections        │
                              │ - Embeddings         │
                              │ - Metadata           │
                              │ - SQLite backend     │
                              └──────────────────────┘
                                         │
                                         ▼
                              ┌──────────────────────┐
                              │   PERSISTENT STORAGE │
                              │                      │
                              │ ./data/vector_store/ │
                              └──────────────────────┘
```

### Component Interaction Sequence

```
[User uploads document]
         │
         ▼
    Streamlit UI (file_uploader)
         │
         ▼
    validate_file() [validators.py]
         │
         ▼
    rag.load_document() [rag_engine.py]
         │
         ├─→ PyPDFLoader (PDF)
         ├─→ TextLoader (TXT)
         └─→ Docx2txtLoader (DOCX)
         │
         ▼
    rag.process_document()
         │
         ├─→ RecursiveCharacterTextSplitter
         │   (800 tokens, 100 overlap)
         │
         ├─→ OllamaEmbeddings.embed_documents()
         │   (Generate vectors)
         │
         └─→ vector_store.add_documents()
             (Store in ChromaDB)

[User asks question]
         │
         ▼
    Streamlit UI (chat_input)
         │
         ▼
    validate_query() [validators.py]
         │
         ▼
    rag.query(question, k=4)
         │
         ├─→ embeddings.embed_query(question)
         │   (Vectorize query)
         │
         ├─→ vector_store.similarity_search()
         │   (Find top-K chunks)
         │
         ├─→ LangChain RetrievalQA
         │   ├─→ Prompt template
         │   ├─→ Retrieved chunks as context
         │   └─→ LLM generation
         │
         └─→ Return {answer, sources}
```

---

## Component Design

### 1. Streamlit Application (`app.py`)

**Responsibility:** User interface and session management

**Key Features:**
- File upload widget with multi-file support
- Session state management for RAG engine persistence
- Tab-based navigation (Chat, Summaries, Compare)
- Real-time status updates with spinners
- Custom CSS for professional styling

**Session State Variables:**
```python
st.session_state = {
    'rag_engine': DocumentRAG,        # Singleton RAG instance
    'chat_history': List[Dict],       # Conversation log
    'processed_docs': List[str],      # Document names
    'current_summary': Dict[str, str] # Cached summaries
}
```

**File Structure:**
```python
def initialize_session_state():
    """Initialize session state variables"""

def render_sidebar():
    """File upload and document management"""

def render_chat_tab():
    """Q&A interface with chat history"""

def render_summary_tab():
    """Document summarization UI"""

def render_comparison_tab():
    """Multi-document comparison UI"""
```

---

### 2. RAG Engine (`src/rag_engine.py`)

**Responsibility:** Core RAG pipeline orchestration

**Class: `DocumentRAG`**

```python
class DocumentRAG:
    """
    Main RAG engine for document processing and querying.

    Attributes:
        settings (Settings): Pydantic configuration object
        embeddings (OllamaEmbeddings | OpenAIEmbeddings): Embedding model
        llm (OllamaLLM | ChatOpenAI): Language model
        vector_store (Chroma): Vector database instance
        text_splitter (RecursiveCharacterTextSplitter): Document chunker
        document_metadata (Dict): Tracking of processed documents
    """

    def __init__(self):
        """Initialize RAG engine with LLM and vector store"""

    def load_document(self, file_path: str | Path) -> Tuple[str, Dict]:
        """
        Load and parse a document.

        Args:
            file_path: Path to document (PDF/TXT/DOCX)

        Returns:
            Tuple of (text_content, metadata)

        Raises:
            RAGError: If document loading fails
        """

    def process_document(self, text: str, doc_name: str,
                        metadata: Dict) -> int:
        """
        Chunk document, generate embeddings, store in vector DB.

        Args:
            text: Document text content
            doc_name: Display name for document
            metadata: Document metadata (page_count, etc.)

        Returns:
            Number of chunks created
        """

    def query(self, question: str, k: int = 4,
              return_sources: bool = True) -> Dict[str, Any]:
        """
        Answer a question using RAG pipeline.

        Args:
            question: User's natural language question
            k: Number of chunks to retrieve (default 4)
            return_sources: Include source citations (default True)

        Returns:
            {
                'answer': str,
                'sources': List[{
                    'content': str,
                    'citation': str,
                    'metadata': Dict
                }]
            }
        """

    def summarize_document(self, doc_name: str) -> str:
        """
        Generate structured summary of a document.

        Args:
            doc_name: Name of document to summarize

        Returns:
            Formatted summary string
        """

    def compare_documents(self, doc_names: List[str]) -> str:
        """
        Compare multiple documents.

        Args:
            doc_names: List of document names (minimum 2)

        Returns:
            Comparison analysis string
        """
```

---

### 3. Configuration Management (`src/config.py`)

**Responsibility:** Type-safe configuration with Pydantic

```python
class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.

    Validates configuration at startup to fail fast.
    """

    # LLM Provider Settings
    openai_api_key: str = Field(default="")
    openai_model: str = Field(default="gpt-4o-mini")
    ollama_base_url: str = Field(default="http://localhost:11434")
    ollama_model: str = Field(default="llama3.1")
    enable_ollama_fallback: bool = Field(default=True)

    # RAG Configuration
    chunk_size: int = Field(default=800, ge=100, le=2000)
    chunk_overlap: int = Field(default=100, ge=0, le=500)
    default_top_k: int = Field(default=4, ge=1, le=20)

    # Vector Store
    persist_directory: str = Field(default="./data/vector_store")
    collection_name: str = Field(default="documents")

    # File Upload
    max_file_size_mb: int = Field(default=100, ge=1, le=500)
    allowed_extensions: List[str] = Field(
        default=["pdf", "txt", "docx"]
    )

    def get_llm_provider(self) -> Literal["openai", "ollama"]:
        """Determine which LLM provider to use"""

    def validate_openai_config(self) -> bool:
        """Check if OpenAI configuration is valid"""
```

---

### 4. Utilities (`src/utils/`)

#### Logger (`logger.py`)
```python
def setup_logger(log_file: Optional[str] = None,
                 log_level: Optional[str] = None) -> logger:
    """
    Configure Loguru logger with rotation and formatting.

    Features:
    - Console output with colors
    - File output with rotation (10 MB)
    - Retention policy (1 week)
    - Compression (zip)
    """
```

#### Validators (`validators.py`)
```python
def validate_file(file_path: str | Path) -> Path:
    """Validate file exists, is readable, correct type, size"""

def validate_query(query: str, max_length: int = 1000) -> str:
    """Validate user query is non-empty and within limits"""

def validate_top_k(k: int, max_k: int = 20) -> int:
    """Validate retrieval count parameter"""

def validate_document_name(name: str) -> str:
    """Validate document name format"""
```

#### Helpers (`helpers.py`)
```python
def format_citation(doc_name: str, page: Optional[int],
                   chunk_id: Optional[str]) -> str:
    """Format source citation string"""

def extract_metadata(document: LangChain.Document) -> Dict:
    """Extract metadata from LangChain document"""

def sanitize_filename(filename: str) -> str:
    """Remove unsafe characters from filenames"""
```

---

## Data Flow

### Document Processing Flow

```
1. FILE UPLOAD
   ├─ User selects file via Streamlit uploader
   ├─ File saved to temp directory
   └─ validate_file() checks type, size, permissions

2. DOCUMENT LOADING
   ├─ Detect file type (.pdf, .txt, .docx)
   ├─ Use appropriate LangChain loader:
   │  ├─ PyPDFLoader: Extract text + page metadata
   │  ├─ TextLoader: Read plain text
   │  └─ Docx2txtLoader: Parse Word document
   └─ Return (text_content, metadata)

3. TEXT CHUNKING
   ├─ RecursiveCharacterTextSplitter initialized:
   │  ├─ chunk_size = 800 tokens
   │  ├─ chunk_overlap = 100 tokens
   │  └─ separators = ["\n\n", "\n", " ", ""]
   ├─ Split text into chunks
   └─ Add metadata to each chunk:
      ├─ doc_name
      ├─ chunk_id (sequential)
      ├─ page_number (if available)
      └─ source_file

4. EMBEDDING GENERATION
   ├─ For each chunk:
   │  ├─ Send to Ollama nomic-embed-text
   │  ├─ Receive 768-dim vector
   │  └─ Batch process (32 chunks at a time)
   └─ Total time: ~0.5s per document page

5. VECTOR STORAGE
   ├─ ChromaDB.add_documents(chunks, embeddings, metadata)
   ├─ Store in collection "documents"
   ├─ Persist to ./data/vector_store/
   └─ Update document_metadata tracking
```

### Query Processing Flow

```
1. QUERY INPUT
   ├─ User types question in chat
   ├─ validate_query() checks length, content
   └─ Store in chat history

2. QUERY EMBEDDING
   ├─ Send question to embedding model
   ├─ Receive 768-dim vector
   └─ Time: ~0.1s

3. SIMILARITY SEARCH
   ├─ ChromaDB.similarity_search(query_vector, k=4)
   ├─ Calculate cosine similarity with all chunks
   ├─ Return top-K most similar chunks
   └─ Time: ~0.05s for 1000 documents

4. CONTEXT PREPARATION
   ├─ Format retrieved chunks:
   │  ├─ Chunk 1: [Doc Name, Page X] Content...
   │  ├─ Chunk 2: [Doc Name, Page Y] Content...
   │  └─ ...
   ├─ Create prompt template:
   │  ├─ System message (role definition)
   │  ├─ Context (retrieved chunks)
   │  └─ Question
   └─ Total context: ~3000-3500 tokens

5. LLM GENERATION
   ├─ Send prompt to llama3.1 (Ollama)
   ├─ Stream response tokens
   ├─ Time: 2-4s (CPU-dependent)
   └─ Receive complete answer

6. POST-PROCESSING
   ├─ Extract source citations from metadata
   ├─ Format citations: [Doc Name, p.3, chunk:5]
   ├─ Return {answer, sources}
   └─ Display in Streamlit UI
```

---

## API Reference

### Core RAG Engine Methods

#### `load_document(file_path: str | Path) -> Tuple[str, Dict[str, Any]]`

Loads and parses a document from disk.

**Parameters:**
- `file_path` (str | Path): Absolute or relative path to document

**Returns:**
- `Tuple[str, Dict]`: (text_content, metadata)
  - `text_content`: Full extracted text
  - `metadata`: Dict with keys:
    - `page_count` (int): Number of pages (PDF only)
    - `file_type` (str): Extension without dot
    - `file_size` (int): Size in bytes

**Raises:**
- `RAGError`: If file doesn't exist, unsupported type, or parsing fails

**Example:**
```python
text, metadata = rag.load_document("docs/report.pdf")
print(f"Loaded {metadata['page_count']} pages")
```

---

#### `process_document(text: str, doc_name: str, metadata: Dict) -> int`

Chunks document, generates embeddings, stores in vector database.

**Parameters:**
- `text` (str): Full document text
- `doc_name` (str): Display name (used in citations)
- `metadata` (Dict): Document metadata from `load_document()`

**Returns:**
- `int`: Number of chunks created

**Raises:**
- `RAGError`: If embedding generation or storage fails

**Example:**
```python
chunks = rag.process_document(
    text=text,
    doc_name="Annual Report 2024",
    metadata=metadata
)
print(f"Created {chunks} chunks")
```

---

#### `query(question: str, k: int = 4, return_sources: bool = True) -> Dict[str, Any]`

Answers a question using RAG pipeline.

**Parameters:**
- `question` (str): Natural language question
- `k` (int, optional): Number of chunks to retrieve (default 4)
- `return_sources` (bool, optional): Include citations (default True)

**Returns:**
- `Dict[str, Any]`:
  ```python
  {
      'answer': str,  # LLM-generated answer
      'sources': [    # List of source chunks (if return_sources=True)
          {
              'content': str,     # Chunk text
              'citation': str,    # Formatted citation
              'metadata': {
                  'doc_name': str,
                  'page': int,
                  'chunk_id': str
              }
          },
          ...
      ]
  }
  ```

**Raises:**
- `RAGError`: If retrieval or LLM generation fails

**Example:**
```python
result = rag.query("What are the key financial metrics?", k=5)
print(result['answer'])
for source in result['sources']:
    print(f"  - {source['citation']}")
```

---

#### `summarize_document(doc_name: str) -> str`

Generates a structured summary of a document.

**Parameters:**
- `doc_name` (str): Name of document to summarize

**Returns:**
- `str`: Formatted summary with sections:
  - Main Topic
  - Key Points (bulleted list)
  - Important Details

**Raises:**
- `RAGError`: If document not found or summarization fails

**Example:**
```python
summary = rag.summarize_document("Annual Report 2024")
print(summary)
```

---

#### `compare_documents(doc_names: List[str]) -> str`

Compares multiple documents to find relationships and differences.

**Parameters:**
- `doc_names` (List[str]): List of 2+ document names

**Returns:**
- `str`: Comparison analysis with sections:
  - Common Themes
  - Key Differences
  - Unique Contributions

**Raises:**
- `RAGError`: If <2 documents provided or documents not found

**Example:**
```python
comparison = rag.compare_documents([
    "Proposal A",
    "Proposal B"
])
print(comparison)
```

---

### Utility Functions

#### `validate_file(file_path: str | Path) -> Path`

Validates file before processing.

**Checks:**
- File exists and is readable
- Extension in allowed list (pdf, txt, docx)
- Size under MAX_FILE_SIZE_MB

**Raises:** `ValidationError` if any check fails

---

#### `format_citation(doc_name: str, page: Optional[int], chunk_id: Optional[str]) -> str`

Formats a source citation string.

**Example:**
```python
>>> format_citation("Report", 5, "chunk_12")
"[Report, p.5, chunk:chunk_12]"
```

---

## Database Schema

### ChromaDB Collection Structure

**Collection Name:** `documents`

**Document Storage:**
```json
{
    "id": "uuid-generated-by-chromadb",
    "embedding": [0.123, -0.456, ...],  // 768-dim vector
    "metadata": {
        "doc_name": "Annual Report 2024",
        "chunk_id": "chunk_0",
        "page": 5,
        "source_file": "/path/to/report.pdf",
        "file_type": "pdf",
        "total_chunks": 47
    },
    "document": "Chunk text content goes here..."
}
```

**Index:** Cosine similarity on embedding vectors

**Persistence:** SQLite database at `./data/vector_store/chroma.sqlite3`

---

## Configuration Management

### Environment Variables

Loaded via `python-dotenv` from `.env` file:

```bash
# LLM Provider
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
ENABLE_OLLAMA_FALLBACK=true

# RAG Settings
CHUNK_SIZE=800
CHUNK_OVERLAP=100
DEFAULT_TOP_K=4

# Vector Store
PERSIST_DIRECTORY=./data/vector_store
COLLECTION_NAME=documents

# Application
LOG_LEVEL=INFO
MAX_FILE_SIZE_MB=100
```

### Configuration Validation

Pydantic validates on app startup:
- `chunk_overlap` < `chunk_size`
- `DEFAULT_TOP_K` between 1-20
- `MAX_FILE_SIZE_MB` > 0
- Ollama URL reachable (if `ENABLE_OLLAMA_FALLBACK=true`)

---

## Error Handling Strategy

### Error Hierarchy

```python
class RAGError(Exception):
    """Base exception for RAG engine errors"""

class DocumentLoadError(RAGError):
    """Error loading or parsing document"""

class EmbeddingError(RAGError):
    """Error generating embeddings"""

class RetrievalError(RAGError):
    """Error during vector search"""

class LLMError(RAGError):
    """Error during LLM generation"""
```

### Error Handling Pattern

```python
try:
    # Operation
except SpecificError as e:
    logger.error(f"Operation failed: {e}", exc_info=True)
    raise RAGError(f"User-friendly message") from e
```

### User-Facing Errors

Streamlit displays errors with:
```python
st.error(f"❌ {error_message}")
st.info("💡 Suggestion to fix...")
```

---

## Logging & Monitoring

### Log Levels

- **DEBUG:** Detailed function calls, variable values
- **INFO:** Key operations (document processed, query answered)
- **WARNING:** Fallbacks triggered, non-critical issues
- **ERROR:** Failed operations with stack traces

### Log Format

```
2025-01-15 14:23:45.123 | INFO     | rag_engine:process_document:245 - Processed document 'Report' into 32 chunks
2025-01-15 14:24:12.456 | ERROR    | rag_engine:query:412 - Query failed: LLM timeout
```

### Log Locations

- **Console:** Color-coded output during development
- **File:** `./logs/app.log` (rotates at 10MB, keeps 1 week)

### Metrics to Monitor (Future)

- Query latency (p50, p95, p99)
- Retrieval quality (relevance scores)
- LLM token usage
- Error rates by type

---

## Deployment Architecture

### Local Development

```
[Developer Machine]
├─ Ollama server (http://localhost:11434)
├─ Streamlit app (http://localhost:8501)
└─ ChromaDB (./data/vector_store/)
```

### Production (Docker)

```
┌─────────────────────────────────────────┐
│           Docker Container              │
│  ┌────────────────────────────────┐     │
│  │  Streamlit App                 │     │
│  │  (Exposed on port 8501)        │     │
│  └────────────────────────────────┘     │
│  ┌────────────────────────────────┐     │
│  │  Ollama Server                 │     │
│  │  (Internal port 11434)         │     │
│  └────────────────────────────────┘     │
│  ┌────────────────────────────────┐     │
│  │  ChromaDB                      │     │
│  │  (Volume mount)                │     │
│  └────────────────────────────────┘     │
└─────────────────────────────────────────┘
```

### Cloud (AWS Example)

```
┌─────────────────────────────────────────┐
│  ALB (Load Balancer)                    │
└─────────────────────────────────────────┘
                  │
    ┌─────────────┴─────────────┐
    │                           │
┌───────────────┐       ┌───────────────┐
│  EC2 (App 1)  │       │  EC2 (App 2)  │
│  - Streamlit  │       │  - Streamlit  │
│  - Ollama     │       │  - Ollama     │
└───────────────┘       └───────────────┘
         │                       │
         └───────────┬───────────┘
                     │
              ┌──────────────┐
              │  EFS Volume  │
              │  (ChromaDB)  │
              └──────────────┘
```

---

## Security Considerations

### API Key Management
- Stored in `.env` (never committed)
- Redacted in logs
- Validated at startup

### Input Validation
- File type whitelist (pdf, txt, docx)
- File size limits (default 100MB)
- Query length limits (max 1000 chars)
- Path traversal prevention

### Data Privacy
- Ollama: All data stays local
- OpenAI: Opt-out of data retention via API headers

---

## Performance Optimization

### Caching Strategy (Future)
```python
@lru_cache(maxsize=100)
def embed_query(query: str) -> List[float]:
    """Cache query embeddings"""
```

### Batch Processing
- Embeddings generated in batches of 32 chunks
- Reduces API calls and improves throughput

### Lazy Loading
- Vector store initialized only when first document processed
- Reduces startup time

---

## Key Design Decisions

### Why RAG over Fine-tuning?
- **Dynamic content**: Documents change frequently
- **No training required**: Faster iteration
- **Source attribution**: Natural citation support
- **Cost-effective**: No GPU training costs

### Why LangChain?
- **Mature ecosystem**: Well-tested components
- **Community support**: Active development
- **Abstractions**: Easy to swap components
- **Integration**: Works with all major LLM providers

### Why ChromaDB as default?
- **Persistence**: Built-in disk persistence
- **Filtering**: Metadata filtering support
- **Easy setup**: No external dependencies
- **Production-ready**: Battle-tested at scale

### Why Chunking at 800 tokens?
- **Balance**: Enough context, not too much noise
- **Token limits**: Fits within LLM context windows
- **Retrieval precision**: Optimized chunk size for accuracy
- **Overlap 100**: Prevents losing context at boundaries (tested vs 50)

---

## Testing Strategy

### Integration Tests
- `test_with_samples.py`: Basic RAG pipeline
- `test_demo_ready.py`: Full system validation

### Test Coverage
- Document loading (PDF/TXT/DOCX)
- Chunking and embedding
- Query processing with citations
- Summarization quality
- Multi-document comparison

---

## Future Enhancements

### Short-term
1. Multi-language support
2. Advanced search filters
3. Export conversation history
4. Document versioning

### Long-term
1. GraphRAG for complex queries
2. Hybrid search (keyword + semantic)
3. Multi-modal support (images, tables)
4. Collaborative features
5. Fine-tuned retrieval models

---

## Conclusion

This architecture prioritizes:
- **Production quality**: Type safety, error handling, logging
- **Flexibility**: Easy to swap components
- **Scalability**: Clear path to scale
- **Maintainability**: Clean code, good documentation
- **User experience**: Fast, intuitive, reliable

The design demonstrates ML engineering best practices while remaining practical and implementable.

---

**Last Updated:** November 2025
**Version:** 1.0
