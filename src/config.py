"""
Configuration module for the RAG Document Assistant.

FILE PURPOSE:
This module centralizes all configuration settings using Pydantic for validation
and type safety. It provides a single source of truth for application settings,
environment variables, and prompt templates.

DESIGN DECISIONS:
- Pydantic BaseSettings: Automatic env var loading with type validation
- Dual LLM Support: Flexible provider system (OpenAI or Ollama)
- Sensible Defaults: Production-ready values that can be overridden
- Type Safety: Full type hints with validation constraints
"""

import os
from pathlib import Path
from typing import Literal, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings with environment variable support.

    This class automatically loads values from .env file and validates them.
    All settings have sensible defaults for production use.
    """

    # Pydantic configuration for environment variable loading
    model_config = SettingsConfigDict(
        env_file=".env",  # Automatically load from .env file
        env_file_encoding="utf-8",
        case_sensitive=False,  # Allow OPENAI_API_KEY or openai_api_key
        extra="ignore"  # Ignore unknown env vars (safer for production)
    )

    # OpenAI Configuration
    openai_api_key: str = Field(
        default="",
        description="OpenAI API key for embeddings and LLM"
    )
    openai_model: str = Field(
        default="gpt-4o-mini",
        description="OpenAI model for text generation"
    )
    openai_embedding_model: str = Field(
        default="text-embedding-3-small",
        description="OpenAI model for embeddings"
    )
    openai_temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
        description="Temperature for LLM responses"
    )

    # Ollama Configuration (Fallback)
    ollama_base_url: str = Field(
        default="http://localhost:11434",
        description="Base URL for Ollama API"
    )
    ollama_model: str = Field(
        default="llama3.1",
        description="Ollama model for text generation"
    )
    ollama_embedding_model: str = Field(
        default="nomic-embed-text",
        description="Ollama model for embeddings"
    )

    # Vector Store Configuration
    vector_store_type: Literal["chromadb", "faiss"] = Field(
        default="chromadb",
        description="Type of vector store to use"
    )
    persist_directory: Path = Field(
        default=Path("./data/vector_store"),
        description="Directory for vector store persistence"
    )

    # Text Chunking Configuration
    # NOTE: chunk_size=800 and overlap=100 were chosen after testing
    # Initial values (500/50) resulted in poor retrieval quality
    # Larger chunks provide more context to the LLM for better answers
    chunk_size: int = Field(
        default=800,  # Optimal for balancing context vs. precision
        ge=100,
        le=2000,
        description="Size of text chunks for processing"
    )
    chunk_overlap: int = Field(
        default=100,  # 12.5% overlap prevents context loss at boundaries
        ge=0,
        le=500,
        description="Overlap between consecutive chunks"
    )

    # Application Settings
    max_upload_size_mb: int = Field(
        default=10,
        ge=1,
        le=100,
        description="Maximum upload file size in MB"
    )
    supported_file_types: str = Field(
        default="pdf,txt,docx",
        description="Comma-separated list of supported file types"
    )
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        description="Logging level"
    )

    # Feature Flags
    enable_ollama_fallback: bool = Field(
        default=True,
        description="Enable fallback to Ollama if OpenAI fails"
    )
    enable_caching: bool = Field(
        default=True,
        description="Enable response caching"
    )
    enable_metrics: bool = Field(
        default=False,
        description="Enable metrics collection"
    )

    # RAG Configuration
    top_k_results: int = Field(
        default=5,
        ge=1,
        le=20,
        description="Number of top results to retrieve"
    )
    similarity_threshold: float = Field(
        default=0.7,
        ge=0.0,
        le=1.0,
        description="Minimum similarity score for retrieval"
    )

    # Paths
    @property
    def base_dir(self) -> Path:
        """Get the base directory of the project."""
        return Path(__file__).parent.parent

    @property
    def data_dir(self) -> Path:
        """Get the data directory."""
        data_path = self.base_dir / "data"
        data_path.mkdir(exist_ok=True)
        return data_path

    @property
    def uploads_dir(self) -> Path:
        """Get the uploads directory."""
        uploads_path = self.data_dir / "uploads"
        uploads_path.mkdir(exist_ok=True)
        return uploads_path

    @property
    def supported_extensions(self) -> list[str]:
        """Get list of supported file extensions."""
        return [f".{ext.strip()}" for ext in self.supported_file_types.split(",")]

    def validate_openai_config(self) -> bool:
        """Check if OpenAI configuration is valid."""
        return bool(self.openai_api_key and self.openai_api_key != "")

    def get_llm_provider(self) -> Literal["openai", "ollama"]:
        """
        Determine which LLM provider to use.

        Priority order:
        1. OpenAI (if API key is set)
        2. Ollama (if fallback enabled)
        3. Error (if neither configured)

        This design allows seamless switching between providers.
        """
        if self.validate_openai_config():
            return "openai"
        elif self.enable_ollama_fallback:
            return "ollama"
        else:
            raise ValueError(
                "No valid LLM provider configured. "
                "Please set OPENAI_API_KEY or enable Ollama fallback."
            )


# Global settings instance
settings = Settings()


# Constants
APP_NAME = "RAG Document Assistant"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = (
    "Production-quality RAG-based document assistant with multi-document "
    "support, Q&A with citations, and document comparison capabilities."
)

# Prompt Templates
QA_PROMPT_TEMPLATE = """You are a precise AI assistant analyzing documents. Follow these instructions carefully:

1. Answer the question using ONLY the context provided below
2. If the context contains relevant information, provide a clear, concise answer
3. If the context does NOT contain enough information, say: "Based on the provided context, I don't have enough information to answer this question."
4. Always cite sources by mentioning the document name

Context:
{context}

Question: {question}

Provide a clear, accurate answer with source citations:"""

SUMMARY_PROMPT_TEMPLATE = """Provide a comprehensive but concise summary of the following document.

Structure your summary as follows:
1. Main Topic (1 sentence)
2. Key Points (3-5 bullet points)
3. Important Details (brief paragraph)

Document Content:
{content}

Summary:"""

COMPARISON_PROMPT_TEMPLATE = """Compare the following documents systematically:

Provide your analysis in this structure:
1. **Common Themes**: What topics/ideas appear in all documents?
2. **Key Differences**: How do the documents differ in approach, focus, or conclusions?
3. **Unique Contributions**: What does each document uniquely provide?

Be specific and cite which document makes which claims.

Documents:
{documents}

Comparison Analysis:"""
