# RAG Document Assistant

> **A production-quality Retrieval-Augmented Generation (RAG) system that transforms how you interact with documents.**

Built with LangChain, ChromaDB, and Streamlit, this intelligent document assistant enables natural language Q&A, summarization, and multi-document comparison—all with source citations to prevent hallucinations.

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

---

## Why This Project?

**Traditional document management problems:**
- Searching hundreds of pages manually is time-consuming
- Generic AI chatbots hallucinate facts without citations
- No way to compare insights across multiple documents
- Difficult to quickly understand lengthy technical documents

**This RAG system solves these problems by:**
- Providing instant, accurate answers with source citations
- Enabling semantic search across all your documents
- Generating structured summaries automatically
- Comparing multiple documents to find relationships and differences

**Perfect for:** Legal document review, research paper analysis, technical documentation, knowledge management, and any scenario requiring intelligent document understanding.

---

## Features

### Core Capabilities
- **Interactive Q&A with Citations** - Ask questions in natural language and receive accurate answers backed by specific document sources
- **Document Summarization** - Generate structured summaries highlighting main topics, key points, and important details
- **Multi-Document Comparison** - Analyze relationships, identify common themes, and highlight unique contributions across documents
- **Session Chat History** - Maintain conversation context for follow-up questions

### Technical Excellence
- **Production-Ready Architecture** - Clean separation of concerns, comprehensive error handling, type-safe configuration
- **Flexible LLM Support** - Works with both OpenAI API and local Ollama deployment (zero API costs)
- **Multi-Format Support** - Process PDF, TXT, and DOCX files seamlessly
- **Persistent Vector Storage** - ChromaDB for reliable document embeddings with automatic persistence
- **Smart Chunking Strategy** - 800-token chunks with 100-token overlap to preserve context
- **Comprehensive Logging** - Structured logging with Loguru for debugging and monitoring
- **Input Validation** - Robust validation for file types, sizes, and query parameters

---

## Quick Start

### Prerequisites

- **Python 3.9 or higher**
- **Ollama** (for local LLM) OR **OpenAI API key**
- **Git**

### Installation

**1. Clone the repository**
```bash
git clone https://github.com/Ikpong-Joseph/smart-document-assistant.git
cd smart-document-assistant
```

**2. Set up virtual environment**
```bash
# Linux/Mac
python -m venv genai-document-assistant
source genai-document-assistant/bin/activate

# Windows
python -m venv genai-document-assistant
genai-document-assistant\Scripts\activate
```

**3. Install dependencies**
```bash
pip install -r requirements.txt
```

**4. Configure environment**
```bash
cp .env.example .env
# Edit .env with your preferred settings
```

**For Ollama (recommended for local deployment):**
```bash
# Install Ollama: https://ollama.com/download
# Pull required models
ollama pull llama3.1
ollama pull nomic-embed-text
```

**For OpenAI:**
```bash
# Add to .env file:
# OPENAI_API_KEY=your_api_key_here
```

**5. Launch the application**
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

---

## Usage Guide

### 1. Document Upload & Processing

**Sidebar → Upload Documents:**
- Click "Browse files" and select PDF, TXT, or DOCX files
- Click "Process Documents" button
- Watch as documents are chunked and indexed

**What happens under the hood:**
- Documents are split into 800-token chunks with 100-token overlap
- Each chunk is embedded using `nomic-embed-text` (Ollama) or `text-embedding-3-small` (OpenAI)
- Embeddings are stored in ChromaDB for fast semantic search

**Supported formats:**
- PDF files with text extraction
- Plain text files (.txt)
- Microsoft Word documents (.docx)

### 2. Chat Q&A with Citations

**Chat Q&A Tab:**
1. Type your question in the chat input
2. Press Enter or click Send
3. View AI-generated answer with source citations
4. Click "View Sources" to see which document chunks were used

**Example queries:**
```
What are the main differences between supervised and unsupervised learning?
How do transformers work in LLMs?
What challenges are common to both ML and LLMs?
```

**Key features:**
- Conversation history preserved during session
- Source citations prevent hallucinations
- Semantic search finds relevant context even without exact keyword matches

### 3. Document Summarization

