"""Tests for RAG answer formatting helpers."""

from __future__ import annotations

import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))

from langchain_core.documents import Document  # noqa: E402
from rag_chain import _dedupe_docs, _trim_repetitive_answer  # noqa: E402


def test_dedupe_docs_removes_duplicates() -> None:
    docs = [
        Document(page_content="same", metadata={"source": "a.csv", "table": "t1"}),
        Document(page_content="same", metadata={"source": "a.csv", "table": "t1"}),
        Document(page_content="other", metadata={"source": "b.md"}),
    ]
    assert len(_dedupe_docs(docs)) == 2


def test_trim_repetitive_answer() -> None:
    noisy = (
        "Columns: property_sk, property_name\n\n"
        "The retrieved context also includes the following sources:\n"
        "Data dictionary entry for table publish.property_master.\n"
        "The retrieved context also includes the following sources:\n"
        "Column: property_name\n"
    )
    trimmed = _trim_repetitive_answer(noisy)
    assert "Column: property_name" not in trimmed
    assert trimmed.startswith("Columns:")
