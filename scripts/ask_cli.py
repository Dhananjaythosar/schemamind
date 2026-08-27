#!/usr/bin/env python3
"""Ask one question from the terminal."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
sys.path.insert(0, str(SRC))

load_dotenv(ROOT / ".env")

from config import DEFAULT_TOP_K, DOCS_DIR, INDEX_DIR  # noqa: E402
from llm_provider import is_ready  # noqa: E402
from rag_chain import ask  # noqa: E402
from retriever import get_or_build_vectorstore  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Ask the RAG documentation assistant")
    parser.add_argument("question", help="Natural-language question")
    parser.add_argument("--model", default=None, help="Override chat model")
    parser.add_argument("--top-k", type=int, default=DEFAULT_TOP_K)
    parser.add_argument("--rebuild", action="store_true", help="Rebuild FAISS index first")
    args = parser.parse_args()

    ready, msg = is_ready()
    if not ready:
        print(f"ERROR: {msg}")
        return 1

    store = get_or_build_vectorstore(DOCS_DIR, INDEX_DIR, force_rebuild=args.rebuild)
    result = ask(store, args.question, model=args.model, top_k=args.top_k)

    print("\n=== Answer ===\n")
    print(result.answer)
    print("\n=== Retrieved sources ===\n")
    for source in result.sources:
        print(f"- {source['source']} ({source.get('doc_type', '')})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
