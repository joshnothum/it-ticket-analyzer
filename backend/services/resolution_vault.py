"""
resolution_vault.py — ChromaDB collection management for the resolution vault.

The vault stores all resolved tickets as embedded vectors.
Collection name: accuracount_resolution_vault
"""

import json
import chromadb
from chromadb.config import Settings

from backend.config import Config
from backend.models.ticket_ledger import AccuraTicker

_chroma_client: chromadb.ClientAPI | None = None


def _get_client() -> chromadb.ClientAPI:
    """Return (or initialize) the persistent ChromaDB client."""
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient(
            path=Config.CHROMA_VAULT_PATH,
            settings=Settings(anonymized_telemetry=False),
        )
    return _chroma_client


def get_vault_collection(client: chromadb.ClientAPI | None = None) -> chromadb.Collection:
    """
    Return the resolution vault collection, creating it if it doesn't exist.

    Uses cosine similarity — matches the geometry of Gemini embeddings.

    Args:
        client: Optional ChromaDB client (useful for injecting ephemeral
                clients in tests).

    Returns:
        The ChromaDB Collection for the resolution vault.
    """
    active_client = client or _get_client()
    return active_client.get_or_create_collection(
        name=Config.CHROMA_COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def add_ticket_to_vault(
    ticket: AccuraTicker,
    embedding: list[float],
    client: chromadb.ClientAPI | None = None,
) -> None:
    """
    Store a resolved ticket and its embedding in the vault.

    Only resolved tickets should be added — the vault is the source of truth
    for similarity search. Open tickets are never stored here.

    ChromaDB metadata values must be scalars; lists are JSON-encoded to strings.

    Args:
        ticket: The resolved AccuraTicker to store.
        embedding: 768-dim float vector from the embedding analyst.
        client: Optional ChromaDB client override (for tests).

    Raises:
        ValueError: If the ticket is not resolved.
    """
    if ticket.status != "resolved":
        raise ValueError(
            f"Only resolved tickets can be added to the vault. "
            f"Ticket {ticket.ticket_id} has status '{ticket.status}'."
        )

    collection = get_vault_collection(client)
    document_text = f"{ticket.title} {ticket.description}"

    collection.upsert(
        ids=[ticket.ticket_id],
        embeddings=[embedding],
        documents=[document_text],
        metadatas=[{
            "ticket_id": ticket.ticket_id,
            "title": ticket.title,
            "category": ticket.category,
            "priority": ticket.priority,
            "status": ticket.status,
            "submitter_department": ticket.submitter_department,
            "resolution": ticket.resolution or "",
            "resolution_steps": json.dumps(ticket.resolution_steps),
            "tags": json.dumps(ticket.tags),
            "created_at": ticket.created_at,
            "resolved_at": ticket.resolved_at or "",
        }],
    )


def get_vault_ticket_count(client: chromadb.ClientAPI | None = None) -> int:
    """Return the total number of tickets currently in the vault."""
    collection = get_vault_collection(client)
    return collection.count()


def list_vault_tickets(
    client: chromadb.ClientAPI | None = None,
    limit: int = 100,
) -> list[dict]:
    """
    Return a list of all ticket metadata from the vault.

    Args:
        client: Optional ChromaDB client override.
        limit: Maximum number of records to return.

    Returns:
        List of metadata dicts, each with decoded resolution_steps and tags.
    """
    collection = get_vault_collection(client)
    count = collection.count()
    if count == 0:
        return []

    results = collection.get(limit=min(limit, count), include=["metadatas"])
    tickets = []
    for metadata in results["metadatas"]:
        decoded = dict(metadata)
        decoded["resolution_steps"] = json.loads(decoded.get("resolution_steps", "[]"))
        decoded["tags"] = json.loads(decoded.get("tags", "[]"))
        tickets.append(decoded)
    return tickets
