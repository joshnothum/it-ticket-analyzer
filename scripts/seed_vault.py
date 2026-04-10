"""
seed_vault.py — One-time script to generate and load synthetic ticket data.

Generates 120 tickets across four cluster types:
  - 20 exact duplicate pairs  (10 pairs × 2)
  - 30 near-duplicate groups  (10 groups × 3)
  - 50 unrelated resolved tickets
  - 20 open/incoming tickets  (not stored in vault, saved to JSON only)

All resolved tickets are embedded via Gemini and stored in ChromaDB.
Raw JSON is saved to data/seed_tickets.json.

Usage:
    python scripts/seed_vault.py      (from project root)
    make seed
"""

import json
import logging
import sys
from pathlib import Path

# Allow imports from the project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from backend.models.ticket_ledger import AccuraTicker, VALID_CATEGORIES
from backend.services.embedding_analyst import embed_for_storage
from backend.services.resolution_vault import add_ticket_to_vault, get_vault_ticket_count
from backend.services.ticket_generator import (
    generate_duplicate_pair,
    generate_near_duplicate_group,
    generate_resolved_tickets,
    generate_incoming_ticket,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
)
logger = logging.getLogger(__name__)

SEED_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "seed_tickets.json"

DUPLICATE_PAIR_CATEGORIES = [
    "audit_software",
    "remote_access",
    "security",
    "email_calendar",
    "access_request",
    "hardware",
    "data_export",
    "audit_software",
    "remote_access",
    "security",
]

NEAR_DUPLICATE_GROUP_CATEGORIES = [
    "access_request",
    "audit_software",
    "hardware",
    "email_calendar",
    "remote_access",
    "security",
    "data_export",
    "access_request",
    "audit_software",
    "hardware",
]


def embed_and_store(ticket: AccuraTicker) -> bool:
    """
    Embed a resolved ticket and store it in the vault.

    Returns True on success, False on failure (logs the error).
    """
    try:
        embedding = embed_for_storage(ticket.title, ticket.description)
        add_ticket_to_vault(ticket, embedding)
        return True
    except Exception as error:
        logger.error("Failed to store %s: %s", ticket.ticket_id, error)
        return False


def run_seed() -> None:
    """Execute the full seed pipeline."""
    all_tickets: list[dict] = []
    vault_stored = 0
    skipped = 0

    # ── Phase 1: Exact duplicate pairs ────────────────────────────────────────
    logger.info("Phase 1/4 — Generating 10 exact duplicate pairs (20 tickets)...")
    for index, category in enumerate(DUPLICATE_PAIR_CATEGORIES, start=1):
        logger.info("  Pair %d/%d  category=%s", index, len(DUPLICATE_PAIR_CATEGORIES), category)
        try:
            pair = generate_duplicate_pair(category)
            for ticket in pair:
                all_tickets.append(ticket.to_dict())
                if embed_and_store(ticket):
                    vault_stored += 1
                else:
                    skipped += 1
        except Exception as error:
            logger.error("  Pair %d failed: %s", index, error)

    logger.info("  Phase 1 complete — vault now at %d tickets", get_vault_ticket_count())

    # ── Phase 2: Near-duplicate groups ────────────────────────────────────────
    logger.info("Phase 2/4 — Generating 10 near-duplicate groups (30 tickets)...")
    for index, category in enumerate(NEAR_DUPLICATE_GROUP_CATEGORIES, start=1):
        logger.info(
            "  Group %d/%d  category=%s", index, len(NEAR_DUPLICATE_GROUP_CATEGORIES), category
        )
        try:
            group = generate_near_duplicate_group(category)
            for ticket in group:
                all_tickets.append(ticket.to_dict())
                if embed_and_store(ticket):
                    vault_stored += 1
                else:
                    skipped += 1
        except Exception as error:
            logger.error("  Group %d failed: %s", index, error)

    logger.info("  Phase 2 complete — vault now at %d tickets", get_vault_ticket_count())

    # ── Phase 3: Unrelated resolved tickets ───────────────────────────────────
    logger.info("Phase 3/4 — Generating 50 unrelated resolved tickets...")
    try:
        unrelated = generate_resolved_tickets(count=50)
        for ticket in unrelated:
            all_tickets.append(ticket.to_dict())
            if embed_and_store(ticket):
                vault_stored += 1
            else:
                skipped += 1
    except Exception as error:
        logger.error("Phase 3 failed: %s", error)

    logger.info("  Phase 3 complete — vault now at %d tickets", get_vault_ticket_count())

    # ── Phase 4: Open/incoming tickets (JSON only, not stored in vault) ────────
    logger.info("Phase 4/4 — Generating 20 open/incoming demo tickets...")
    incoming_generated = 0
    for attempt in range(20):
        try:
            incoming_ticket = generate_incoming_ticket()
            if incoming_ticket:
                all_tickets.append(incoming_ticket.to_dict())
                incoming_generated += 1
        except Exception as error:
            logger.warning("  Incoming ticket %d failed: %s", attempt + 1, error)

    logger.info("  Phase 4 complete — %d incoming tickets generated", incoming_generated)

    # ── Save raw JSON ──────────────────────────────────────────────────────────
    SEED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(SEED_DATA_PATH, "w", encoding="utf-8") as seed_file:
        json.dump(all_tickets, seed_file, indent=2, ensure_ascii=False)

    logger.info("Saved %d total tickets to %s", len(all_tickets), SEED_DATA_PATH)

    # ── Summary ───────────────────────────────────────────────────────────────
    final_vault_count = get_vault_ticket_count()
    logger.info("─" * 60)
    logger.info("Seed complete.")
    logger.info("  Total tickets generated : %d", len(all_tickets))
    logger.info("  Stored in vault         : %d", vault_stored)
    logger.info("  Skipped (errors)        : %d", skipped)
    logger.info("  Open/incoming (JSON only): %d", incoming_generated)
    logger.info("  Vault total             : %d", final_vault_count)
    logger.info("─" * 60)

    # ── Category breakdown ────────────────────────────────────────────────────
    category_counts: dict[str, int] = {}
    for ticket_dict in all_tickets:
        category = ticket_dict.get("category", "unknown")
        category_counts[category] = category_counts.get(category, 0) + 1

    logger.info("Category breakdown:")
    for category, count in sorted(category_counts.items()):
        logger.info("  %-20s %d", category, count)


if __name__ == "__main__":
    run_seed()
