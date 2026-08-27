"""Shared paths and defaults for the RAG assistant."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env before reading any variables (fixes llama3.2 fallback bug).
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = PROJECT_ROOT / "data" / "sample_docs"
INDEX_DIR = PROJECT_ROOT / "data" / "faiss_index"

# Provider: "ollama" (free, local) or "openai" (paid API)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama").lower()

# Ollama (free — run: ollama pull nomic-embed-text && ollama pull tinyllama)
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text")
OLLAMA_CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "llama3.2")
OLLAMA_NUM_PREDICT = int(os.getenv("OLLAMA_NUM_PREDICT", "512"))

# OpenAI (optional paid)
OPENAI_EMBED_MODEL = os.getenv("OPENAI_EMBED_MODEL", "text-embedding-3-small")
OPENAI_CHAT_MODEL = os.getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini")

DEFAULT_TOP_K = 4
DEFAULT_CHUNK_SIZE = 900
DEFAULT_CHUNK_OVERLAP = 120

FAISS_INDEX_FILES = ("index.faiss", "index.pkl")
