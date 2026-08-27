"""Load and chunk sample pipeline docs, data dictionaries and schemas."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

SUPPORTED_DOC_SUFFIXES = {".md", ".txt", ".markdown"}
DEFAULT_CHUNK_SIZE = 900
DEFAULT_CHUNK_OVERLAP = 120


def _read_text_file(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _csv_to_documents(path: Path) -> list[Document]:
    """Group data-dictionary rows by table so retrieval returns one chunk per table."""
    frame = pd.read_csv(path)
    documents: list[Document] = []
    for table_name, group in frame.groupby("table_name", sort=True):
        lines = [f"Data dictionary for table `{table_name}`:", "Columns:"]
        for _, row in group.iterrows():
            lines.append(
                f"  - `{row['column_name']}` ({row['data_type']}, nullable={row['nullable']}): "
                f"{row['description']} [{row['domain']}, {row['layer']}]"
            )
        documents.append(
            Document(
                page_content="\n".join(lines),
                metadata={
                    "source": path.name,
                    "table": str(table_name),
                    "doc_type": "data_dictionary",
                },
            )
        )
    return documents


def load_raw_documents(docs_dir: Path) -> list[Document]:
    if not docs_dir.exists():
        raise FileNotFoundError(f"Docs directory not found: {docs_dir}")

    documents: list[Document] = []
    for path in sorted(docs_dir.rglob("*")):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix in SUPPORTED_DOC_SUFFIXES:
            documents.append(
                Document(
                    page_content=_read_text_file(path),
                    metadata={"source": path.name, "doc_type": "markdown"},
                )
            )
        elif suffix == ".csv":
            documents.extend(_csv_to_documents(path))
    if not documents:
        raise ValueError(f"No documents found under {docs_dir}")
    return documents


def chunk_documents(
    documents: list[Document],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[Document]:
    """Chunk long markdown; leave short dictionary rows intact."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n## ", "\n### ", "\n\n", "\n", " ", ""],
    )
    chunked: list[Document] = []
    for document in documents:
        if document.metadata.get("doc_type") == "data_dictionary":
            chunked.append(document)
            continue
        parts = splitter.split_documents([document])
        for index, part in enumerate(parts):
            part.metadata = {**document.metadata, "chunk": index}
            chunked.append(part)
    return chunked


def load_and_chunk(docs_dir: Path) -> list[Document]:
    return chunk_documents(load_raw_documents(docs_dir))
