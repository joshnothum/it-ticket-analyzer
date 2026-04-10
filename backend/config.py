"""
config.py — Environment variable loader for the Accuracount IT Ticket Analyzer.

All configuration is read from .env via python-dotenv.
Never import this from the frontend — all sensitive values stay server-side.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    GEMINI_API_KEY: str = os.environ["GEMINI_API_KEY"]
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.1")
    CHROMA_VAULT_PATH: str = os.getenv("CHROMA_VAULT_PATH", "./data/chroma_vault")
    CHROMA_COLLECTION_NAME: str = os.getenv(
        "CHROMA_COLLECTION_NAME", "accuracount_resolution_vault"
    )
    SIMILARITY_THRESHOLD: float = float(os.getenv("SIMILARITY_THRESHOLD", "0.75"))
    TOP_N_RESULTS: int = int(os.getenv("TOP_N_RESULTS", "5"))
    FLASK_PORT: int = int(os.getenv("FLASK_PORT", "5001"))
    FLASK_DEBUG: bool = os.getenv("FLASK_DEBUG", "true").lower() == "true"