**Summaries Tab:**
1. Select a document from the dropdown
2. Click "Generate Summary"
3. View structured summary with main topics, key points, and details

**Use cases:**
- Executive summaries for long reports
- Quick document previews
- Research paper abstracts
- Meeting notes condensation

### 4. Multi-Document Comparison

**Compare Tab:**
1. Multi-select 2+ documents
2. Click "Compare Documents"
3. View analysis showing:
   - Common themes across documents
   - Key differences and contrasts
   - Unique contributions from each document

**Use cases:**
- Comparing vendor proposals
- Analyzing research paper methodologies
- Contract comparison
- Policy document differences

---

## Project Structure

```
genai-document-assistant/
├── app.py                          # Streamlit UI application
├── requirements.txt                # Python dependencies
├── .env.example                    # Environment variables template
├── .gitignore                      # Git ignore patterns
├── setup.sh                        # Linux/Mac setup script
├── setup.bat                       # Windows setup script
│
├── src/
│   ├── __init__.py
│   ├── config.py                   # Pydantic settings & configuration
│   ├── rag_engine.py               # Core RAG pipeline (600+ lines)
│   └── utils/
│       ├── __init__.py
│       ├── logger.py               # Loguru-based logging
│       ├── validators.py           # Input validation utilities
│       └── helpers.py              # Citation formatting, etc.
│
├── data/
│   └── vector_store/               # ChromaDB persistence (auto-created)
│
├── logs/                           # Application logs (auto-created)
│
├── test_data/                      # Sample documents for demo
│   ├── ml_overview.txt
│   ├── llm_guide.txt
│   ├── sample_ml_document.txt
│   └── sample_rag_guide.txt
│
├── docs/
│   ├── ARCHITECTURE.md             # System design & architecture
│   ├── TECHNICAL_BRIEF.md          # 1-page technical overview
│   ├── demo_script.md              # 3-minute demo presentation
│   └── example_queries.txt         # Pre-written test questions
│
├── test_demo_ready.py              # Comprehensive demo readiness test
├── test_with_samples.py            # Basic integration test
├── test_rag_structure.py           # RAG engine structure verification
├── test_with_pdf.py                # Interactive PDF testing tool
│
└── .github/
    └── CONTRIBUTING.md             # Contribution guidelines
```

---

## Technical Stack

