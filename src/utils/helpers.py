"""
Helper utilities for the RAG Document Assistant.

FILE PURPOSE:
Provides common helper functions used throughout the application for
document processing, formatting, and data manipulation.

DESIGN DECISIONS:
- Pure Functions: No side effects for easier testing and reasoning
- Type Safety: Full type hints for all functions
- Defensive Programming: Safe division, null checks, default values
"""

import hashlib
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.utils.logger import get_logger

logger = get_logger(__name__)


def generate_doc_id(file_path: str | Path) -> str:
    """
    Generate a unique document ID based on file path and timestamp.

    Args:
        file_path: Path to the document

    Returns:
        Unique document ID
    """
    path = Path(file_path)
    timestamp = datetime.now().isoformat()
    content = f"{path.name}_{timestamp}"
    return hashlib.md5(content.encode()).hexdigest()[:12]


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.

    Args:
        size_bytes: Size in bytes

    Returns:
        Formatted string (e.g., "1.5 MB")
    """
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def extract_page_number(metadata: Dict[str, Any]) -> Optional[int]:
    """
    Extract page number from document metadata.

    Args:
        metadata: Document metadata dictionary

    Returns:
        Page number if available, None otherwise
    """
    # Try common page number keys
    page_keys = ["page", "page_number", "page_num", "p"]

    for key in page_keys:
        if key in metadata:
            try:
                return int(metadata[key])
            except (ValueError, TypeError):
                continue

    return None


def format_citation(
    doc_name: str,
    page: Optional[int] = None,
    chunk_id: Optional[str] = None
) -> str:
    """
    Format a citation string for source attribution.

    Args:
        doc_name: Name of the source document
        page: Page number (optional)
        chunk_id: Chunk identifier (optional)

    Returns:
        Formatted citation string
    """
    citation = f"[{doc_name}"

    if page is not None:
        citation += f", p.{page}"

    if chunk_id is not None:
        citation += f", chunk:{chunk_id}"

    citation += "]"
    return citation


def deduplicate_chunks(
    chunks: List[str],
    similarity_threshold: float = 0.9
) -> List[str]:
    """
    Remove duplicate or highly similar chunks.

    Args:
        chunks: List of text chunks
        similarity_threshold: Threshold for considering chunks duplicates

    Returns:
        Deduplicated list of chunks
    """
    if not chunks:
        return []

    # Simple deduplication based on exact matches
    # For more sophisticated deduplication, we'd use embeddings
    seen = set()
    unique_chunks = []

    for chunk in chunks:
        normalized = chunk.strip().lower()
        if normalized not in seen:
            seen.add(normalized)
            unique_chunks.append(chunk)

    removed_count = len(chunks) - len(unique_chunks)
    if removed_count > 0:
        logger.debug(f"Removed {removed_count} duplicate chunks")

    return unique_chunks


def truncate_text(
    text: str,
    max_length: int = 100,
    suffix: str = "..."
) -> str:
    """
    Truncate text to a maximum length.

    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated

    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text

    return text[:max_length - len(suffix)] + suffix


def format_timestamp(dt: Optional[datetime] = None) -> str:
    """
    Format a timestamp in ISO format.

    Args:
        dt: Datetime object (uses current time if None)

    Returns:
        Formatted timestamp string
    """
    if dt is None:
        dt = datetime.now()

    return dt.isoformat()


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    Safely divide two numbers, returning default if denominator is zero.

    Args:
        numerator: Numerator
        denominator: Denominator
        default: Default value to return if division by zero

    Returns:
        Result of division or default
    """
    if denominator == 0:
        return default
    return numerator / denominator


def merge_metadata(*metadata_dicts: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge multiple metadata dictionaries.

    Later dictionaries override earlier ones for conflicting keys.

    Args:
        *metadata_dicts: Variable number of metadata dictionaries

    Returns:
        Merged metadata dictionary
    """
    merged = {}
    for metadata in metadata_dicts:
        if metadata:
            merged.update(metadata)
    return merged


def count_tokens_approximate(text: str) -> int:
    """
    Approximate token count (simple word-based estimation).

    NOTE: This is a rough approximation. For production use with OpenAI,
    use tiktoken library for accurate token counting.

    APPROXIMATION: 1 token ≈ 0.75 words (based on GPT tokenization patterns)

    Args:
        text: Text to count tokens in

    Returns:
        Approximate token count
    """
    # Rough approximation: 1 token ≈ 0.75 words
    words = len(text.split())
    return int(words / 0.75)


def chunk_list(items: List[Any], chunk_size: int) -> List[List[Any]]:
    """
    Split a list into chunks of specified size.

    Args:
        items: List to chunk
        chunk_size: Size of each chunk

    Returns:
        List of chunked lists
    """
    return [
        items[i:i + chunk_size]
        for i in range(0, len(items), chunk_size)
    ]


def ensure_directory(path: str | Path) -> Path:
    """
    Ensure a directory exists, creating it if necessary.

    Args:
        path: Directory path

    Returns:
        Path object
    """
    dir_path = Path(path)
    dir_path.mkdir(parents=True, exist_ok=True)
    return dir_path
