# DATA_GENERATION.md — Accuracount IT Ticket Analyzer

---

## Overview

Synthetic ticket data is generated using a locally running Ollama/Llama instance.
The dataset is designed with **intentional duplicate clusters** so the similarity search can be verified and demonstrated convincingly.

---

## Ollama Setup

```bash
# Confirm Ollama is running
ollama list

# Pull model if needed
ollama pull llama3.1

# Confirm API is accessible
curl http://localhost:11434/api/tags
```

Ollama base URL in config: `OLLAMA_BASE_URL=http://localhost:11434`
Model in config: `OLLAMA_MODEL=llama3.1`

---

## Dataset Composition

Target: **120 tickets total**

| Cluster Type | Count | Purpose |
|---|---|---|
| Exact duplicate pairs (reworded) | 20 tickets (10 pairs) | Proves high similarity score (>0.90) |
| Near-duplicate groups (same root cause, different symptoms) | 30 tickets (10 groups of 3) | Proves semantic understanding (0.75–0.90) |
| Resolved unrelated tickets | 50 tickets | Provides realistic vault depth, tests low false positive rate |
| Open/unresolved tickets | 20 tickets | Used as incoming demo tickets — no resolution stored |

---

## Generation Prompt Template

Use this prompt structure when calling Ollama to generate tickets.
Always instruct the model to return **only valid JSON** with no preamble.

```
You are generating synthetic IT helpdesk tickets for Accuracount Advisory Group,
a fictional Big 4-style accounting and consulting firm.

Generate {count} IT support tickets as a JSON array.
Each ticket must follow this exact schema:

{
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
}

{cluster_instructions}

Return ONLY a valid JSON array. No explanation, no markdown, no preamble.
```

---

## Cluster Instructions by Type

### Exact Duplicate Pairs
```
Generate 2 tickets that describe the SAME underlying problem using completely different wording.
Same root cause, same resolution — different title, description, and tags.
Category: {category}
```

### Near-Duplicate Groups
```
Generate 3 tickets that share the same root cause but present with different symptoms.
They should resolve to the same or very similar fix.
Category: {category}
```

### Unrelated Resolved Tickets
```
Generate {count} diverse, realistic resolved IT tickets spread across all categories.
Ensure variety in department, priority, and issue type.
```

### Open/Incoming Tickets
```
Generate {count} open, unresolved IT tickets that an employee would submit today.
Status must be "open". Resolution and resolved_at must be null.
These will be used as demo incoming tickets for similarity search.
Make them similar in theme to existing resolved tickets without being identical.
```

---

## Generation Script (`scripts/seed_vault.py`)

The seed script should:
1. Call Ollama to generate all ticket clusters
2. Validate each ticket against the `AccuraTicker` schema
3. Embed each resolved ticket via Gemini `text-embedding-004`
4. Store in ChromaDB `accuracount_resolution_vault`
5. Save raw JSON to `data/seed_tickets.json`
6. Log count of tickets stored per category

```bash
# Run via Makefile
make seed
```

---

## Demo Cluster Documentation (`data/clusters.md`)

After generation, document the intentional clusters:

```markdown
## Duplicate Pair 01
- TKT-0001: "VPN drops after laptop sleep"
- TKT-0015: "Remote connection lost when machine wakes from standby"
Expected similarity: > 0.90

## Near-Duplicate Group 01
- TKT-0003: "Can't access client portal after password reset"
- TKT-0022: "Client portal login fails with correct credentials"
- TKT-0047: "Portal authentication error after MFA change"
Expected similarity: 0.75 – 0.88
```

This file is the **ground truth** for testing and demo narration.

---

## Runtime Generation (via UI)

The `GeneratorPanel` in the React frontend calls:
- `POST /api/generate/tickets` — generates a batch of synthetic tickets and adds to vault
- `POST /api/generate/incoming` — generates a single new incoming ticket for demo search

Both endpoints use the same Ollama prompt templates above.
