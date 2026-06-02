"""Streaming chat endpoint with citation-aware prompting."""
from __future__ import annotations

import json
from typing import AsyncIterator

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from openai import AsyncOpenAI
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.db import get_session
from app.rag.prompt import build_prompt
from app.rag.retriever import retrieve

router = APIRouter()

_client: AsyncOpenAI | None = None


def _openai() -> AsyncOpenAI:
    """Lazily build the OpenAI client so the app imports without a key set."""
    global _client
    if _client is None:
        _client = AsyncOpenAI(api_key=settings.openai_api_key)
    return _client


class ChatRequest(BaseModel):
    workspace_id: str
    message: str
    history: list[dict] = []


async def _stream(req: ChatRequest, session: AsyncSession) -> AsyncIterator[str]:
    chunks = await retrieve(session, req.workspace_id, req.message)

    # Emit sources first so the UI can render citation chips immediately.
    sources_payload = [
        {
            "n": i + 1,
            "document_id": c.document_id,
            "document_name": c.document_name,
            "snippet": c.text[:240],
            "score": round(c.score, 3),
        }
        for i, c in enumerate(chunks)
    ]
    yield f"event: sources\ndata: {json.dumps(sources_payload)}\n\n"

    messages = build_prompt(req.message, chunks, req.history)

    stream = await _openai().chat.completions.create(
        model=settings.chat_model,
        messages=messages,
        stream=True,
        temperature=0.2,
    )
    async for event in stream:
        delta = event.choices[0].delta.content or ""
        if delta:
            yield f"event: token\ndata: {json.dumps({'t': delta})}\n\n"

    yield "event: done\ndata: {}\n\n"


@router.post("")
async def chat(req: ChatRequest, session: AsyncSession = Depends(get_session)):
    return StreamingResponse(_stream(req, session), media_type="text/event-stream")
