"""
Validation utilities for the RAG Document Assistant.

FILE PURPOSE:
Provides comprehensive input validation to prevent security issues and ensure
data quality. All user inputs and file uploads are validated before processing.

DESIGN DECISIONS:
- Security First: Validate file paths, sizes, and types to prevent attacks
- Custom Exceptions: Descriptive ValidationError for better error handling
- Early Validation: Fail fast with clear error messages
- Path Safety: Prevent directory traversal and path injection
"""

from pathlib import Path
from typing import List, Optional

from src.config import settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors."""

    pass


def validate_file_path(file_path: str | Path) -> Path:
    """
    Validate that a file exists and is accessible.

    Args:
        file_path: Path to the file

    Returns:
        Path object if valid

    Raises:
        ValidationError: If file doesn't exist or is not accessible
    """
    path = Path(file_path)

    if not path.exists():
        raise ValidationError(f"File does not exist: {file_path}")

    if not path.is_file():
        raise ValidationError(f"Path is not a file: {file_path}")

    if not path.stat().st_size > 0:
        raise ValidationError(f"File is empty: {file_path}")

    return path


def validate_file_type(file_path: str | Path) -> Path:
    """
    Validate that a file has a supported extension.

    Args:
        file_path: Path to the file

    Returns:
        Path object if valid

    Raises:
        ValidationError: If file type is not supported
    """
    path = Path(file_path)
    extension = path.suffix.lower()

    if extension not in settings.supported_extensions:
        raise ValidationError(
            f"Unsupported file type: {extension}. "
            f"Supported types: {', '.join(settings.supported_extensions)}"
        )

    return path


def validate_file_size(file_path: str | Path) -> Path:
    """
    Validate that a file is within size limits.

    Args:
        file_path: Path to the file

    Returns:
        Path object if valid

    Raises:
        ValidationError: If file exceeds size limit
    """
    path = Path(file_path)
    size_mb = path.stat().st_size / (1024 * 1024)
    max_size = settings.max_upload_size_mb

    if size_mb > max_size:
        raise ValidationError(
            f"File size ({size_mb:.2f} MB) exceeds limit ({max_size} MB)"
        )

    return path


def validate_file(file_path: str | Path) -> Path:
    """
    Comprehensive file validation (existence, type, size).

    Args:
        file_path: Path to the file

    Returns:
        Path object if all validations pass

    Raises:
        ValidationError: If any validation fails
    """
    path = validate_file_path(file_path)
    validate_file_type(path)
    validate_file_size(path)

    logger.info(f"File validated successfully: {path.name}")
    return path


def validate_query(query: str, min_length: int = 3, max_length: int = 1000) -> str:
    """
    Validate a user query.

    Args:
        query: User's question
        min_length: Minimum query length
        max_length: Maximum query length

    Returns:
        Stripped query if valid

    Raises:
        ValidationError: If query is invalid
    """
    if not query or not query.strip():
        raise ValidationError("Query cannot be empty")

    query = query.strip()

    if len(query) < min_length:
        raise ValidationError(
            f"Query too short (minimum {min_length} characters)"
        )

    if len(query) > max_length:
        raise ValidationError(
            f"Query too long (maximum {max_length} characters)"
        )

    return query


def validate_document_names(
    doc_names: List[str], available_docs: Optional[List[str]] = None
) -> List[str]:
    """
    Validate a list of document names.

    Args:
        doc_names: List of document names to validate
        available_docs: Optional list of available documents to check against

    Returns:
        List of validated document names

    Raises:
        ValidationError: If validation fails
    """
    if not doc_names or len(doc_names) == 0:
        raise ValidationError("Document list cannot be empty")

    # Remove duplicates while preserving order
    doc_names = list(dict.fromkeys(doc_names))

    # Check against available documents if provided
    if available_docs is not None:
        for doc_name in doc_names:
            if doc_name not in available_docs:
                raise ValidationError(
                    f"Document not found: {doc_name}. "
                    f"Available: {', '.join(available_docs)}"
                )

    return doc_names


def validate_top_k(k: int, min_k: int = 1, max_k: int = 20) -> int:
    """
    Validate the number of results to retrieve.

    Args:
        k: Number of results
        min_k: Minimum allowed
        max_k: Maximum allowed

    Returns:
        Validated k value

    Raises:
        ValidationError: If k is out of range
    """
    if not isinstance(k, int):
        raise ValidationError(f"k must be an integer, got {type(k)}")

    if k < min_k or k > max_k:
        raise ValidationError(
            f"k must be between {min_k} and {max_k}, got {k}"
        )

    return k


def sanitize_filename(filename: str) -> str:
    """
    Sanitize a filename by removing potentially dangerous characters.

    SECURITY NOTE:
    This prevents path traversal attacks (e.g., "../../../etc/passwd")
    and ensures filenames are safe for all operating systems.

    Args:
        filename: Original filename

    Returns:
        Sanitized filename safe for filesystem operations
    """
    # Remove path separators and null bytes (security critical)
    dangerous_chars = ['/', '\\', '\0', '..']
    sanitized = filename

    for char in dangerous_chars:
        sanitized = sanitized.replace(char, '_')

    # Remove leading/trailing whitespace and dots (prevents hidden files)
    sanitized = sanitized.strip('. ')

    # Ensure filename is not empty (prevents filesystem errors)
    if not sanitized:
        sanitized = "unnamed_file"

    return sanitized
