"""
ticket_routes.py — Flask routes for ticket analysis, ingestion, and listing.

Endpoints:
    POST /api/tickets/analyze  — Embed incoming ticket, return similar resolved tickets
    POST /api/tickets/ingest   — Add a resolved ticket to the vault
    GET  /api/tickets/list     — List all tickets in the vault
"""

import logging
from flask import Blueprint, request, jsonify, Response

from backend.models.ticket_ledger import AccuraTicker
from backend.services.embedding_analyst import embed_ticket_text, embed_for_storage
from backend.services.similarity_clerk import find_similar_tickets
from backend.services.resolution_vault import (
    add_ticket_to_vault,
    list_vault_tickets,
    get_vault_ticket_count,
)
from backend.config import Config

logger = logging.getLogger(__name__)
ticket_blueprint = Blueprint("tickets", __name__, url_prefix="/api/tickets")


@ticket_blueprint.route("/analyze", methods=["POST"])
def analyze_ticket() -> tuple[Response, int]:
    """
    Embed an incoming ticket and return semantically similar resolved tickets.

    Request body:
        { "title": str, "description": str }

    Response:
        {
          "query_title": str,
          "query_description": str,
          "matches": [ { ticket_id, title, similarity_score, ... } ],
          "total_matches": int,
          "similarity_threshold": float
        }
    """
    body = request.get_json(silent=True)
    if not body:
        return jsonify({"error": "Request body must be JSON"}), 400

    title = (body.get("title") or "").strip()
    description = (body.get("description") or "").strip()

    if not title:
        return jsonify({"error": "title is required"}), 400
    if not description:
        return jsonify({"error": "description is required"}), 400

    try:
        query_embedding = embed_ticket_text(title, description)
        matches = find_similar_tickets(query_embedding)
    except ValueError as validation_error:
        return jsonify({"error": str(validation_error)}), 400
    except Exception as service_error:
        logger.exception("Error during ticket analysis")
        return jsonify({"error": f"Analysis failed: {service_error}"}), 500

    return jsonify({
        "query_title": title,
        "query_description": description,
        "matches": matches,
        "total_matches": len(matches),
        "similarity_threshold": Config.SIMILARITY_THRESHOLD,
    }), 200


@ticket_blueprint.route("/ingest", methods=["POST"])
def ingest_ticket() -> tuple[Response, int]:
    """
    Add a resolved ticket to the resolution vault.

    Request body: full AccuraTicker JSON (must have status='resolved').

    Response:
        { "message": str, "ticket_id": str, "vault_count": int }
    """
    body = request.get_json(silent=True)
    if not body:
        return jsonify({"error": "Request body must be JSON"}), 400

    try:
        ticket = AccuraTicker.from_dict(body)
    except (KeyError, ValueError) as schema_error:
        return jsonify({"error": f"Invalid ticket schema: {schema_error}"}), 400

    if ticket.status != "resolved":
        return jsonify({
            "error": f"Only resolved tickets can be ingested. "
                     f"Received status: '{ticket.status}'"
        }), 400

    try:
        embedding = embed_for_storage(ticket.title, ticket.description)
        add_ticket_to_vault(ticket, embedding)
        vault_count = get_vault_ticket_count()
    except Exception as service_error:
        logger.exception("Error during ticket ingestion")
        return jsonify({"error": f"Ingestion failed: {service_error}"}), 500

    return jsonify({
        "message": "Ticket successfully added to the resolution vault",
        "ticket_id": ticket.ticket_id,
        "vault_count": vault_count,
    }), 201


@ticket_blueprint.route("/list", methods=["GET"])
def list_tickets() -> tuple[Response, int]:
    """
    List all tickets currently in the resolution vault.

    Query params:
        limit (int, default 100): Maximum number of tickets to return.

    Response:
        { "tickets": [ ... ], "total": int }
    """
    try:
        limit = int(request.args.get("limit", 100))
    except ValueError:
        return jsonify({"error": "limit must be an integer"}), 400

    try:
        tickets = list_vault_tickets(limit=limit)
    except Exception as service_error:
        logger.exception("Error listing vault tickets")
        return jsonify({"error": f"List failed: {service_error}"}), 500

    return jsonify({"tickets": tickets, "total": len(tickets)}), 200
