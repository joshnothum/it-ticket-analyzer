# COMMIT_GUIDE.md — Accuracount IT Ticket Analyzer

---

## Format

```
type(scope): short imperative description

Optional body: what changed and why (not how).
Optional footer: breaking changes, issue refs.
```

**Types:**
- `feat` — new feature
- `fix` — bug fix
- `test` — adding or updating tests
- `refactor` — code change with no behavior change
- `docs` — documentation only
- `chore` — tooling, config, dependencies
- `style` — formatting, no logic change
- `data` — seed data, schema changes, generation scripts

**Scopes:** `backend`, `frontend`, `vault`, `embeddings`, `generator`, `tests`, `config`, `docs`, `makefile`

---

## Rules

- Imperative mood: "add" not "added", "fix" not "fixes"
- Max 72 characters in subject line
- No period at end of subject line
- Body explains *why*, not *what* (the diff shows what)
- Agent prepares the message — developer reviews and commits
- Agent must audit staged files for secrets before preparing any message

---

## Examples

```bash
# Initial setup
chore(config): initialize monorepo structure with env and gitignore

# Schema
feat(backend): add AccuraTicker dataclass with full field validation

# Embedding service
feat(embeddings): wire up Gemini text-embedding-004 via embedding_analyst

# Vector store
feat(vault): scaffold ChromaDB collection and resolution_vault service

# Similarity logic
feat(backend): implement cosine similarity search in similarity_clerk

# Tests
test(vault): add pytest coverage for similarity_clerk edge cases

# Seed data
data(generator): add Ollama prompt templates and seed generation script

# Seed run
data(vault): load 120 synthetic tickets into resolution_vault

# Flask routes
feat(backend): expose ticket analyze and ingest endpoints via Flask

# Frontend scaffold
feat(frontend): scaffold React app with Vite and palette CSS variables

# UI component
feat(frontend): build TicketIntakeForm with title and description fields

# Results panel
feat(frontend): render SimilarityResultsPanel with ranked TicketResultCards

# Generator UI
feat(frontend): add GeneratorPanel for Ollama ticket generation from UI

# Fix
fix(vault): decode JSON-encoded tags and resolution_steps on retrieval

# Docs
docs: add AGENTS, ARCHITECTURE, SCHEMA, DATA_GENERATION, COMMIT_GUIDE

# Makefile
chore(makefile): add dev, seed, test, and lint targets
```

---

## Commit Checklist (Agent Pre-Commit Audit)

Before preparing any commit message, confirm:

- [ ] No API keys, tokens, or passwords in staged files
- [ ] `.env` is not staged
- [ ] `.env.example` exists and has placeholder values only
- [ ] No `print()` debug statements left in production code
- [ ] New functions have docstrings
- [ ] If new logic was added — is there a corresponding test?

If any item fails, flag it to the developer before providing the commit message.
