# Phase D — AI Library + RAG

## Summary

Upload PDF/text → chunk → embed → search. Summaries and flashcards via LLM. AI tutor chat augmented with library RAG context. Interactive knowledge graph from Phase C nodes.

## Backend

### Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/library/upload` | Upload PDF or `.txt` (max 10MB) |
| GET | `/api/v1/library/documents` | List documents for course |
| GET | `/api/v1/library/search?q=` | Semantic search over chunks |
| POST | `/api/v1/library/{id}/summarize` | AI summary + key points |
| POST | `/api/v1/library/{id}/flashcards` | Generate flashcards |
| GET | `/api/v1/library/knowledge-graph` | Nodes + prerequisite edges |

### Vector Store

- **Default:** in-memory store (dev + tests)
- **Optional:** ChromaDB — set `CHROMA_ENABLED=true` and run `docker compose` with `chroma` service

### RAG in AI Tutor

Chat requests retrieve top-3 library chunks for the course and inject them into the tutor system prompt.

## Docker

```bash
cd infrastructure/docker
docker compose -f docker-compose.dev.yml up -d chroma mongodb redis
```

## Web

- **http://localhost:3000/library** — upload, search, summarize, flashcards, knowledge graph

## Tests

```bash
cd backend
.venv\Scripts\pip install pypdf
.venv\Scripts\python -m pytest tests/integration/test_api_phase_d_library.py -v
```

## Next Phase

Phase E — Coding Playground
