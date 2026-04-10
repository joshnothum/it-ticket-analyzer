"""
embedding_analyst.py — Gemini embedding service.

Vectorizes ticket text via Google Gemini text-embedding-004.
Output: 768-dimensional float vector.
All Gemini calls stay on the backend — never proxied to the frontend.
"""

import google.generativeai as genai
from backend.config import Config

EMBEDDING_MODEL = "models/text-embedding-004"
EMBEDDING_DIMENSIONS = 768


def _get_client() -> None:
    """Configure the Gemini client with the API key from config."""
    genai.configure(api_key=Config.GEMINI_API_KEY)


def embed_ticket_text(title: str, description: str) -> list[float]:
    """
    Embed a ticket's title and description into a 768-dimensional vector.

    The concatenated text (title + " " + description) is what gets embedded —
    matching the format used when tickets were stored in the vault.

    Args:
        title: The ticket's short summary.
        description: The ticket's full description.

    Returns:
        A list of 768 floats representing the ticket in vector space.

    Raises:
        ValueError: If title or description is empty.
        google.api_core.exceptions.GoogleAPIError: On Gemini API failure.
    """
    if not title.strip():
        raise ValueError("title cannot be empty for embedding")
    if not description.strip():
        raise ValueError("description cannot be empty for embedding")

    _get_client()
    combined_text = f"{title.strip()} {description.strip()}"
    result = genai.embed_content(
        model=EMBEDDING_MODEL,
        content=combined_text,
        task_type="RETRIEVAL_QUERY",
    )
    embedding = result["embedding"]

    if len(embedding) != EMBEDDING_DIMENSIONS:
        raise RuntimeError(
            f"Unexpected embedding dimensions: got {len(embedding)}, "
            f"expected {EMBEDDING_DIMENSIONS}"
        )

    return embedding


def embed_for_storage(title: str, description: str) -> list[float]:
    """
    Embed a resolved ticket for storage in the resolution vault.

    Uses RETRIEVAL_DOCUMENT task type — optimized for documents being indexed.
    Queries use RETRIEVAL_QUERY (see embed_ticket_text).

    Args:
        title: The ticket's short summary.
        description: The ticket's full description.

    Returns:
        A list of 768 floats.
    """
    if not title.strip():
        raise ValueError("title cannot be empty for embedding")
    if not description.strip():
        raise ValueError("description cannot be empty for embedding")

    _get_client()
    combined_text = f"{title.strip()} {description.strip()}"
    result = genai.embed_content(
        model=EMBEDDING_MODEL,
        content=combined_text,
        task_type="RETRIEVAL_DOCUMENT",
    )
    return result["embedding"]
