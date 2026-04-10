# Makefile — Accuracount IT Ticket Analyzer

.PHONY: install dev seed test lint clean help

# Default target
help:
	@echo ""
	@echo "  Accuracount IT Ticket Analyzer"
	@echo "  ─────────────────────────────────────────"
	@echo "  make install   Install Python + Node deps"
	@echo "  make dev       Start backend + frontend dev servers"
	@echo "  make seed      Generate and load synthetic ticket data"
	@echo "  make test      Run pytest test suite"
	@echo "  make lint      Run flake8 on backend"
	@echo "  make clean     Remove ChromaDB vault and pycache"
	@echo ""

install:
	@echo "→ Installing Python dependencies..."
	cd backend && pip install -r requirements.txt
	@echo "→ Installing Node dependencies..."
	cd frontend && npm install
	@echo "✓ All dependencies installed"

dev:
	@echo "→ Starting Flask backend on port 5001..."
	@echo "→ Starting Vite frontend..."
	@trap 'kill 0' SIGINT; \
	cd backend && python app.py & \
	cd frontend && npm run dev & \
	wait

seed:
	@echo "→ Generating synthetic tickets via Ollama..."
	@echo "→ Embedding and loading into ChromaDB vault..."
	python scripts/seed_vault.py
	@echo "✓ Vault seeded"

test:
	@echo "→ Running pytest..."
	pytest tests/ -v --tb=short
	@echo "✓ Tests complete"

lint:
	@echo "→ Running flake8..."
	flake8 backend/ scripts/ --max-line-length=100 --exclude=__pycache__
	@echo "✓ Lint complete"

clean:
	@echo "→ Removing ChromaDB vault..."
	rm -rf data/chroma_vault
	@echo "→ Removing pycache..."
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "✓ Clean complete"
