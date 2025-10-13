## RAG with Gemma via Ollama

Quickstart:

1. Ensure you have created a Chroma vectorstore with your embeddings and persisted it to a directory (default `chroma_db`).
2. Install Ollama and pull a Gemma model, e.g. `gemma2:2b`.
3. Install Python deps: `pip install -r requirements.txt` plus `langchain` and community integrations if missing.

Run one-off question:

```bash
python data/rag_gemma.py --persist-dir chroma_db --model gemma2:2b "What are your return policies?"
```

REPL:

```bash
python data/rag_gemma.py --persist-dir chroma_db --model gemma2:2b
```

Flags:
- `--persist-dir`: where Chroma DB is stored
- `--embedding-model`: HF embeddings used for the store (must match)
- `--k`: top documents
- `--temperature`: LLM temperature
- `--model`: Ollama model (gemma, gemma2, etc.)
