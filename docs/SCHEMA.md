# SCHEMA.md — Accuracount IT Ticket Analyzer

---

## Ticket Schema

### Python Dataclass (`ticket_ledger.py`)

```python
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime

@dataclass
class AccuraTicker:
    """
    Represents a single IT support ticket in the Accuracount system.
    Named AccuraTicker — informative (it's a ticket) + thematic (Accuracount).
    """
    ticket_id: str                          # e.g. "TKT-0042"
    title: str                              # Short summary of the issue
    description: str                        # Full description from submitter
    category: str                           # See valid categories below
    priority: str                           # low | medium | high | critical
    status: str                             # open | resolved | closed | duplicate
    submitter_department: str               # e.g. "Audit", "Tax", "Advisory"
    resolution: Optional[str] = None        # How it was fixed — null if unresolved
    resolution_steps: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    created_at: str = ""                    # ISO 8601
    resolved_at: Optional[str] = None      # ISO 8601, null if unresolved
```

---

## Valid Categories

```python
VALID_CATEGORIES = [
    "audit_software",     # CaseWare, TeamMate, Caseview issues
    "access_request",     # VPN, client portal, permissions
    "hardware",           # Laptops, monitors, docking stations
    "email_calendar",     # Outlook, Teams, scheduling
    "security",           # MFA, password reset, phishing
    "data_export",        # Excel, Power BI, report generation
    "remote_access",      # VPN, Citrix, home office
]

VALID_PRIORITIES = ["low", "medium", "high", "critical"]
VALID_STATUSES = ["open", "resolved", "closed", "duplicate"]
```

---

## JSON Representation (seed_tickets.json format)

```json
{
  "ticket_id": "TKT-0042",
  "title": "CaseWare engagement file won't sync after network reconnect",
  "description": "After losing VPN connection during an audit session, CaseWare fails to sync the engagement file on reconnect. The error reads 'File lock conflict'. Restarting CaseWare does not resolve it.",
  "category": "audit_software",
  "priority": "high",
  "status": "resolved",
  "submitter_department": "Audit",
  "resolution": "Clear the .lock file from the engagement folder on the shared drive, then re-open CaseWare.",
  "resolution_steps": [
    "Navigate to the engagement folder on the shared drive",
    "Delete any file ending in .lock",
    "Re-open CaseWare and attempt sync"
  ],
  "tags": ["casaware", "vpn", "file-lock", "sync"],
  "created_at": "2024-03-10T09:15:00Z",
  "resolved_at": "2024-03-10T11:30:00Z"
}
```

---

## ChromaDB Storage Schema

**Collection:** `accuracount_resolution_vault`

| Field | Type | Notes |
|---|---|---|
| `id` | string | ticket_id — must be unique |
| `embedding` | list[float] | 768-dim Gemini output |
| `document` | string | `title + " " + description` — what was embedded |
| `metadata.category` | string | For filtering |
| `metadata.priority` | string | For display |
| `metadata.status` | string | Only `resolved` tickets stored in vault |
| `metadata.resolution` | string | Surfaced to user on match |
| `metadata.resolution_steps` | string | JSON-encoded list |
| `metadata.tags` | string | JSON-encoded list |
| `metadata.submitter_department` | string | For display |
| `metadata.created_at` | string | ISO 8601 |
| `metadata.resolved_at` | string | ISO 8601 |

**Important:** ChromaDB metadata values must be strings, ints, floats, or bools.
Lists (tags, resolution_steps) must be JSON-encoded to strings before storage and decoded on retrieval.

---

## Similarity Response Schema (API output)

```json
{
  "query_title": "CaseWare won't open after Windows update",
  "query_description": "...",
  "matches": [
    {
      "ticket_id": "TKT-0042",
      "title": "CaseWare engagement file won't sync after network reconnect",
      "similarity_score": 0.91,
      "category": "audit_software",
      "priority": "high",
      "resolution": "Clear the .lock file from the engagement folder...",
      "resolution_steps": ["step 1", "step 2"],
      "tags": ["casaware", "vpn", "file-lock"]
    }
  ],
  "total_matches": 1,
  "similarity_threshold": 0.75
}
```

---

## Similarity Threshold

Default: `0.75` (configurable via `.env` as `SIMILARITY_THRESHOLD`)
Only matches above this score are returned to the user.
Cosine similarity: `1.0` = identical, `0.0` = completely unrelated.
