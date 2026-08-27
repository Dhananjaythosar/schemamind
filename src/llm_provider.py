"""LLM / embedding factory — Ollama (free local) or OpenAI (paid API)."""

from __future__ import annotations

import os
import urllib.error
import urllib.request

from langchain_core.embeddings import Embeddings
from langchain_core.language_models.chat_models import BaseChatModel

from config import (
    LLM_PROVIDER,
    OLLAMA_BASE_URL,
    OLLAMA_CHAT_MODEL,
    OLLAMA_EMBED_MODEL,
    OLLAMA_NUM_PREDICT,
    OPENAI_CHAT_MODEL,
    OPENAI_EMBED_MODEL,
)


def get_provider() -> str:
    return LLM_PROVIDER


def get_embeddings(model: str | None = None) -> Embeddings:
    if get_provider() == "openai":
        from langchain_openai import OpenAIEmbeddings

        return OpenAIEmbeddings(model=model or OPENAI_EMBED_MODEL)

    from langchain_ollama import OllamaEmbeddings

    return OllamaEmbeddings(
        model=model or OLLAMA_EMBED_MODEL,
        base_url=OLLAMA_BASE_URL,
    )


def get_chat_llm(model: str | None = None, temperature: float = 0) -> BaseChatModel:
    if get_provider() == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model=model or OPENAI_CHAT_MODEL, temperature=temperature)

    from langchain_ollama import ChatOllama

    return ChatOllama(
        model=model or OLLAMA_CHAT_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=temperature,
        num_predict=OLLAMA_NUM_PREDICT,
        repeat_penalty=1.15,
    )


def ollama_is_running() -> bool:
    try:
        with urllib.request.urlopen(f"{OLLAMA_BASE_URL.rstrip('/')}/api/tags", timeout=3) as resp:
            return resp.status == 200
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def openai_is_configured() -> bool:
    key = os.getenv("OPENAI_API_KEY", "")
    return bool(key and key != "sk-your-key-here")


def is_ready() -> tuple[bool, str]:
    """Return (ready, message) for startup checks."""
    if get_provider() == "openai":
        if not openai_is_configured():
            return False, "Set OPENAI_API_KEY in .env"
        return True, "OpenAI API key configured"

    if not ollama_is_running():
        return (
            False,
            "Ollama is not running. Install from https://ollama.com then run: ollama serve",
        )
    return True, f"Ollama running at {OLLAMA_BASE_URL}"


def default_chat_models() -> list[str]:
    if get_provider() == "openai":
        return ["gpt-4o-mini", "gpt-4o"]
    # Only offer models actually installed locally — avoids 404 on llama3.2 etc.
    installed = list_installed_chat_models()
    if installed:
        if OLLAMA_CHAT_MODEL not in installed:
            return [installed[0], *installed]
        return installed
    return [OLLAMA_CHAT_MODEL]


def list_installed_chat_models() -> list[str]:
    """Return non-embedding Ollama models currently on disk."""
    try:
        import json
        import urllib.request

        with urllib.request.urlopen(f"{OLLAMA_BASE_URL.rstrip('/')}/api/tags", timeout=3) as resp:
            payload = json.loads(resp.read().decode())
        models = []
        for entry in payload.get("models", []):
            name = entry.get("name", "").removesuffix(":latest")
            caps = entry.get("capabilities") or []
            # Skip embedding-only models like nomic-embed-text
            if caps == ["embedding"]:
                continue
            if name and name not in models:
                models.append(name)
        return models
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, KeyError):
        return []
