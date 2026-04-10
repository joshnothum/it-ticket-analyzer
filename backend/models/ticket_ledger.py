"""
ticket_ledger.py — AccuraTicker dataclass and validation constants.

Named AccuraTicker: informative (it's a ticket) + thematic (Accuracount).
This is the canonical schema for all tickets in the system.
"""

from dataclasses import dataclass, field
from typing import Optional


VALID_CATEGORIES = [
    "audit_software",
    "access_request",
    "hardware",
    "email_calendar",
    "security",
    "data_export",
    "remote_access",
]

VALID_PRIORITIES = ["low", "medium", "high", "critical"]
VALID_STATUSES = ["open", "resolved", "closed", "duplicate"]

VALID_DEPARTMENTS = ["Audit", "Tax", "Advisory", "Risk", "Finance", "HR", "IT"]


@dataclass
class AccuraTicker:
    """
    Represents a single IT support ticket in the Accuracount system.

    Only resolved tickets (status == "resolved") are stored in the ChromaDB
    resolution vault. Open/unresolved tickets are used as incoming demo queries.
    """

    ticket_id: str
    title: str
    description: str
    category: str
    priority: str
    status: str
    submitter_department: str
    resolution: Optional[str] = None
    resolution_steps: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    created_at: str = ""
    resolved_at: Optional[str] = None

    def __post_init__(self):
        if self.category not in VALID_CATEGORIES:
            raise ValueError(
                f"Invalid category '{self.category}'. Must be one of: {VALID_CATEGORIES}"
            )
        if self.priority not in VALID_PRIORITIES:
            raise ValueError(
                f"Invalid priority '{self.priority}'. Must be one of: {VALID_PRIORITIES}"
            )
        if self.status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid status '{self.status}'. Must be one of: {VALID_STATUSES}"
            )
        if not self.ticket_id.strip():
            raise ValueError("ticket_id cannot be empty")
        if not self.title.strip():
            raise ValueError("title cannot be empty")
        if not self.description.strip():
            raise ValueError("description cannot be empty")

    def to_dict(self) -> dict:
        """Serialize to a plain dictionary (JSON-safe)."""
        return {
            "ticket_id": self.ticket_id,
            "title": self.title,
            "description": self.description,
            "category": self.category,
            "priority": self.priority,
            "status": self.status,
            "submitter_department": self.submitter_department,
            "resolution": self.resolution,
            "resolution_steps": self.resolution_steps,
            "tags": self.tags,
            "created_at": self.created_at,
            "resolved_at": self.resolved_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "AccuraTicker":
        """Deserialize from a plain dictionary."""
        return cls(
            ticket_id=data["ticket_id"],
            title=data["title"],
            description=data["description"],
            category=data["category"],
            priority=data["priority"],
            status=data["status"],
            submitter_department=data["submitter_department"],
            resolution=data.get("resolution"),
            resolution_steps=data.get("resolution_steps", []),
            tags=data.get("tags", []),
            created_at=data.get("created_at", ""),
            resolved_at=data.get("resolved_at"),
        )
