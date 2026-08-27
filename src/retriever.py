"""Build and load a FAISS vector store over the documentation corpus."""

from __future__ import annotations

from pathlib import Path

from langchain_community.vectorstores import FAISS

from config import FAISS_INDEX_FILES
from ingest import load_and_chunk
from llm_provider import get_embeddings


def index_exists(index_dir: Path) -> bool:
    return all((index_dir / name).exists() for name in FAISS_INDEX_FILES)


def build_vectorstore(
    docs_dir: Path,
    index_dir: Path,
    embedding_model: str | None = None,
) -> FAISS:
    chunks = load_and_chunk(docs_dir)
    if not chunks:
        raise ValueError(f"No chunks produced from {docs_dir}")
    embeddings = get_embeddings(embedding_model)
    store = FAISS.from_documents(chunks, embeddings)
    index_dir.mkdir(parents=True, exist_ok=True)
    store.save_local(str(index_dir))
    return store


def load_vectorstore(
    index_dir: Path,
    embedding_model: str | None = None,
) -> FAISS:
    if not index_exists(index_dir):
        raise FileNotFoundError(
            f"FAISS index not found at {index_dir}. Run: python scripts/build_index.py"
        )
    embeddings = get_embeddings(embedding_model)
    return FAISS.load_local(
        str(index_dir),
        embeddings,
        allow_dangerous_deserialization=True,
    )


def get_or_build_vectorstore(
    docs_dir: Path,
    index_dir: Path,
    force_rebuild: bool = False,
    embedding_model: str | None = None,
) -> FAISS:
    if force_rebuild or not index_exists(index_dir):
        return build_vectorstore(docs_dir, index_dir, embedding_model)
    return load_vectorstore(index_dir, embedding_model)
