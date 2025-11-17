# Contributing to RAG Document Assistant

Thank you for your interest in contributing to the RAG Document Assistant! This document provides guidelines and instructions for contributing to the project.

---

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Development Workflow](#development-workflow)
- [Code Standards](#code-standards)
- [Testing Guidelines](#testing-guidelines)
- [Submitting Changes](#submitting-changes)
- [Pull Request Process](#pull-request-process)
- [Reporting Bugs](#reporting-bugs)
- [Suggesting Enhancements](#suggesting-enhancements)

---

## Code of Conduct

This project adheres to professional standards of respectful collaboration:

- **Be respectful** of differing viewpoints and experiences
- **Accept constructive criticism** gracefully
- **Focus on what is best** for the project and community
- **Show empathy** towards other contributors

---

## Getting Started

### Prerequisites

Before contributing, ensure you have:
- Python 3.9 or higher
- Git for version control
- Ollama installed (for local testing) OR OpenAI API key
- Basic understanding of RAG systems, LangChain, and Streamlit

### First-Time Contributors

If you're new to the project:

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/genai-document-assistant.git
   cd genai-document-assistant
   ```
3. **Set up the upstream remote:**
   ```bash
   git remote add upstream https://github.com/ORIGINAL_OWNER/genai-document-assistant.git
   ```
4. **Explore the codebase** by reading `docs/ARCHITECTURE.md` and `docs/TECHNICAL_BRIEF.md`

---

## Development Setup

### 1. Create Virtual Environment

```bash
python -m venv genai-document-assistant
source genai-document-assistant/bin/activate  # On Windows: genai-document-assistant\Scripts\activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 4. Install Development Tools (Optional)

```bash
pip install black mypy flake8 pytest pytest-cov
```

---

## Development Workflow

### Branching Strategy

We follow a simplified **Git Flow** workflow:

- `main`: Production-ready code
- `develop`: Integration branch (if applicable)
- `feature/feature-name`: New features
- `bugfix/bug-description`: Bug fixes
- `docs/documentation-update`: Documentation changes

### Creating a New Branch

```bash
# Update your local main branch
git checkout main
git pull upstream main

# Create a new feature branch
git checkout -b feature/your-feature-name
```

### Making Changes

1. **Make your changes** in logical, atomic commits
2. **Test your changes** thoroughly
3. **Commit with clear messages:**
   ```bash
   git add .
   git commit -m "Add feature: brief description

   - Detailed point 1
   - Detailed point 2
   - References issue #123"
   ```

### Staying Up-to-Date

```bash
# Fetch latest changes from upstream
git fetch upstream

# Merge upstream changes into your branch
git merge upstream/main
```

---

## Code Standards

### Python Style Guide

Follow [PEP 8](https://pep8.org/) with these specific guidelines:

#### Formatting

- **Line length:** Maximum 88 characters (Black default)
- **Indentation:** 4 spaces (no tabs)
- **Imports:** Organized and grouped (standard library, third-party, local)
- **Quotes:** Prefer double quotes for strings

#### Type Hints

**All functions must include type hints:**

```python
def process_document(text: str, doc_name: str, metadata: Dict[str, Any]) -> int:
    """
    Chunk document and store in vector database.

    Args:
        text: Full document text
        doc_name: Display name for citations
        metadata: Document metadata dictionary

    Returns:
        Number of chunks created

    Raises:
        RAGError: If processing fails
    """
    ...
```

#### Docstrings

Use **Google-style docstrings** for all public functions, classes, and modules:

```python
def query(question: str, k: int = 4, return_sources: bool = True) -> Dict[str, Any]:
    """
    Answer a question using RAG pipeline.

    Args:
        question: User's natural language question
        k: Number of chunks to retrieve (default 4)
        return_sources: Include source citations (default True)

    Returns:
        Dictionary containing:
            - answer (str): Generated response
            - sources (List[Dict]): Source citations (if return_sources=True)

    Raises:
        ValidationError: If question is invalid
        RAGError: If retrieval or generation fails

    Example:
        >>> result = rag.query("What is machine learning?", k=5)
        >>> print(result['answer'])
        Machine learning is...
    """
    ...
```

#### Naming Conventions

- **Variables/Functions:** `snake_case`
- **Classes:** `PascalCase`
- **Constants:** `UPPER_SNAKE_CASE`
- **Private methods:** `_leading_underscore`

### Code Quality Tools

Before submitting, run:

```bash
# Format code with Black
black src/ tests/ app.py

# Lint with Flake8
flake8 src/ tests/ app.py --max-line-length=88

# Type check with mypy
mypy src/ app.py

# Sort imports
isort src/ tests/ app.py
```

---

## Testing Guidelines

### Testing Philosophy

- **Unit tests** for individual functions
- **Integration tests** for RAG pipeline end-to-end
- **All new features must include tests**
- **Aim for >80% code coverage** on new code

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_rag_pipeline.py

# Run with verbose output
pytest -v
```

### Writing Tests

Place tests in `tests/` directory:

```python
# tests/test_document_loading.py
import pytest
from src.rag_engine import DocumentRAG

def test_load_pdf_document():
    """Test PDF document loading."""
    rag = DocumentRAG()
    text, metadata = rag.load_document("test_data/sample.pdf")

    assert len(text) > 0
    assert metadata['file_type'] == 'pdf'
    assert 'page_count' in metadata

def test_load_invalid_file():
    """Test error handling for invalid files."""
    rag = DocumentRAG()

    with pytest.raises(DocumentLoadError):
        rag.load_document("nonexistent.pdf")
```

---

## Submitting Changes

### Pre-Submission Checklist

Before submitting a pull request, ensure:

- [ ] Code follows style guidelines (run `black`, `flake8`, `mypy`)
- [ ] All tests pass (`pytest`)
- [ ] New features include tests
- [ ] Documentation updated (if applicable)
- [ ] Commit messages are clear and descriptive
- [ ] No sensitive information (API keys, credentials) in code
- [ ] `.env` files not committed (use `.env.example`)

### Commit Message Format

Follow this structure:

```
<type>: <short summary> (50 chars or less)

<detailed description if needed>

- Bullet point 1
- Bullet point 2

Fixes #123
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code formatting (no functional changes)
- `refactor`: Code restructuring (no functional changes)
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat: Add multi-language document support

- Implement language detection
- Add language-specific embeddings
- Update UI to show detected language

Closes #45
```

```
fix: Resolve ChromaDB connection timeout

Increase connection timeout from 5s to 30s to handle
slow network conditions.

Fixes #78
```

---

## Pull Request Process

### 1. Create Pull Request

1. **Push your branch** to your fork:
   ```bash
   git push origin feature/your-feature-name
   ```
2. **Open a PR** on GitHub from your fork to the main repository
3. **Fill out the PR template** with:
   - Clear description of changes
   - Related issue numbers
   - Testing performed
   - Screenshots (if UI changes)

### 2. PR Template

```markdown
## Description
Brief description of what this PR does.

## Related Issue
Fixes #(issue number)

## Changes Made
- Change 1
- Change 2
- Change 3

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests pass
- [ ] Manual testing performed

## Screenshots (if applicable)
[Add screenshots here]

## Checklist
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] Tests pass locally
- [ ] No breaking changes (or documented if necessary)
```

### 3. Code Review

- **Respond to feedback** promptly and professionally
- **Make requested changes** in new commits (don't force-push during review)
- **Resolve conversations** after addressing feedback
- **Request re-review** after making changes

### 4. Merging

- PRs require **at least one approval** from a maintainer
- **All tests must pass** (CI checks)
- Maintainers will **squash and merge** (clean commit history)

---

## Reporting Bugs

### Before Reporting

1. **Search existing issues** to avoid duplicates
2. **Verify the bug** is reproducible
3. **Test on the latest version**

### Bug Report Template

```markdown
## Bug Description
Clear and concise description of the bug.

## Steps to Reproduce
1. Step 1
2. Step 2
3. Step 3

## Expected Behavior
What you expected to happen.

## Actual Behavior
What actually happened.

## Environment
- OS: [e.g., Ubuntu 22.04, Windows 11, macOS Ventura]
- Python version: [e.g., 3.9.7]
- LLM provider: [Ollama / OpenAI]
- Ollama version (if applicable): [e.g., 0.1.20]

## Logs
```
Paste relevant logs here
```

## Screenshots
[If applicable]

## Additional Context
Any other information that might be helpful.
```

---

## Suggesting Enhancements

### Enhancement Proposal Template

```markdown
## Feature Description
Clear description of the proposed feature.

## Problem It Solves
What problem does this feature address?

## Proposed Solution
How should this feature work?

## Alternatives Considered
What other approaches did you consider?

## Implementation Notes
Any technical considerations or challenges?

## Additional Context
Mockups, diagrams, or examples.
```

---

## Development Best Practices

### Code Organization

- **Keep functions small** (<50 lines when possible)
- **Single Responsibility Principle**: One function, one purpose
- **DRY (Don't Repeat Yourself)**: Extract common logic into utilities
- **Clear naming**: Function names should describe what they do

### Error Handling

- **Use specific exceptions** (not bare `Exception`)
- **Provide helpful error messages**
- **Log errors with context** (using Loguru)
- **Fail gracefully** where possible

Example:
```python
try:
    text, metadata = self.load_document(file_path)
except FileNotFoundError as e:
    logger.error(f"Document not found: {file_path}")
    raise DocumentLoadError(f"Could not find document: {file_path}") from e
except Exception as e:
    logger.error(f"Unexpected error loading document: {e}", exc_info=True)
    raise RAGError(f"Failed to load document: {file_path}") from e
```

### Performance Considerations

- **Profile before optimizing**: Use `cProfile` or `py-spy`
- **Cache expensive operations** when appropriate
- **Use batch processing** for multiple documents
- **Lazy load** large resources

### Security

- **Never commit credentials** (`.env` in `.gitignore`)
- **Validate all user inputs**
- **Sanitize file paths** to prevent directory traversal
- **Use environment variables** for configuration

---

## Getting Help

### Resources

- **Documentation:** `docs/` directory
- **Architecture:** `docs/ARCHITECTURE.md`
- **Technical Brief:** `docs/TECHNICAL_BRIEF.md`
- **GitHub Discussions:** For questions and discussions
- **GitHub Issues:** For bugs and feature requests

### Communication Channels

- **Issues:** Technical problems and feature requests
- **Discussions:** General questions, ideas, and feedback
- **Pull Requests:** Code review and feedback

---

## Recognition

Contributors will be recognized in:
- GitHub Contributors list
- Release notes (for significant contributions)
- `CONTRIBUTORS.md` file (if created)

---

## License

By contributing, you agree that your contributions will be licensed under the same [MIT License](../LICENSE) that covers the project.

---

**Thank you for contributing to RAG Document Assistant! Your efforts help make this project better for everyone.**
