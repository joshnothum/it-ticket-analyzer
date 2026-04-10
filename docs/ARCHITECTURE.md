# ARCHITECTURE.md — Accuracount IT Ticket Analyzer

---

## Stack Decisions & Rationale

### Backend: Flask
- Lightweight, minimal boilerplate
- Sufficient for a demo-scale API
- Avoids FastAPI's async complexity for this scope

### Vector Store: ChromaDB
- Runs fully in-process, no separate server needed
- Persists to disk out of the box
- Simple Python API, good for demo and testing
- Cosine similarity built in

### Embeddings: Google Gemini `text-embedding-004`
- 768-dimensional output
- Strong semantic quality on short-to-medium text
- Free tier sufficient for development and demo
- Key never leaves the backend

### Synthetic Data: Ollama (local Llama)
- Runs locally — no external API cost for data generation
- Controlled schema output via structured prompts
- Enables intentional duplicate cluster generation for demo integrity

### Frontend: React + Vite
- Fast dev server
- Component-based — clean separation of intake form, results panel, generator panel
- No heavy UI library — custom styles only, per design spec

---

## Data Flow

```
[React UI]
    |
    | POST /api/tickets/analyze
    v
[Flask Route: ticket_routes.py]
    |
    | calls
    v
[embedding_analyst.py]  →  Gemini API  →  768-dim vector
    |
    | vector passed to
    v
[similarity_clerk.py]  →  ChromaDB query (cosine similarity)
    |
    | returns top-N matches
    v
[Flask Route]  →  JSON response
    |
    v
[React UI: Results Panel]
```

---

## ChromaDB Collection Design

**Collection name:** `accuracount_resolution_vault`

Each document stored with:
- `id` — ticket_id string
- `embedding` — 768-dim float list (Gemini output)
- `document` — concatenated `title + " " + description` (what was embedded)
- `metadata` — all other ticket fields (category, priority, status, resolution, etc.)

Queries return:
- `ids` — matched ticket IDs
- `distances` — cosine distance (convert to similarity: `1 - distance`)
- `metadatas` — full ticket metadata for display

---

## API Endpoints

| Method | Path | Purpose |
|---|---|---|
| POST | `/api/tickets/analyze` | Embed incoming ticket, return similar resolved tickets |
| POST | `/api/tickets/ingest` | Add a resolved ticket to the vault |
| GET | `/api/tickets/list` | List all tickets in vault |
| POST | `/api/generate/tickets` | Generate synthetic tickets via Ollama |
| POST | `/api/generate/incoming` | Generate a new incoming ticket via Ollama |
| GET | `/api/health` | Health check |

---

## Frontend Components

```
App.jsx
├── Header                  # Accuracount branding, nav
├── TicketIntakeForm        # Title + description inputs, submit
├── SimilarityResultsPanel  # Ranked list of matched resolved tickets
│   └── TicketResultCard    # Single match: score, title, resolution
├── GeneratorPanel          # Trigger Ollama generation, preview output
└── VaultStatusBar          # Count of tickets in ChromaDB
```

---

## Frontend Design Spec

**Palette:**
```css
--cream:       #F5F0E8;
--navy:        #1B2A4A;
--yellow:      #F0D060;
--navy-light:  #2E4270;
--cream-dark:  #E8E0CC;
```

**Typography:**
- Display/headers: `Playfair Display` (serif — accounting firm gravitas)
- Body/UI: `DM Mono` (monospace — technical, ticket-system feel)

**Aesthetic direction:**
- Cream background, navy text and borders
- Yellow used sparingly — similarity score badges, active states, highlights only
- Generous whitespace
- Thin borders, no drop shadows
- Ticket cards feel like physical ledger entries

---

## Environment Variables

See `.env.example` for full list. Loaded via `python-dotenv` in `config.py`.

Never pass env vars to the frontend. All sensitive calls proxied through Flask.

---

## Testing Strategy

| Module | What Gets Tested |
|---|---|
| `similarity_clerk.py` | Top-N retrieval, score thresholds, empty vault behavior, zero results |
| `embedding_analyst.py` | Output shape (768 dims), non-empty input, error on empty string |
| `ticket_generator.py` | Valid schema output, cluster diversity, Ollama connectivity |
| `ticket_ledger.py` | Dataclass validation, required fields, field types |

All tests use pytest. ChromaDB tests use an in-memory ephemeral collection (not the production vault).
