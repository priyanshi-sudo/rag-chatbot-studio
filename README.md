# RAG Chatbot Studio

> Multi-document RAG chatbot with streaming responses, inline citations, and a clean Next.js workspace UI. Built with **FastAPI + pgvector + Next.js 15 (App Router)**.

![Stack](https://img.shields.io/badge/stack-Next.js%2015%20%2B%20FastAPI%20%2B%20pgvector-blue) ![Python](https://img.shields.io/badge/python-3.11-yellow) ![License](https://img.shields.io/badge/license-MIT-green)

## Why this exists

Most RAG demos hand you a single-PDF chat. Real teams have *folders* of PDFs, Notion exports, and Markdown — and they want to know **which chunk** an answer came from. Studio is opinionated about that: every assistant message ships with inline source citations and a side panel that jumps to the original chunk.

## Features

- Upload PDF / DOCX / MD / TXT (drag-and-drop, multi-file)
- Token-aware chunking with overlap that breaks on paragraph/sentence boundaries (`tiktoken`)
- Embeddings via OpenAI `text-embedding-3-small` **or** a local `bge-small-en-v1.5` fallback — so it runs with **no API key**
- Vector search on Postgres + `pgvector` with an **HNSW** index
- Streaming chat (SSE) with inline `[n]` citations
- Workspaces — each workspace has its own isolated document set
- Optional cross-encoder reranking (`bge-reranker-base`) behind a config toggle

## Architecture

```
┌──────────────┐    SSE     ┌──────────────┐    SQL     ┌──────────────┐
│  Next.js 15  │ ─────────▶ │   FastAPI    │ ─────────▶ │  Postgres    │
│  App Router  │  /api/chat │   /api/chat  │            │  + pgvector  │
└──────────────┘            └──────┬───────┘            └──────────────┘
                                   │
                                   ▼
                       ┌────────────────────────┐
                       │ OpenAI embeddings/chat  │
                       │  or local bge fallback  │
                       └────────────────────────┘
```

The Next.js route handler (`app/api/chat/route.ts`) proxies the browser's request to FastAPI and streams the SSE response straight back, so the API base URL never leaks to the client.

## Tech stack

| Layer | Choice |
|---|---|
| Frontend | Next.js 15 (App Router), React 18, Tailwind CSS |
| Backend | FastAPI, SQLAlchemy 2 (async), Pydantic v2 |
| Vector store | Postgres 16 + `pgvector` (HNSW, cosine) |
| Embeddings | OpenAI `text-embedding-3-small` or `sentence-transformers` (local) |
| Migrations | Alembic |

## Quick start

```bash
# 1. Start Postgres + pgvector
docker compose up -d db

# 2. Backend
cd backend
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env            # optionally add OPENAI_API_KEY
alembic upgrade head            # or let the app create tables on first boot
uvicorn app.main:app --reload

# 3. Frontend
cd ../frontend
npm install
cp .env.local.example .env.local
npm run dev
```

Open <http://localhost:3000>. Without an `OPENAI_API_KEY`, embeddings fall back to a local `bge-small` model (first run downloads the model).

Or bring the whole stack up with Docker:

```bash
docker compose up --build
```

## Configuration

Backend env (`backend/.env`):

| Variable | Default | Purpose |
|---|---|---|
| `DATABASE_URL` | `postgresql+asyncpg://postgres:postgres@localhost:5432/rag_studio` | Async Postgres DSN |
| `OPENAI_API_KEY` | _(empty)_ | Enables OpenAI embeddings + chat; empty → local embeddings |
| `CHAT_MODEL` | `gpt-4o-mini` | Chat completion model |
| `EMBEDDING_MODEL` | `text-embedding-3-small` | OpenAI embedding model |
| `USE_RERANKER` | `false` | Toggle cross-encoder reranking |
| `CORS_ORIGINS` | `http://localhost:3000` | Comma-separated allowed origins |

Frontend env (`frontend/.env.local`): `NEXT_PUBLIC_API_URL` (default `http://localhost:8000`).

## API reference

| Method | Path | Body | Description |
|---|---|---|---|
| `GET` | `/health` | — | Liveness + version |
| `POST` | `/api/workspaces` | `{name}` | Create a workspace |
| `GET` | `/api/workspaces` | — | List workspaces |
| `GET` | `/api/workspaces/{id}` | — | Get one workspace |
| `POST` | `/api/documents/{workspace_id}` | multipart `file` | Upload → extract → chunk → embed → store |
| `GET` | `/api/documents/{workspace_id}` | — | List documents + chunk counts |
| `DELETE` | `/api/documents/{workspace_id}/{document_id}` | — | Delete a document |
| `POST` | `/api/chat` | `{workspace_id, message, history}` | Streaming SSE chat (`sources`, `token`, `done` events) |

## Project structure

```
backend/
  app/
    main.py                  # FastAPI app + lifespan (init_db)
    core/
      config.py              # pydantic-settings
      db.py                  # async engine, session, init_db
    models.py                # Workspace / Document / Chunk (pgvector)
    api/
      chat.py                # streaming SSE endpoint
      documents.py           # upload + ingest
      workspaces.py          # CRUD
    rag/
      chunker.py             # token-aware splitter
      embedder.py            # OpenAI + local backends
      extract.py             # PDF/DOCX/MD/TXT → text
      retriever.py           # pgvector search + optional reranker
      prompt.py              # citation-aware prompt
  migrations/                # Alembic (0001_init creates tables + HNSW index)
  tests/                     # pytest
  requirements.txt
  Dockerfile
frontend/
  app/
    (chat)/[workspaceId]/page.tsx
    api/chat/route.ts        # proxies SSE to FastAPI
    page.tsx                 # workspace list/create
  components/
    Chat.tsx
    DocumentUploader.tsx
    CitationPanel.tsx
  lib/api.ts
docker-compose.yml
```

## Testing

```bash
cd backend
pip install -r requirements-dev.txt
pytest -q          # chunker + app smoke tests
ruff check app tests
```

## Deployment

- **Backend**: container builds from `backend/Dockerfile`; deploy to Fly.io / Render with a managed Postgres that has `pgvector` enabled.
- **Frontend**: `npm run build` → Vercel; set `NEXT_PUBLIC_API_URL` to the deployed API.

## Roadmap

- [ ] Hybrid search (BM25 + dense)
- [ ] Per-workspace prompt templates
- [ ] Cost dashboard (token usage by workspace)
- [ ] Eval harness using `ragas`

## License

MIT — see [LICENSE](LICENSE).
