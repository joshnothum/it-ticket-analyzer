"""
test_similarity_clerk.py — Tests for the similarity search logic.

Uses an in-memory ephemeral ChromaDB client to avoid touching the production vault.
Covers: top-N retrieval, threshold filtering, empty vault, zero results, score ordering.
"""

import json
import pytest
import chromadb

from backend.services.resolution_vault import get_vault_collection, add_ticket_to_vault
from backend.services.similarity_clerk import find_similar_tickets


def _add_ticket_directly(
    collection: chromadb.Collection,
    ticket_id: str,
    title: str,
    description: str,
    embedding: list[float],
    resolution: str = "Fix applied.",
) -> None:
    """Helper to insert a ticket into a collection without going through the full service."""
    collection.upsert(
        ids=[ticket_id],
        embeddings=[embedding],
        documents=[f"{title} {description}"],
        metadatas=[{
            "ticket_id": ticket_id,
            "title": title,
            "category": "hardware",
            "priority": "medium",
            "status": "resolved",
            "submitter_department": "IT",
            "resolution": resolution,
            "resolution_steps": json.dumps(["Step 1", "Step 2"]),
            "tags": json.dumps(["tag1"]),
            "created_at": "2024-01-01T00:00:00Z",
            "resolved_at": "2024-01-01T01:00:00Z",
        }],
    )


class TestFindSimilarTickets:
    def test_returns_empty_list_for_empty_vault(self, ephemeral_chroma_client, fake_embedding):
        results = find_similar_tickets(
            query_embedding=fake_embedding,
            client=ephemeral_chroma_client,
        )
        assert results == []

    def test_returns_match_above_threshold(self, ephemeral_chroma_client, fake_embedding):
        collection = get_vault_collection(ephemeral_chroma_client)
        # Use the same vector as the query — cosine similarity will be 1.0
        _add_ticket_directly(
            collection,
            ticket_id="TKT-SIM-001",
            title="Laptop screen flickering",
            description="Screen flickers intermittently on battery power.",
            embedding=fake_embedding,
        )
        results = find_similar_tickets(
            query_embedding=fake_embedding,
            similarity_threshold=0.5,
            client=ephemeral_chroma_client,
        )
        assert len(results) == 1
        assert results[0]["ticket_id"] == "TKT-SIM-001"

    def test_filters_out_results_below_threshold(self, ephemeral_chroma_client):
        collection = get_vault_collection(ephemeral_chroma_client)
        # Stored embedding is nearly orthogonal to the query — low similarity
        stored_embedding = [0.0] * 767 + [1.0]
        query_embedding = [1.0] + [0.0] * 767
        _add_ticket_directly(
            collection,
            ticket_id="TKT-SIM-002",
            title="Unrelated ticket",
            description="Something completely different.",
            embedding=stored_embedding,
        )
        results = find_similar_tickets(
            query_embedding=query_embedding,
            similarity_threshold=0.9,
            client=ephemeral_chroma_client,
        )
        assert results == []

    def test_results_sorted_by_similarity_descending(self, ephemeral_chroma_client):
        collection = get_vault_collection(ephemeral_chroma_client)
        base = [0.01] * 768
        close = [0.01] * 767 + [0.02]
        far = [0.0] * 767 + [1.0]

        _add_ticket_directly(
            collection, "TKT-SORT-001", "Close match", "Very similar.", embedding=close
        )
        _add_ticket_directly(
            collection, "TKT-SORT-002", "Far match", "Less similar.", embedding=far
        )

        results = find_similar_tickets(
            query_embedding=base,
            similarity_threshold=0.0,
            top_n=5,
            client=ephemeral_chroma_client,
        )
        assert len(results) == 2
        assert results[0]["similarity_score"] >= results[1]["similarity_score"]

    def test_top_n_limits_results(self, ephemeral_chroma_client, fake_embedding):
        collection = get_vault_collection(ephemeral_chroma_client)
        for index in range(5):
            _add_ticket_directly(
                collection,
                ticket_id=f"TKT-TOPN-{index:03d}",
                title=f"Ticket {index}",
                description="Generic issue description.",
                embedding=fake_embedding,
            )

        results = find_similar_tickets(
            query_embedding=fake_embedding,
            similarity_threshold=0.0,
            top_n=3,
            client=ephemeral_chroma_client,
        )
        assert len(results) <= 3

    def test_match_contains_required_fields(self, ephemeral_chroma_client, fake_embedding):
        collection = get_vault_collection(ephemeral_chroma_client)
        _add_ticket_directly(
            collection,
            ticket_id="TKT-FIELDS-001",
            title="Test fields",
            description="Check that all fields are present in results.",
            embedding=fake_embedding,
        )
        results = find_similar_tickets(
            query_embedding=fake_embedding,
            similarity_threshold=0.0,
            client=ephemeral_chroma_client,
        )
        assert len(results) == 1
        match = results[0]
        required_fields = [
            "ticket_id", "title", "similarity_score", "category",
            "priority", "resolution", "resolution_steps", "tags",
        ]
        for field in required_fields:
            assert field in match, f"Missing field: {field}"

    def test_resolution_steps_decoded_as_list(self, ephemeral_chroma_client, fake_embedding):
        collection = get_vault_collection(ephemeral_chroma_client)
        _add_ticket_directly(
            collection,
            ticket_id="TKT-DECODE-001",
            title="Decode test",
            description="Verify JSON decoding of resolution_steps.",
            embedding=fake_embedding,
        )
        results = find_similar_tickets(
            query_embedding=fake_embedding,
            similarity_threshold=0.0,
            client=ephemeral_chroma_client,
        )
        assert isinstance(results[0]["resolution_steps"], list)
        assert isinstance(results[0]["tags"], list)

    def test_similarity_score_is_between_zero_and_one(
        self, ephemeral_chroma_client, fake_embedding
    ):
        collection = get_vault_collection(ephemeral_chroma_client)
        _add_ticket_directly(
            collection,
            ticket_id="TKT-SCORE-001",
            title="Score range test",
            description="Similarity score must be in [0, 1].",
            embedding=fake_embedding,
        )
        results = find_similar_tickets(
            query_embedding=fake_embedding,
            similarity_threshold=0.0,
            client=ephemeral_chroma_client,
        )
        for match in results:
            assert 0.0 <= match["similarity_score"] <= 1.0
