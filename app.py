"""SchemaMind — RAG assistant over pipeline docs and schemas."""

from __future__ import annotations

import sys
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
STATIC = ROOT / "static"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

load_dotenv(ROOT / ".env")

from config import DOCS_DIR, INDEX_DIR, LLM_PROVIDER, OLLAMA_CHAT_MODEL  # noqa: E402
from llm_provider import default_chat_models, is_ready  # noqa: E402
from rag_chain import ask  # noqa: E402
from retriever import build_vectorstore, get_or_build_vectorstore, index_exists  # noqa: E402

SAMPLE_QUESTIONS = [
    "Which columns are in publish.property_master?",
    "How does the MDM reconciliation framework decide pass vs fail?",
    "What did the EMR ad-hoc automation replace and what was the time saving?",
    "How are contacts linked to accounts in the Platinum publish layer?",
    "What Spark jobs replaced the legacy MDM stored procedures?",
]

app = FastAPI(title="SchemaMind", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=str(STATIC)), name="static")

_store = None


def get_store(force_rebuild: bool = False):
    global _store
    if force_rebuild or _store is None:
        _store = get_or_build_vectorstore(DOCS_DIR, INDEX_DIR, force_rebuild=force_rebuild)
    return _store


class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    model: str | None = None
    top_k: int = Field(default=4, ge=2, le=8)


@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")


@app.get("/api/status")
def status():
    ready, message = is_ready()
    docs = sorted(p.name for p in DOCS_DIR.iterdir() if p.is_file()) if DOCS_DIR.exists() else []
    return {
        "ready": ready,
        "message": message,
        "provider": LLM_PROVIDER,
        "default_model": OLLAMA_CHAT_MODEL,
        "models": default_chat_models(),
        "index_ready": index_exists(INDEX_DIR),
        "sample_questions": SAMPLE_QUESTIONS,
        "docs": docs,
    }


@app.post("/api/rebuild-index")
def rebuild_index():
    ready, message = is_ready()
    if not ready:
        raise HTTPException(status_code=400, detail=message)
    try:
        store = build_vectorstore(DOCS_DIR, INDEX_DIR)
        global _store
        _store = store
        return {"ok": True, "vectors": store.index.ntotal}
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/api/ask")
def ask_question(payload: AskRequest):
    ready, message = is_ready()
    if not ready:
        raise HTTPException(status_code=400, detail=message)
    try:
        store = get_store()
        result = ask(store, payload.question.strip(), model=payload.model, top_k=payload.top_k)
        return {
            "answer": result.answer,
            "sources": result.sources,
        }
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=str(exc)) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="127.0.0.1", port=8501, reload=False)
