#!/usr/bin/env python3
"""Build the FAISS index from sample docs."""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

load_dotenv(ROOT / ".env")

from config import DOCS_DIR, INDEX_DIR, LLM_PROVIDER  # noqa: E402
from ingest import load_and_chunk  # noqa: E402
from llm_provider import is_ready  # noqa: E402
from retriever import build_vectorstore, index_exists  # noqa: E402


def main() -> int:
    ready, msg = is_ready()
    if not ready:
        print(f"ERROR: {msg}")
        if LLM_PROVIDER == "ollama":
            print("Pull models: ollama pull nomic-embed-text && ollama pull llama3.2")
        return 1

    chunks = load_and_chunk(DOCS_DIR)
    print(f"Loaded {len(chunks)} chunks from {DOCS_DIR} (provider={LLM_PROVIDER})")

    if index_exists(INDEX_DIR):
        print(f"Replacing existing index at {INDEX_DIR}")

    store = build_vectorstore(DOCS_DIR, INDEX_DIR)
    print(f"Saved FAISS index ({store.index.ntotal} vectors) to {INDEX_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
