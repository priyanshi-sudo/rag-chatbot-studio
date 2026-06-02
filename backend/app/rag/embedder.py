"""Embedding backends — OpenAI by default, local sentence-transformers fallback.

If `OPENAI_API_KEY` is set we use the API; otherwise we lazily load a local
`bge-small` model so the project runs end-to-end with no API key.
"""
from __future__ import annotations

from functools import lru_cache

from app.core.config import settings


def _use_openai() -> bool:
    return bool(settings.openai_api_key)


@lru_cache
def _openai_client():
    from openai import AsyncOpenAI

    return AsyncOpenAI(api_key=settings.openai_api_key)


@lru_cache
def _local_model():
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(settings.local_embedding_model)


async def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    if _use_openai():
        resp = await _openai_client().embeddings.create(
            model=settings.embedding_model, input=texts
        )
        return [d.embedding for d in resp.data]

    model = _local_model()
    vectors = model.encode(texts, normalize_embeddings=True)
    # The chunks.embedding column is sized for OpenAI (1536-dim). Pad the
    # smaller local vectors with zeros so both backends share one schema —
    # zero-padding leaves cosine ordering within local mode unchanged.
    dim = settings.embedding_dim
    return [_fit(v.tolist(), dim) for v in vectors]


def _fit(vec: list[float], dim: int) -> list[float]:
    if len(vec) == dim:
        return vec
    if len(vec) > dim:
        return vec[:dim]
    return vec + [0.0] * (dim - len(vec))


async def embed_query(text: str) -> list[float]:
    return (await embed_texts([text]))[0]
