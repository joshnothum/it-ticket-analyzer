"""
similarity_clerk.py — Cosine similarity search against the resolution vault.

Queries ChromaDB with a pre-computed embedding and returns the top-N resolved
tickets ranked by semantic similarity. Scores below the configured threshold
are filtered out before returning.
"""

import json
import chromadb

from backend.config import Config
from backend.services.resolution_vault import get_vault_collection


def find_similar_tickets(
    query_embedding: list[float],
    top_n: int | None = None,
    similarity_threshold: float | None = None,
    client: chromadb.ClientAPI | None = None,
) -> list[dict]:
    """
    Query the resolution vault and return the most similar resolved tickets.

    Cosine distance returned by ChromaDB is converted to similarity:
        similarity = 1 - cosine_distance

    Args:
        query_embedding: 768-dim float vector for the incoming ticket.
        top_n: Max results to retrieve before threshold filtering.
               Defaults to Config.TOP_N_RESULTS.
        similarity_threshold: Minimum similarity score to include in results.
                              Defaults to Config.SIMILARITY_THRESHOLD.
        client: Optional ChromaDB client override (for tests).

    Returns:
        List of match dicts, sorted descending by similarity_score.
        Each dict contains: ticket_id, title, similarity_score, category,
        priority, resolution, resolution_steps, tags, submitter_department.

    Returns an empty list if the vault is empty or no matches exceed threshold.
    """
    effective_top_n = top_n if top_n is not None else Config.TOP_N_RESULTS
    effective_threshold = (
        similarity_threshold
        if similarity_threshold is not None
        else Config.SIMILARITY_THRESHOLD
    )

    collection = get_vault_collection(client)
    vault_count = collection.count()
    if vault_count == 0:
        return []

    query_count = min(effective_top_n, vault_count)
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=query_count,
        include=["metadatas", "distances"],
    )

    matches = []
    for metadata, distance in zip(
        results["metadatas"][0], results["distances"][0]
    ):
        similarity_score = round(1.0 - distance, 4)
        if similarity_score < effective_threshold:
            continue

        matches.append({
            "ticket_id": metadata["ticket_id"],
            "title": metadata["title"],
            "similarity_score": similarity_score,
            "category": metadata["category"],
            "priority": metadata["priority"],
            "submitter_department": metadata["submitter_department"],
            "resolution": metadata.get("resolution", ""),
            "resolution_steps": json.loads(metadata.get("resolution_steps", "[]")),
            "tags": json.loads(metadata.get("tags", "[]")),
            "created_at": metadata.get("created_at", ""),
            "resolved_at": metadata.get("resolved_at", ""),
        })

    matches.sort(key=lambda match: match["similarity_score"], reverse=True)
    return matches
