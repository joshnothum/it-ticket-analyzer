"""
test_embedding_analyst.py — Tests for the Gemini embedding service.

Gemini API calls are mocked — these tests verify the shape, validation,
and error behavior without making real network requests.
"""

import pytest
from unittest.mock import patch, MagicMock

from backend.services.embedding_analyst import (
    embed_ticket_text,
    embed_for_storage,
    EMBEDDING_DIMENSIONS,
)


def _mock_embed_content(dimensions: int = EMBEDDING_DIMENSIONS):
    """Return a mock genai.embed_content that produces a vector of given size."""
    mock = MagicMock(return_value={"embedding": [0.01] * dimensions})
    return mock


class TestEmbedTicketText:
    def test_returns_correct_dimensions(self):
        with patch("backend.services.embedding_analyst.genai") as mock_genai:
            mock_genai.embed_content = _mock_embed_content()
            result = embed_ticket_text("Laptop won't turn on", "The power button does nothing.")
            assert len(result) == EMBEDDING_DIMENSIONS

    def test_returns_list_of_floats(self):
        with patch("backend.services.embedding_analyst.genai") as mock_genai:
            mock_genai.embed_content = _mock_embed_content()
            result = embed_ticket_text("Title", "Description of the issue.")
            assert isinstance(result, list)
            assert all(isinstance(value, float) for value in result)

    def test_empty_title_raises_value_error(self):
        with pytest.raises(ValueError, match="title cannot be empty"):
            embed_ticket_text("", "Some description.")

    def test_whitespace_only_title_raises_value_error(self):
        with pytest.raises(ValueError, match="title cannot be empty"):
            embed_ticket_text("   ", "Some description.")

    def test_empty_description_raises_value_error(self):
        with pytest.raises(ValueError, match="description cannot be empty"):
            embed_ticket_text("Some title", "")

    def test_whitespace_only_description_raises_value_error(self):
        with pytest.raises(ValueError, match="description cannot be empty"):
            embed_ticket_text("Some title", "   ")

    def test_concatenates_title_and_description(self):
        """Verify the correct text is passed to the Gemini API."""
        with patch("backend.services.embedding_analyst.genai") as mock_genai:
            mock_genai.embed_content = _mock_embed_content()
            embed_ticket_text("My Title", "My Description")
            call_kwargs = mock_genai.embed_content.call_args
            content_arg = call_kwargs[1].get("content") or call_kwargs[0][1]
            assert "My Title" in content_arg
            assert "My Description" in content_arg

    def test_unexpected_dimensions_raises_runtime_error(self):
        with patch("backend.services.embedding_analyst.genai") as mock_genai:
            mock_genai.embed_content = _mock_embed_content(dimensions=512)
            with pytest.raises(RuntimeError, match="Unexpected embedding dimensions"):
                embed_ticket_text("Title", "Description")


class TestEmbedForStorage:
    def test_returns_correct_dimensions(self):
        with patch("backend.services.embedding_analyst.genai") as mock_genai:
            mock_genai.embed_content = _mock_embed_content()
            result = embed_for_storage("Resolved title", "This was fixed by restarting.")
            assert len(result) == EMBEDDING_DIMENSIONS

    def test_empty_title_raises_value_error(self):
        with pytest.raises(ValueError, match="title cannot be empty"):
            embed_for_storage("", "Description")

    def test_empty_description_raises_value_error(self):
        with pytest.raises(ValueError, match="description cannot be empty"):
            embed_for_storage("Title", "")

    def test_uses_retrieval_document_task_type(self):
        """Storage embeddings should use RETRIEVAL_DOCUMENT, not RETRIEVAL_QUERY."""
        with patch("backend.services.embedding_analyst.genai") as mock_genai:
            mock_genai.embed_content = _mock_embed_content()
            embed_for_storage("Title", "Description")
            call_kwargs = mock_genai.embed_content.call_args
            task_type = call_kwargs[1].get("task_type") or call_kwargs[0][2]
            assert task_type == "RETRIEVAL_DOCUMENT"
