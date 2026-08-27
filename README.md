# SchemaMind

Ask natural-language questions over pipeline documentation, data dictionaries, and table schemas. Answers are grounded in retrieved documents via RAG (FAISS + LLM).

## Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com) installed and running

```powershell
ollama pull nomic-embed-text
ollama pull llama3.2
```

## Run

```powershell
cd rag-data-docs-assistant
run.bat
```

Open http://127.0.0.1:8501

Manual setup:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python scripts\build_index.py
uvicorn app:app --host 127.0.0.1 --port 8501
```

## CLI

```powershell
python scripts\build_index.py
python scripts\ask_cli.py "Which columns are in publish.property_master?"
```

## Configuration

Copy `.env.example` to `.env`. Defaults use Ollama. To use OpenAI:

```env
LLM_PROVIDER=openai
OPENAI_API_KEY=sk-...
```

Rebuild the index after changing the embedding provider:

```powershell
python scripts\build_index.py
```

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests/ -v
```

---

© DJ - Dhananjay
