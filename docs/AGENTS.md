# AGENTS.md — Accuracount IT Ticket Analyzer
> Primary instruction file for Claude Code, Claude Codex, and any AI coding assistant working on this project.
> Read this file fully before writing a single line of code.

---

## Project Identity

**App:** Accuracount IT Ticket Analyzer
**Purpose:** Vectorize internal IT helpdesk tickets for a fictional Big 4-style accounting firm (Accuracount). Detect semantically similar resolved tickets and surface their resolutions automatically. Demonstrate real-world vectorization using the Google Gemini Embeddings API.
**Firm name in UI/data:** Accuracount Advisory Group
**Repo:** `accuracount-ticket-analyzer` (monorepo)

---

## Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11 |
| Backend | Flask |
| Frontend | React (Vite) |
| Vector Store | ChromaDB |
| Embeddings | Google Gemini API (`text-embedding-004`) |
| Synthetic Data | Ollama (local Llama) |
| Testing | pytest |
| Package Management | pip + requirements.txt |
| Environment | python-dotenv |

---

## Core Rules — Read Before Every Session

### 1. Never Write Code First
- Propose file/folder structure before creating any files
- Explain *why* before making any architectural decision
- Flag tradeoffs explicitly — do not silently pick one option

### 2. Never Refactor Without Being Asked
- If working code could be improved, mention it — do not change it
- Refactor only when explicitly instructed

### 3. Security Is Non-Negotiable
- Never hardcode API keys, passwords, or secrets anywhere
- Verify `.env` is in `.gitignore` before suggesting any commit
- Audit every file for accidental credential exposure before preparing a commit message
- API keys never touch the frontend — all Gemini calls go through Flask backend only
- `.env.example` must exist before the first commit

### 4. Commit Messages
- Prepare commit messages for the developer — never commit automatically
- Format: `type(scope): concise description` — see `COMMIT_GUIDE.md`
- Tone: upbeat, informative, best-practice conventional commits
- Always list staged files with the message

### 5. Naming Conventions
- Names must be **informative first, thematic second**
- Theme: accounting firm IT helpdesk — use terms like `ticket`, `resolution`, `intake`, `triage`, `similarity`, `vault` (for vector store), `ledger` (for data store), `analyst`, `clerk`
- No single-letter variables except loop counters (`i`, `j`) in tight loops only
- No `var_x`, `thing`, `data2`, `temp` — ever
- Examples: `ticket_intake_router`, `similarity_clerk`, `resolution_vault`, `embedding_analyst`

### 6. Testing
- Write unit tests for: similarity logic, data ingestion, data generation
- Test file naming: `test_<module_name>.py`
- All tests go in `/tests/`
- Use pytest fixtures for shared setup
- Do not skip edge cases — test empty input, malformed tickets, zero similarity results

### 7. Frontend
- Minimal but artistic
- Color palette: cream (`#F5F0E8`), navy (`#1B2A4A`), light yellow (`#F0D060`)
- No generic layouts — intentional spacing and typography
- See `ARCHITECTURE.md` for component structure

---

## What the App Does

1. **Ingest** — Accept a new IT ticket (title + description) via the React UI
2. **Embed** — Vectorize it using Gemini `text-embedding-004`
3. **Search** — Query ChromaDB for the top-N most similar resolved tickets (cosine similarity)
4. **Surface** — Return matched tickets with similarity scores and their resolutions
5. **Generate** — Use Ollama/Llama to generate synthetic tickets and new incoming tickets for demo purposes
6. **Store** — Persist all tickets (with metadata) in ChromaDB

---

## What This App Is NOT

- Not a chatbot
- Not a classification tool
- Not a RAG pipeline (no LLM generating answers from retrieved context)
- The intelligence is in the **vector space** — surface it, explain it, don't hide it

---

## Folder Structure

```
accuracount-ticket-analyzer/
├── backend/
│   ├── app.py                  # Flask entry point
│   ├── routes/
│   │   ├── ticket_routes.py    # Ingest, search endpoints
│   │   └── generate_routes.py  # Ollama generation endpoints
│   ├── services/
│   │   ├── embedding_analyst.py    # Gemini embedding calls
│   │   ├── similarity_clerk.py     # ChromaDB query logic
│   │   ├── resolution_vault.py     # ChromaDB collection management
│   │   └── ticket_generator.py     # Ollama data generation
│   ├── models/
│   │   └── ticket_ledger.py        # Ticket schema / dataclass
│   └── config.py               # Env var loading
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   └── App.jsx
│   └── package.json
├── data/
│   ├── seed_tickets.json       # Generated seed dataset
│   └── clusters.md             # Documents intentional duplicate clusters
├── scripts/
│   └── seed_vault.py           # One-time script to embed + load seed data
├── tests/
│   ├── test_similarity_clerk.py
│   ├── test_embedding_analyst.py
│   ├── test_ticket_generator.py
│   └── test_ticket_ledger.py
├── docs/
│   ├── AGENTS.md
│   ├── ARCHITECTURE.md
│   ├── SCHEMA.md
│   ├── DATA_GENERATION.md
│   └── COMMIT_GUIDE.md
├── .env.example
├── .gitignore
├── Makefile
├── requirements.txt
└── README.md
```

---

## Session Start Checklist

Before writing any code in a new session:
- [ ] Re-read `AGENTS.md`
- [ ] Check what was last committed (`git log --oneline -10`)
- [ ] Confirm `.env` is in `.gitignore`
- [ ] Confirm `.env.example` exists
- [ ] Ask the developer what the goal for this session is
