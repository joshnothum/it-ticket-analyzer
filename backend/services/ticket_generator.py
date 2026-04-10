"""
ticket_generator.py — Synthetic ticket generation via Ollama/Llama.

Generates realistic IT helpdesk tickets for Accuracount Advisory Group using
a locally running Ollama instance. Supports intentional duplicate cluster
generation for demo and testing purposes.
"""

import json
import logging
import requests

from backend.config import Config
from backend.models.ticket_ledger import AccuraTicker

logger = logging.getLogger(__name__)

_OLLAMA_GENERATE_URL = f"{Config.OLLAMA_BASE_URL}/api/generate"

_BASE_PROMPT = """You are generating synthetic IT helpdesk tickets for Accuracount Advisory Group, \
a fictional Big 4-style accounting and consulting firm.

Generate {count} IT support tickets as a JSON array.
Each ticket must follow this exact schema:

{{
  "ticket_id": "TKT-XXXX",
  "title": "...",
  "description": "...",
  "category": one of [audit_software, access_request, hardware, email_calendar, security, data_export, remote_access],
  "priority": one of [low, medium, high, critical],
  "status": "resolved",
  "submitter_department": one of [Audit, Tax, Advisory, Risk, Finance, HR, IT],
  "resolution": "...",
  "resolution_steps": ["step 1", "step 2", "step 3"],
  "tags": ["tag1", "tag2"],
  "created_at": "2024-XX-XXT00:00:00Z",
  "resolved_at": "2024-XX-XXT00:00:00Z"
}}

{cluster_instructions}

Return ONLY a valid JSON array. No explanation, no markdown, no preamble."""

_CLUSTER_INSTRUCTIONS = {
    "exact_duplicate_pair": (
        "Generate 2 tickets that describe the SAME underlying problem using completely different "
        "wording. Same root cause, same resolution — different title, description, and tags. "
        "Category: {category}"
    ),
    "near_duplicate_group": (
        "Generate 3 tickets that share the same root cause but present with different symptoms. "
        "They should resolve to the same or very similar fix. Category: {category}"
    ),
    "unrelated_resolved": (
        "Generate {count} diverse, realistic resolved IT tickets spread across all categories. "
        "Ensure variety in department, priority, and issue type."
    ),
    "open_incoming": (
        "Generate {count} open, unresolved IT tickets that an employee would submit today. "
        "Status must be 'open'. Resolution and resolved_at must be null. "
        "These will be used as demo incoming tickets for similarity search. "
        "Make them similar in theme to existing resolved tickets without being identical."
    ),
}


def _call_ollama(prompt: str) -> str:
    """
    Send a prompt to the local Ollama instance and return the raw text response.

    Args:
        prompt: The full generation prompt.

    Returns:
        Raw string response from the model.

    Raises:
        requests.exceptions.ConnectionError: If Ollama is not running.
        requests.exceptions.HTTPError: On non-200 response.
    """
    payload = {
        "model": Config.OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
    }
    response = requests.post(
        f"{Config.OLLAMA_BASE_URL}/api/generate",
        json=payload,
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["response"]


def _parse_ticket_array(raw_response: str) -> list[dict]:
    """
    Extract and parse a JSON array from the model's raw text output.

    Handles common model quirks: markdown fences, leading/trailing text.

    Args:
        raw_response: Raw string from Ollama.

    Returns:
        List of raw ticket dicts.

    Raises:
        ValueError: If no valid JSON array can be extracted.
    """
    text = raw_response.strip()

    # Strip markdown code fences if present
    if "```json" in text:
        text = text.split("```json", 1)[1]
        text = text.split("```", 1)[0]
    elif "```" in text:
        text = text.split("```", 1)[1]
        text = text.split("```", 1)[0]

    # Find the first [ and last ] to isolate the array
    start = text.find("[")
    end = text.rfind("]")
    if start == -1 or end == -1:
        raise ValueError(f"No JSON array found in model response: {text[:200]}")

    return json.loads(text[start:end + 1])


def _validate_and_build_tickets(raw_tickets: list[dict]) -> list[AccuraTicker]:
    """
    Validate raw ticket dicts against the AccuraTicker schema.

    Skips invalid tickets with a warning rather than raising — generation
    output can be imperfect.

    Args:
        raw_tickets: List of dicts from Ollama.

    Returns:
        List of validated AccuraTicker instances.
    """
    valid_tickets = []
    for raw in raw_tickets:
        try:
            ticket = AccuraTicker.from_dict(raw)
            valid_tickets.append(ticket)
        except (KeyError, ValueError) as validation_error:
            logger.warning(
                "Skipping invalid generated ticket %s: %s",
                raw.get("ticket_id", "unknown"),
                validation_error,
            )
    return valid_tickets


def generate_resolved_tickets(count: int = 10) -> list[AccuraTicker]:
    """
    Generate a batch of diverse resolved tickets via Ollama.

    Args:
        count: Number of resolved tickets to generate.

    Returns:
        List of validated AccuraTicker instances with status='resolved'.
    """
    prompt = _BASE_PROMPT.format(
        count=count,
        cluster_instructions=_CLUSTER_INSTRUCTIONS["unrelated_resolved"].format(count=count),
    )
    raw_response = _call_ollama(prompt)
    raw_tickets = _parse_ticket_array(raw_response)
    return _validate_and_build_tickets(raw_tickets)


def generate_duplicate_pair(category: str) -> list[AccuraTicker]:
    """
    Generate an exact duplicate pair — same root cause, different wording.

    Args:
        category: The ticket category for both tickets in the pair.

    Returns:
        List of 2 validated AccuraTicker instances.
    """
    prompt = _BASE_PROMPT.format(
        count=2,
        cluster_instructions=_CLUSTER_INSTRUCTIONS["exact_duplicate_pair"].format(
            category=category
        ),
    )
    raw_response = _call_ollama(prompt)
    raw_tickets = _parse_ticket_array(raw_response)
    return _validate_and_build_tickets(raw_tickets)


def generate_near_duplicate_group(category: str) -> list[AccuraTicker]:
    """
    Generate a near-duplicate group — same root cause, different symptoms.

    Args:
        category: The ticket category for all tickets in the group.

    Returns:
        List of 3 validated AccuraTicker instances.
    """
    prompt = _BASE_PROMPT.format(
        count=3,
        cluster_instructions=_CLUSTER_INSTRUCTIONS["near_duplicate_group"].format(
            category=category
        ),
    )
    raw_response = _call_ollama(prompt)
    raw_tickets = _parse_ticket_array(raw_response)
    return _validate_and_build_tickets(raw_tickets)


def generate_incoming_ticket() -> AccuraTicker | None:
    """
    Generate a single open/unresolved ticket for demo similarity search.

    Returns:
        A single AccuraTicker with status='open', or None if generation fails.
    """
    prompt = _BASE_PROMPT.format(
        count=1,
        cluster_instructions=_CLUSTER_INSTRUCTIONS["open_incoming"].format(count=1),
    )
    # Open tickets have no resolution — adjust status expectation
    open_prompt = prompt.replace('"status": "resolved"', '"status": "open"')

    raw_response = _call_ollama(open_prompt)
    raw_tickets = _parse_ticket_array(raw_response)

    # Force status to open regardless of what the model returned
    for raw in raw_tickets:
        raw["status"] = "open"
        raw["resolution"] = None
        raw["resolved_at"] = None

    tickets = _validate_and_build_tickets(raw_tickets)
    return tickets[0] if tickets else None
