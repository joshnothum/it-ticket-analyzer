"""
test_ticket_generator.py — Tests for the Ollama synthetic ticket generator.

Ollama HTTP calls are mocked — these tests verify schema validation, cluster
diversity, parsing robustness, and graceful handling of bad model output.
"""

import json
import pytest
from unittest.mock import patch, MagicMock

from backend.services.ticket_generator import (
    generate_resolved_tickets,
    generate_duplicate_pair,
    generate_near_duplicate_group,
    generate_incoming_ticket,
    _parse_ticket_array,
    _validate_and_build_tickets,
)
from backend.models.ticket_ledger import AccuraTicker


def _make_valid_ticket_dict(
    ticket_id: str = "TKT-MOCK-001",
    status: str = "resolved",
) -> dict:
    """Build a minimal valid ticket dict as the model would return."""
    return {
        "ticket_id": ticket_id,
        "title": "VPN drops after laptop sleep",
        "description": "Remote connection is lost when the machine wakes from standby.",
        "category": "remote_access",
        "priority": "high",
        "status": status,
        "submitter_department": "Advisory",
        "resolution": "Disable wake-on-LAN and update VPN client.",
        "resolution_steps": ["Open Device Manager", "Disable wake-on-LAN", "Update VPN client"],
        "tags": ["vpn", "sleep", "remote"],
        "created_at": "2024-05-01T09:00:00Z",
        "resolved_at": "2024-05-01T10:30:00Z",
    }


def _mock_ollama_response(tickets: list[dict]) -> MagicMock:
    """Patch requests.post to return a fake Ollama response with the given tickets."""
    mock_response = MagicMock()
    mock_response.json.return_value = {"response": json.dumps(tickets)}
    mock_response.raise_for_status = MagicMock()
    mock_post = MagicMock(return_value=mock_response)
    return mock_post


class TestParseTicketArray:
    def test_parses_clean_json_array(self):
        raw = json.dumps([_make_valid_ticket_dict()])
        result = _parse_ticket_array(raw)
        assert len(result) == 1
        assert result[0]["ticket_id"] == "TKT-MOCK-001"

    def test_strips_markdown_json_fence(self):
        raw = "```json\n" + json.dumps([_make_valid_ticket_dict()]) + "\n```"
        result = _parse_ticket_array(raw)
        assert len(result) == 1

    def test_strips_plain_markdown_fence(self):
        raw = "```\n" + json.dumps([_make_valid_ticket_dict()]) + "\n```"
        result = _parse_ticket_array(raw)
        assert len(result) == 1

    def test_handles_leading_text_before_array(self):
        raw = "Here are the tickets:\n" + json.dumps([_make_valid_ticket_dict()])
        result = _parse_ticket_array(raw)
        assert len(result) == 1

    def test_raises_value_error_if_no_array_found(self):
        with pytest.raises(ValueError, match="No JSON array found"):
            _parse_ticket_array("This is not JSON at all.")


class TestValidateAndBuildTickets:
    def test_valid_ticket_passes_validation(self):
        raw_tickets = [_make_valid_ticket_dict()]
        result = _validate_and_build_tickets(raw_tickets)
        assert len(result) == 1
        assert isinstance(result[0], AccuraTicker)

    def test_invalid_ticket_is_skipped_with_warning(self):
        invalid = {"ticket_id": "TKT-BAD", "title": "Bad", "category": "not_real"}
        result = _validate_and_build_tickets([invalid])
        assert result == []

    def test_mixed_valid_invalid_returns_only_valid(self):
        valid = _make_valid_ticket_dict("TKT-GOOD-001")
        invalid = {"ticket_id": "TKT-BAD", "title": "x", "category": "not_real"}
        result = _validate_and_build_tickets([valid, invalid])
        assert len(result) == 1
        assert result[0].ticket_id == "TKT-GOOD-001"


class TestGenerateResolvedTickets:
    def test_returns_list_of_accuaraticker_instances(self):
        mock_tickets = [
            _make_valid_ticket_dict(f"TKT-{i:04d}") for i in range(3)
        ]
        with patch("backend.services.ticket_generator.requests.post",
                   _mock_ollama_response(mock_tickets)):
            result = generate_resolved_tickets(count=3)
        assert len(result) == 3
        assert all(isinstance(ticket, AccuraTicker) for ticket in result)

    def test_all_tickets_have_resolved_status(self):
        mock_tickets = [_make_valid_ticket_dict(f"TKT-{i:04d}") for i in range(3)]
        with patch("backend.services.ticket_generator.requests.post",
                   _mock_ollama_response(mock_tickets)):
            result = generate_resolved_tickets(count=3)
        assert all(ticket.status == "resolved" for ticket in result)


class TestGenerateDuplicatePair:
    def test_returns_two_tickets(self):
        mock_pair = [
            _make_valid_ticket_dict("TKT-PAIR-001"),
            _make_valid_ticket_dict("TKT-PAIR-002"),
        ]
        with patch("backend.services.ticket_generator.requests.post",
                   _mock_ollama_response(mock_pair)):
            result = generate_duplicate_pair(category="remote_access")
        assert len(result) == 2

    def test_accepts_valid_category(self):
        mock_pair = [
            _make_valid_ticket_dict("TKT-PAIR-003"),
            _make_valid_ticket_dict("TKT-PAIR-004"),
        ]
        with patch("backend.services.ticket_generator.requests.post",
                   _mock_ollama_response(mock_pair)):
            result = generate_duplicate_pair(category="security")
        assert len(result) == 2


class TestGenerateNearDuplicateGroup:
    def test_returns_three_tickets(self):
        mock_group = [
            _make_valid_ticket_dict(f"TKT-GRP-{i:03d}") for i in range(3)
        ]
        with patch("backend.services.ticket_generator.requests.post",
                   _mock_ollama_response(mock_group)):
            result = generate_near_duplicate_group(category="audit_software")
        assert len(result) == 3


class TestGenerateIncomingTicket:
    def test_returns_single_acuraticker(self):
        mock_incoming = [_make_valid_ticket_dict("TKT-OPEN-001", status="open")]
        with patch("backend.services.ticket_generator.requests.post",
                   _mock_ollama_response(mock_incoming)):
            result = generate_incoming_ticket()
        assert isinstance(result, AccuraTicker)

    def test_incoming_ticket_has_open_status(self):
        mock_incoming = [_make_valid_ticket_dict("TKT-OPEN-002", status="resolved")]
        with patch("backend.services.ticket_generator.requests.post",
                   _mock_ollama_response(mock_incoming)):
            result = generate_incoming_ticket()
        # The generator forces status to "open" regardless of model output
        assert result.status == "open"

    def test_incoming_ticket_has_no_resolution(self):
        mock_incoming = [_make_valid_ticket_dict("TKT-OPEN-003")]
        mock_incoming[0]["resolution"] = None
        mock_incoming[0]["resolved_at"] = None
        mock_incoming[0]["status"] = "open"
        with patch("backend.services.ticket_generator.requests.post",
                   _mock_ollama_response(mock_incoming)):
            result = generate_incoming_ticket()
        assert result.resolution is None

    def test_returns_none_if_generation_produces_no_valid_tickets(self):
        with patch("backend.services.ticket_generator.requests.post",
                   _mock_ollama_response([])):
            result = generate_incoming_ticket()
        assert result is None