### Core Framework
- **[LangChain 0.3.7](https://langchain.com/)** - RAG orchestration, document loaders, text splitters
- **[Streamlit 1.39.0](https://streamlit.io/)** - Interactive web UI framework
- **[ChromaDB 0.5.20](https://www.trychroma.com/)** - Persistent vector database

### LLM & Embeddings
- **[Ollama](https://ollama.com/)** (Primary) - Local LLM inference (`llama3.1`, `nomic-embed-text`)
- **[OpenAI API](https://openai.com/)** (Optional) - Cloud-based alternative (`gpt-4o-mini`, `text-embedding-3-small`)

### Document Processing
- **[PyPDF 5.1.0](https://pypdf.readthedocs.io/)** - PDF text extraction
- **[python-docx 1.1.2](https://python-docx.readthedocs.io/)** - Word document parsing
- **RecursiveCharacterTextSplitter** - Intelligent text chunking

### Code Quality
- **[Pydantic 2.10.3](https://docs.pydantic.dev/)** - Type-safe configuration
- **[Loguru 0.7.3](https://loguru.readthedocs.io/)** - Structured logging
- **[python-dotenv 1.0.1](https://github.com/threecomma-io/python-dotenv)** - Environment management
- **Type hints** throughout codebase for mypy compliance

---

## Configuration

All settings are managed via environment variables in `.env`:

### LLM Provider Selection
```bash
# OpenAI (Cloud-based, requires API key)
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini
OPENAI_EMBEDDING_MODEL=text-embedding-3-small

# Ollama (Local, free)
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.1
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
ENABLE_OLLAMA_FALLBACK=true
```

### RAG Configuration
```bash
# Chunking strategy (optimized for context preservation)
CHUNK_SIZE=800
CHUNK_OVERLAP=100

# Vector store settings
VECTOR_STORE_TYPE=chromadb
PERSIST_DIRECTORY=./data/vector_store
COLLECTION_NAME=documents

# Retrieval settings
DEFAULT_TOP_K=4
```

### Application Settings
```bash
# Logging
LOG_LEVEL=INFO
LOG_FILE=./logs/app.log

# File upload limits
MAX_FILE_SIZE_MB=100
ALLOWED_EXTENSIONS=pdf,txt,docx
```

---

## Running the Demo

This project includes comprehensive demo materials for showcasing RAG capabilities.

**Pre-demo setup:**
```bash
# 1. Ensure Ollama is running with required models
ollama list  # Should show llama3.1 and nomic-embed-text

# 2. Run the demo readiness test
python test_demo_ready.py

# 3. Launch Streamlit
streamlit run app.py

# 4. Clear vector store for fresh demo (optional)
rm -rf data/vector_store/
```

**Demo flow (3 minutes):**
1. **Upload demo documents** (`ml_overview.txt`, `llm_guide.txt`)
2. **Ask example questions** (see `docs/example_queries.txt`)
3. **Generate a summary** of one document
4. **Compare both documents** to show multi-doc analysis

**Reference materials:**
- `docs/demo_script.md` - Complete presentation script with timing
- `docs/example_queries.txt` - 18 pre-written questions
- `test_demo_ready.py` - Automated test suite

---

## Testing

### Integration Test Suite
```bash
# Run basic integration tests
python test_with_samples.py

# Run comprehensive demo readiness test
python test_demo_ready.py
```

**test_demo_ready.py** validates:
- File structure completeness
- Document loading and processing
- Q&A functionality with multiple queries
- Summarization quality
- Multi-document comparison
- Answer length and source attribution

### Manual Testing
```bash
# Interactive testing with Python REPL
python
>>> from src.rag_engine import DocumentRAG
>>> rag = DocumentRAG()
>>> rag.load_document("test_data/ml_overview.txt")
>>> result = rag.query("What is machine learning?", return_sources=True)
>>> print(result['answer'])
```

---

## Architecture Overview

The system follows a **modular RAG architecture** with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit UI (app.py)                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │   Chat   │  │Summaries │  │ Compare  │  │ Settings │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
                            ▼
┌─────────────────────────────────────────────────────────────┐
│               RAG Engine (rag_engine.py)                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  load_document() → process_document() → query()      │  │
│  │  summarize_document() → compare_documents()          │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
           ▼                    ▼                    ▼
┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
│  Document Loaders│  │  Text Splitters  │  │  LLM Providers   │
│  (PDF/TXT/DOCX)  │  │  (800/100 chunks)│  │  (Ollama/OpenAI) │
└──────────────────┘  └──────────────────┘  └──────────────────┘
                            ▼
                  ┌──────────────────┐
                  │   ChromaDB       │
                  │ (Vector Storage) │
                  └──────────────────┘
```

**Key components:**

1. **Presentation Layer** (`app.py`) - Streamlit UI with session state management
2. **Business Logic** (`rag_engine.py`) - RAG pipeline orchestration, retrieval, LLM interaction
3. **Configuration** (`config.py`) - Pydantic-based settings with validation
4. **Utilities** (`utils/`) - Logging, validation, helper functions
5. **Data Layer** (ChromaDB) - Persistent vector embeddings

See `docs/ARCHITECTURE.md` for detailed design documentation.

---

## Performance Characteristics

### Chunking Strategy
- **Chunk size: 800 tokens** - Balances context richness with retrieval precision
- **Overlap: 100 tokens** - Prevents information loss at chunk boundaries
- **Splitter: RecursiveCharacterTextSplitter** - Respects paragraph and sentence boundaries

### Retrieval Quality
- **Top-K: 4 chunks** (default) - Provides sufficient context without overwhelming the LLM
- **Semantic search** - Finds relevant content even without exact keyword matches
- **No hard similarity threshold** - Ensures all potentially relevant content is considered

### Resource Usage
**With Ollama (local):**
- Zero API costs
- ~8GB RAM for llama3.1:8b model
- ~2-5 seconds per query (CPU-dependent)

**With OpenAI:**
- ~$0.02 per 1M embedding tokens
- ~$0.15 per 1M LLM tokens
- Typical cost: $5-10/month for 10K documents

### Scalability
- **Current capacity:** 1000+ documents easily handled
- **Storage:** ~1MB per 100 pages of text (embeddings)
- **For larger scale:** Consider pgvector, Pinecone, or Redis caching

---

## Future Improvements

### Short Term
- [ ] Add support for more file types (HTML, Markdown, CSV)
- [ ] Implement document metadata filtering (date, author, type)
- [ ] Add conversation export (JSON, Markdown)
- [ ] Improve summary customization (length, style)

### Medium Term
- [ ] Multi-language support for non-English documents
- [ ] Hybrid search (combine semantic + keyword matching)
- [ ] Re-ranking with cross-encoder models
- [ ] Advanced visualization (document clusters, knowledge graphs)
- [ ] API endpoints for programmatic access

### Long Term
- [ ] GraphRAG for relationship extraction
- [ ] Fine-tuning on domain-specific corpora
- [ ] Multi-modal support (images, tables in PDFs)
- [ ] Collaborative features (shared document collections)
- [ ] Cloud deployment (Docker, Kubernetes)

---

## Troubleshooting

### Ollama Connection Issues
**Error:** `Failed to connect to Ollama at http://localhost:11434`

**Solutions:**
```bash
# Check if Ollama is running
ollama list

# Start Ollama service
ollama serve

# Verify models are installed
ollama pull llama3.1
ollama pull nomic-embed-text
```

### ChromaDB "no such table" Error
**Error:** `no such table: collections`

**Solution:**
```bash
# Clear corrupted vector store
rm -rf data/vector_store/

# Restart the application
streamlit run app.py
```

### File Upload Failures
**Error:** Document processing fails silently

**Checks:**
1. Verify file size is under MAX_FILE_SIZE_MB (default 100MB)
2. Check file extension is supported (PDF, TXT, DOCX)
3. For PDFs, ensure they contain extractable text (not scanned images)
4. Review logs at `logs/app.log` for detailed error messages

### Poor Answer Quality
**Issue:** LLM returns "I don't have enough information"

**Solutions:**
1. Increase `DEFAULT_TOP_K` to retrieve more chunks (try 6-8)
2. Verify documents were processed successfully (check document count in UI)
3. Try rephrasing the question to match document terminology
4. Check if the information actually exists in uploaded documents

---

## Security Considerations

- **API Keys:** Never commit `.env` files; always use environment variables
- **File Upload:** Size limits enforced; file type validation prevents malicious uploads
- **Input Sanitization:** All user queries validated before processing
- **Data Privacy:** With Ollama, all data stays local—no external API calls
- **Logging:** Sensitive information excluded from logs (API keys redacted)

---

## Contributing

Contributions are welcome! Please see `.github/CONTRIBUTING.md` for guidelines.

**Quick contribution guide:**
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes with tests
4. Ensure code quality (`black`, `mypy`, `flake8`)
5. Commit changes (`git commit -m 'Add amazing feature'`)
6. Push to branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

---

## License

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) file for details.

**TL;DR:** You can use, modify, and distribute this code freely, even commercially. Attribution appreciated but not required.

---

## Acknowledgments

This project leverages incredible open-source tools:

- **[LangChain](https://langchain.com/)** - RAG framework and document processing
- **[Streamlit](https://streamlit.io/)** - Beautiful Python web apps
- **[ChromaDB](https://www.trychroma.com/)** - Embedding database
- **[Ollama](https://ollama.com/)** - Local LLM inference
- **[Loguru](https://loguru.readthedocs.io/)** - Simplified logging
- **[Pydantic](https://docs.pydantic.dev/)** - Data validation

Special thanks to the open-source AI community for making projects like this possible.

---

## Contact & Support

- **Issues:** [GitHub Issues](https://github.com/Ikpong-Joseph/smart-document-assistant/issues)
- **Discussions:** [GitHub Discussions](https://github.com/Ikpong-Joseph/smart-document-assistant/discussions)
- **Documentation:** See `docs/` directory for detailed technical documentation

---

**Built with care to demonstrate production-quality ML engineering practices.**

*Last updated: November 2025*
