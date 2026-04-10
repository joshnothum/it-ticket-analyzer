"""
test_ticket_ledger.py — Tests for AccuraTicker dataclass validation.
"""

import pytest
from backend.models.ticket_ledger import AccuraTicker, VALID_CATEGORIES, VALID_PRIORITIES


class TestAccuraTickerValidation:
    def test_valid_resolved_ticket_creates_successfully(self, resolved_ticket):
        assert resolved_ticket.ticket_id == "TKT-TEST-001"
        assert resolved_ticket.status == "resolved"

    def test_invalid_category_raises_value_error(self):
        with pytest.raises(ValueError, match="Invalid category"):
            AccuraTicker(
                ticket_id="TKT-BAD-001",
                title="Test ticket",
                description="Test description",
                category="not_a_real_category",
                priority="low",
                status="open",
                submitter_department="IT",
            )

    def test_invalid_priority_raises_value_error(self):
        with pytest.raises(ValueError, match="Invalid priority"):
            AccuraTicker(
                ticket_id="TKT-BAD-002",
                title="Test ticket",
                description="Test description",
                category="hardware",
                priority="urgent",  # not a valid priority
                status="open",
                submitter_department="IT",
            )

    def test_invalid_status_raises_value_error(self):
        with pytest.raises(ValueError, match="Invalid status"):
            AccuraTicker(
                ticket_id="TKT-BAD-003",
                title="Test ticket",
                description="Test description",
                category="hardware",
                priority="low",
                status="pending",  # not a valid status
                submitter_department="IT",
            )

    def test_empty_ticket_id_raises_value_error(self):
        with pytest.raises(ValueError, match="ticket_id cannot be empty"):
            AccuraTicker(
                ticket_id="   ",
                title="Test ticket",
                description="Test description",
                category="hardware",
                priority="low",
                status="open",
                submitter_department="IT",
            )

    def test_empty_title_raises_value_error(self):
        with pytest.raises(ValueError, match="title cannot be empty"):
            AccuraTicker(
                ticket_id="TKT-BAD-004",
                title="",
                description="Test description",
                category="hardware",
                priority="low",
                status="open",
                submitter_department="IT",
            )

    def test_empty_description_raises_value_error(self):
        with pytest.raises(ValueError, match="description cannot be empty"):
            AccuraTicker(
                ticket_id="TKT-BAD-005",
                title="Test ticket",
                description="  ",
                category="hardware",
                priority="low",
                status="open",
                submitter_department="IT",
            )

    def test_all_valid_categories_accepted(self):
        for category in VALID_CATEGORIES:
            ticket = AccuraTicker(
                ticket_id="TKT-CAT-001",
                title="Test",
                description="Test description",
                category=category,
                priority="low",
                status="open",
                submitter_department="IT",
            )
            assert ticket.category == category

    def test_all_valid_priorities_accepted(self):
        for priority in VALID_PRIORITIES:
            ticket = AccuraTicker(
                ticket_id="TKT-PRI-001",
                title="Test",
                description="Test description",
                category="hardware",
                priority=priority,
                status="open",
                submitter_department="IT",
            )
            assert ticket.priority == priority

    def test_optional_fields_default_correctly(self):
        ticket = AccuraTicker(
            ticket_id="TKT-DEF-001",
            title="Test",
            description="Test description",
            category="hardware",
            priority="low",
            status="open",
            submitter_department="IT",
        )
        assert ticket.resolution is None
        assert ticket.resolution_steps == []
        assert ticket.tags == []
        assert ticket.created_at == ""
        assert ticket.resolved_at is None


class TestAccuraTickerSerialization:
    def test_to_dict_returns_all_fields(self, resolved_ticket):
        ticket_dict = resolved_ticket.to_dict()
        required_keys = [
            "ticket_id", "title", "description", "category", "priority",
            "status", "submitter_department", "resolution", "resolution_steps",
            "tags", "created_at", "resolved_at",
        ]
        for key in required_keys:
            assert key in ticket_dict

    def test_from_dict_round_trips_correctly(self, resolved_ticket):
        ticket_dict = resolved_ticket.to_dict()
        restored_ticket = AccuraTicker.from_dict(ticket_dict)
        assert restored_ticket.ticket_id == resolved_ticket.ticket_id
        assert restored_ticket.title == resolved_ticket.title
        assert restored_ticket.resolution_steps == resolved_ticket.resolution_steps
        assert restored_ticket.tags == resolved_ticket.tags

    def test_from_dict_uses_defaults_for_missing_optional_fields(self):
        minimal = {
            "ticket_id": "TKT-MIN-001",
            "title": "Minimal ticket",
            "description": "Minimal description",
            "category": "hardware",
            "priority": "low",
            "status": "open",
            "submitter_department": "IT",
        }
        ticket = AccuraTicker.from_dict(minimal)
        assert ticket.resolution is None
        assert ticket.resolution_steps == []
        assert ticket.tags == []
