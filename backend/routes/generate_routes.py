"""
generate_routes.py — Flask routes for Ollama-powered synthetic ticket generation.

Endpoints:
    POST /api/generate/tickets   — Generate a batch of synthetic resolved tickets
    POST /api/generate/incoming  — Generate a single incoming ticket for demo search
"""

import logging
from flask import Blueprint, request, jsonify, Response

from backend.services.ticket_generator import (
    generate_resolved_tickets,
    generate_incoming_ticket,
)
from backend.services.embedding_analyst import embed_for_storage
from backend.services.resolution_vault import add_ticket_to_vault, get_vault_ticket_count

logger = logging.getLogger(__name__)
generate_blueprint = Blueprint("generate", __name__, url_prefix="/api/generate")


@generate_blueprint.route("/tickets", methods=["POST"])
def generate_tickets() -> tuple[Response, int]:
    """
    Generate a batch of synthetic resolved tickets via Ollama and add them to the vault.

    Request body (optional):
        { "count": int }  — number of tickets to generate (default 10, max 30)

    Response:
        {
          "message": str,
          "generated": int,
          "ingested": int,
          "vault_count": int
        }
    """
    body = request.get_json(silent=True) or {}
    raw_count = body.get("count", 10)

    try:
        count = int(raw_count)
        if count < 1 or count > 30:
            raise ValueError("count must be between 1 and 30")
    except (TypeError, ValueError) as count_error:
        return jsonify({"error": str(count_error)}), 400

    try:
        tickets = generate_resolved_tickets(count=count)
    except Exception as generation_error:
        logger.exception("Ollama generation failed")
        return jsonify({"error": f"Generation failed: {generation_error}"}), 500

    ingested_count = 0
    for ticket in tickets:
        try:
            embedding = embed_for_storage(ticket.title, ticket.description)
            add_ticket_to_vault(ticket, embedding)
            ingested_count += 1
        except Exception as ingest_error:
            logger.warning(
                "Failed to ingest generated ticket %s: %s",
                ticket.ticket_id,
                ingest_error,
            )

    vault_count = get_vault_ticket_count()

    return jsonify({
        "message": f"Generated {len(tickets)} tickets, ingested {ingested_count} into vault",
        "generated": len(tickets),
        "ingested": ingested_count,
        "vault_count": vault_count,
    }), 200


@generate_blueprint.route("/incoming", methods=["POST"])
def generate_incoming() -> tuple[Response, int]:
    """
    Generate a single open/unresolved ticket for use as a demo similarity search query.

    This ticket is NOT added to the vault — it represents a new incoming request.

    Response:
        { "ticket": AccuraTicker dict }
    """
    try:
        incoming_ticket = generate_incoming_ticket()
    except Exception as generation_error:
        logger.exception("Ollama incoming ticket generation failed")
        return jsonify({"error": f"Generation failed: {generation_error}"}), 500

    if incoming_ticket is None:
        return jsonify({"error": "Generation produced no valid tickets"}), 500

    return jsonify({"ticket": incoming_ticket.to_dict()}), 200
