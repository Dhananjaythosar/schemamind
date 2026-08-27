"""Retrieval-Augmented Generation chain grounded in retrieved docs."""

from __future__ import annotations

import re
from dataclasses import dataclass

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate

from config import DEFAULT_TOP_K
from llm_provider import get_chat_llm

SYSTEM_PROMPT = """You are SchemaMind, a data engineering documentation assistant.

Rules:
- Answer using ONLY the provided context below.
- Give a direct, concise answer in 3–8 sentences or a short bullet list.
- Do NOT repeat the context verbatim or list "sources" line-by-line in the answer body.
- Do NOT start sentences with "The retrieved context" or "The context also includes".
- If the answer is missing from the context, say: "Not found in the indexed docs."
- End with one line: Sources: file1, file2 (comma-separated file names only)."""

USER_PROMPT = """Context:
{context}

Question: {question}

Answer:"""

_REPETITION_LINE = re.compile(
    r"^(The retrieved context|The context also includes|Data dictionary entry)",
    re.IGNORECASE,
)


@dataclass
class RagAnswer:
    answer: str
    sources: list[dict]


def _dedupe_docs(docs: list[Document]) -> list[Document]:
    seen: set[str] = set()
    unique: list[Document] = []
    for doc in docs:
        table = doc.metadata.get("table", "")
        source = doc.metadata.get("source", "unknown")
        key = f"{source}|{table}|{doc.page_content[:160]}"
        if key in seen:
            continue
        seen.add(key)
        unique.append(doc)
    return unique


def _format_docs(docs: list[Document]) -> str:
    blocks = []
    for doc in _dedupe_docs(docs):
        source = doc.metadata.get("source", "unknown")
        table = doc.metadata.get("table")
        header = f"[{source}" + (f" · {table}" if table else "") + "]"
        blocks.append(f"{header}\n{doc.page_content}")
    return "\n\n---\n\n".join(blocks)


def _trim_repetitive_answer(text: str) -> str:
    """Cut off answers when a small model starts looping the same phrasing."""
    lines = text.splitlines()
    kept: list[str] = []
    repeat_hits = 0
    for line in lines:
        stripped = line.strip()
        if not stripped:
            kept.append(line)
            continue
        if _REPETITION_LINE.match(stripped):
            repeat_hits += 1
            if repeat_hits >= 2:
                break
        else:
            repeat_hits = 0
        kept.append(line)
    return "\n".join(kept).strip()


def ask(
    vectorstore: FAISS,
    question: str,
    model: str | None = None,
    top_k: int = DEFAULT_TOP_K,
) -> RagAnswer:
    retriever = vectorstore.as_retriever(search_kwargs={"k": top_k})
    docs = _dedupe_docs(retriever.invoke(question))
    context = _format_docs(docs)

    llm = get_chat_llm(model=model, temperature=0)
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            ("human", USER_PROMPT),
        ]
    )
    response = (prompt | llm).invoke({"context": context, "question": question})
    answer_text = response.content if hasattr(response, "content") else str(response)
    answer_text = _trim_repetitive_answer(answer_text)

    sources = [
        {
            "source": doc.metadata.get("source", "unknown"),
            "doc_type": doc.metadata.get("doc_type", ""),
            "preview": doc.page_content[:240].replace("\n", " "),
        }
        for doc in docs
    ]
    return RagAnswer(answer=answer_text, sources=sources)
