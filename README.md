# SchemaMind — Chat With Your Pipeline Docs

A RAG copilot that answers natural-language questions over pipeline docs, data dictionaries and table schemas — no more grep-ing runbooks.

**Default: 100% free** using [Ollama](https://ollama.com) (local LLM + embeddings). No OpenAI key or API cost.

## Free setup (recommended)

### 1. Install Ollama

Download from https://ollama.com and install. It runs in the background on Windows.

### 2. Pull models (one-time download, ~2 GB)

```powershell
ollama pull nomic-embed-text
ollama pull llama3.2
```

Avoid `tinyllama` for RAG — it tends to loop and repeat context. Use `llama3.2` or larger.

### 3. Run the app

```powershell
cd rag-data-docs-assistant
run.bat
```

Or manually:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python scripts\build_index.py
streamlit run app.py
```

Open http://localhost:8501 and ask a sample question.

## Cost comparison

| Mode | Cost | Needs |
|---|---|---|
| **Ollama (default)** | **Free** | Ollama + ~2 GB model download |
| OpenAI | ~$0.01–0.05 per session | `OPENAI_API_KEY` in `.env` |

Even a small RAG demo on OpenAI can cost a few dollars if you rebuild the index often (embedding every chunk adds up). Ollama avoids that entirely.

## Switch to OpenAI (optional)

In `.env`:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
```

Rebuild the index after switching providers (embeddings differ):

```powershell
python scripts\build_index.py
```

## CLI

```powershell
python scripts\build_index.py
python scripts\ask_cli.py "Which columns are in publish.property_master?"
```

## Tests (no API / no Ollama needed)

```powershell
.\.venv\Scripts\python.exe -m pytest tests/ -v
```

## Architecture

```text
sample_docs → chunk → Ollama embeddings → FAISS index
user question → FAISS search → top-k chunks → Ollama llama3.2 → grounded answer
```

## Resume bullet

> Built **SchemaMind**, a Retrieval-Augmented Generation (RAG) copilot over pipeline docs and schemas using Python, LangChain, FAISS, Streamlit and Ollama/OpenAI, grounding LLM answers in retrieved context.
