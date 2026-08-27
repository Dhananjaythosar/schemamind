"""Tests that do not require OpenAI API calls."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))

from config import DOCS_DIR  # noqa: E402
from ingest import load_and_chunk, load_raw_documents  # noqa: E402
from retriever import index_exists  # noqa: E402


def test_sample_docs_exist():
    assert DOCS_DIR.exists()
    files = list(DOCS_DIR.glob("*"))
    assert len(files) >= 5


def test_load_raw_documents():
    docs = load_raw_documents(DOCS_DIR)
    assert len(docs) >= 9
    sources = {doc.metadata["source"] for doc in docs}
    assert "property_publish_layer.md" in sources
    assert "data_dictionary.csv" in sources
    table_docs = [d for d in docs if d.metadata.get("doc_type") == "data_dictionary"]
    assert len(table_docs) >= 3
    assert any("publish.property_master" in d.page_content for d in table_docs)


def test_load_and_chunk():
    chunks = load_and_chunk(DOCS_DIR)
    assert len(chunks) >= 15
    assert all(chunk.page_content.strip() for chunk in chunks)


def test_index_exists_false_when_empty(tmp_path):
    assert index_exists(tmp_path) is False
