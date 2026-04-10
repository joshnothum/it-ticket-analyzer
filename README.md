# Accuracount IT Ticket Analyzer

> Semantic similarity search for IT helpdesk tickets — powered by Google Gemini embeddings and ChromaDB.

Built to demonstrate real-world vectorization: incoming support tickets are embedded into high-dimensional vector space and matched against a vault of resolved tickets, surfacing resolutions automatically.

---

## What It Does

1. **Analyze** — Submit an IT ticket (title + description)
2. **Embed** — Vectorize it via Google Gemini `text-embedding-004`
3. **Search** — Find semantically similar resolved tickets via cosine similarity
4. **Surface** — Return matched tickets with similarity scores and step-by-step resolutions
5. **Generate** — Create synthetic tickets using a local Ollama/Llama model for demo and testing

---

## Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11, Flask |
| Frontend | React + Vite |
| Vector Store | ChromaDB (local persistence) |
| Embeddings | Google Gemini `text-embedding-004` |
| Synthetic Data | Ollama (local Llama) |
| Testing | pytest |

---

## Prerequisites

- Python 3.11
- Node.js 18+
- [Ollama](https://ollama.ai) running locally with `llama3.1` pulled
- Google Gemini API key (free tier — [get one here](https://aistudio.google.com))

---

## Setup

### 1. Clone the repo

```bash
git clone https://github.com/joshnothum/it-ticket-analyzer.git
cd it-ticket-analyzer
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### 3. Install and run

```bash
# Install all dependencies and start dev servers
make install
make dev
```

### 4. Seed the vault

```bash
# Generate synthetic tickets and load into ChromaDB
make seed
```

### 5. Run tests

```bash
make test
```

---

## Makefile Targets

| Command | Description |
|---|---|
| `make install` | Install Python and Node dependencies |
| `make dev` | Start Flask backend + Vite frontend |
| `make seed` | Generate and load synthetic ticket data |
| `make test` | Run pytest test suite |
| `make lint` | Run flake8 on backend |
| `make clean` | Remove ChromaDB vault and pycache |

---

## Project Structure

```
accuracount-ticket-analyzer/
├── backend/          # Flask API, services, models
├── frontend/         # React + Vite UI
├── data/             # Seed tickets JSON, ChromaDB vault
├── scripts/          # One-time seed and utility scripts
├── tests/            # pytest test suite
└── docs/             # Agent instructions and architecture docs
```

See `docs/ARCHITECTURE.md` for full design documentation.

---

## Understanding Vectorization

This project deliberately exposes the vectorization layer:

- Each ticket is embedded as a **768-dimensional float vector** via Gemini
- Similarity is measured via **cosine similarity** — geometrically close vectors = semantically similar tickets
- The same issue described in completely different words will produce vectors close in space
- Similarity scores are surfaced in the UI — not hidden behind a black box

See `data/clusters.md` for documented duplicate clusters used to verify search quality.

---

## Docs

- [`docs/AGENTS.md`](docs/AGENTS.md) — AI coding assistant instructions
- [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) — Stack decisions and data flow
- [`docs/SCHEMA.md`](docs/SCHEMA.md) — Ticket schema and ChromaDB structure
- [`docs/DATA_GENERATION.md`](docs/DATA_GENERATION.md) — Ollama generation strategy
- [`docs/COMMIT_GUIDE.md`](docs/COMMIT_GUIDE.md) — Commit message format and examples

---

## License

MIT
