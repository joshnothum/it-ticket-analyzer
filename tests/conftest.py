"""
conftest.py — Shared pytest fixtures for the Accuracount IT Ticket Analyzer test suite.

Fixtures here are available to all test modules without explicit import.
"""

import pytest
import chromadb

from backend.models.ticket_ledger import AccuraTicker


@pytest.fixture
def ephemeral_chroma_client() -> chromadb.ClientAPI:
    """
    Provide an in-memory ChromaDB client for tests.

    Uses an ephemeral client so tests never touch the production vault on disk.
    Each test that uses this fixture gets a fresh, empty client.
    """
    return chromadb.EphemeralClient()


@pytest.fixture
def resolved_ticket() -> AccuraTicker:
    """A minimal valid resolved ticket for use in tests."""
    return AccuraTicker(
        ticket_id="TKT-TEST-001",
        title="CaseWare engagement file won't sync after VPN reconnect",
        description=(
            "After losing VPN connection during an audit session, CaseWare fails "
            "to sync the engagement file on reconnect. Error reads 'File lock conflict'."
        ),
        category="audit_software",
        priority="high",
        status="resolved",
        submitter_department="Audit",
        resolution="Clear the .lock file from the engagement folder on the shared drive.",
        resolution_steps=[
            "Navigate to the engagement folder on the shared drive",
            "Delete any file ending in .lock",
            "Re-open CaseWare and attempt sync",
        ],
        tags=["casaware", "vpn", "file-lock", "sync"],
        created_at="2024-03-10T09:15:00Z",
        resolved_at="2024-03-10T11:30:00Z",
    )


@pytest.fixture
def open_ticket() -> AccuraTicker:
    """A minimal valid open/unresolved ticket for use in tests."""
    return AccuraTicker(
        ticket_id="TKT-TEST-002",
        title="Cannot log into Outlook after password reset",
        description=(
            "After IT reset my password, Outlook on my laptop keeps prompting for "
            "credentials but fails with 'incorrect password' even though the new "
            "password works on the web version."
        ),
        category="email_calendar",
        priority="medium",
        status="open",
        submitter_department="Tax",
        created_at="2024-04-01T08:00:00Z",
    )


@pytest.fixture
def fake_embedding() -> list[float]:
    """A 768-dimensional fake embedding vector for tests that don't call Gemini."""
    return [0.01] * 768
