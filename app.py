"""
SchemaMind — RAG copilot for pipeline docs, data dictionaries and table schemas.
"""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from config import DOCS_DIR, INDEX_DIR, LLM_PROVIDER, OLLAMA_CHAT_MODEL  # noqa: E402
from llm_provider import default_chat_models, is_ready  # noqa: E402
from rag_chain import ask  # noqa: E402
from retriever import build_vectorstore, get_or_build_vectorstore, index_exists  # noqa: E402

load_dotenv(ROOT / ".env")  # reload for Streamlit; config.py also loads on import

SAMPLE_QUESTIONS = [
    "Which columns are in publish.property_master?",
    "How does the MDM reconciliation framework decide pass vs fail?",
    "What did the EMR ad-hoc automation replace and what was the time saving?",
    "How are contacts linked to accounts in the Platinum publish layer?",
    "What Spark jobs replaced the legacy MDM stored procedures?",
]


@st.cache_resource(show_spinner="Loading FAISS index...")
def load_cached_vectorstore():
    return get_or_build_vectorstore(DOCS_DIR, INDEX_DIR, force_rebuild=False)


def main() -> None:
    st.set_page_config(
        page_title="SchemaMind",
        page_icon="📘",
        layout="wide",
    )

    provider_label = "Ollama (free, local)" if LLM_PROVIDER == "ollama" else "OpenAI (paid API)"
    st.title("SchemaMind")
    st.caption(
        f"Chat with your pipeline docs · {provider_label} · FAISS retrieval + grounded answers"
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "pending_question" not in st.session_state:
        st.session_state.pending_question = None

    ready, status_msg = is_ready()

    with st.sidebar:
        st.header("Setup")
        if ready:
            st.success(status_msg)
        else:
            st.error(status_msg)

        if LLM_PROVIDER == "ollama":
            st.info(
                "**Free setup:**\n"
                "1. Install [Ollama](https://ollama.com)\n"
                "2. `ollama pull nomic-embed-text`\n"
                "3. `ollama pull llama3.2`"
            )
        else:
            st.info("Using OpenAI API — charges apply per request.")

        chat_models = default_chat_models()
        if len(chat_models) == 1:
            model = chat_models[0]
            st.text_input("Chat model", value=model, disabled=True)
            if model.startswith("tinyllama"):
                st.warning(
                    "**tinyllama** often loops on RAG answers. Install a stronger model:\n\n"
                    "`ollama pull llama3.2`\n\n"
                    "Then restart SchemaMind — it will appear in this list."
                )
        else:
            if (
                "chat_model_sel" in st.session_state
                and st.session_state.chat_model_sel not in chat_models
            ):
                del st.session_state.chat_model_sel
            default_idx = (
                chat_models.index(OLLAMA_CHAT_MODEL)
                if OLLAMA_CHAT_MODEL in chat_models
                else 0
            )
            model = st.selectbox(
                "Chat model",
                chat_models,
                index=default_idx,
                key="chat_model_sel",
            )
        if model not in chat_models:
            model = chat_models[0]
        top_k = st.slider("Retrieved chunks (k)", min_value=2, max_value=8, value=4)

        index_ready = index_exists(INDEX_DIR)
        st.write(f"Index status: **{'ready' if index_ready else 'not built yet'}**")

        if st.button("Rebuild FAISS index", use_container_width=True):
            if not ready:
                st.error("Fix setup above first.")
            else:
                with st.spinner("Embedding docs and building FAISS index..."):
                    build_vectorstore(DOCS_DIR, INDEX_DIR)
                    load_cached_vectorstore.clear()
                st.success("Index rebuilt.")
                st.rerun()

        if st.button("Clear chat", use_container_width=True):
            st.session_state.messages = []
            st.session_state.pending_question = None
            st.rerun()

        st.divider()
        st.markdown("**Sample docs**")
        if DOCS_DIR.exists():
            for path in sorted(DOCS_DIR.iterdir()):
                if path.is_file():
                    st.write(f"• `{path.name}`")

        st.divider()
        st.markdown("**Try asking**")
        for idx, question in enumerate(SAMPLE_QUESTIONS):
            if st.button(question, key=f"sample_q_{idx}", use_container_width=True):
                st.session_state.pending_question = question
                st.rerun()

    if not ready:
        if LLM_PROVIDER == "ollama":
            st.warning(
                "**Free local mode (Ollama)**\n\n"
                "1. Download and install Ollama from https://ollama.com\n\n"
                "2. Pull models (one-time, ~2 GB total):\n"
                "```\nollama pull nomic-embed-text\nollama pull llama3.2\n```\n\n"
                "3. Ensure Ollama is running (it starts automatically after install)\n\n"
                "4. Run `run.bat` again"
            )
        else:
            st.warning(
                "Set `OPENAI_API_KEY` in `.env` or switch to free mode:\n\n"
                "```\nLLM_PROVIDER=ollama\n```"
            )
        st.stop()

    try:
        store = load_cached_vectorstore()
    except Exception as exc:  # noqa: BLE001
        st.error(f"Could not load / build index: {exc}")
        st.stop()

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if message.get("sources"):
                with st.expander("Retrieved sources"):
                    for source in message["sources"]:
                        st.markdown(
                            f"**{source['source']}** ({source.get('doc_type', '')})\n\n"
                            f"> {source['preview']}..."
                        )

    prompt = st.session_state.pop("pending_question", None)
    if prompt is None:
        prompt = st.chat_input("Ask about schemas, lineage, runbooks, ownership...")

    if not prompt:
        return

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Retrieving docs and generating grounded answer..."):
            try:
                result = ask(store, prompt, model=model, top_k=top_k)
            except Exception as exc:  # noqa: BLE001
                st.error(f"RAG call failed: {exc}")
                st.session_state.messages.pop()
                return
        st.markdown(result.answer)
        with st.expander("Retrieved sources", expanded=True):
            for source in result.sources:
                st.markdown(
                    f"**{source['source']}** ({source.get('doc_type', '')})\n\n"
                    f"> {source['preview']}..."
                )

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result.answer,
            "sources": result.sources,
        }
    )


if __name__ == "__main__":
    main()
