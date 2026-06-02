"""pgvector retrieval with optional cross-encoder reranking."""
from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.rag.embedder import embed_query


@dataclass
class RetrievedChunk:
    chunk_id: str
    document_id: str
    document_name: str
    text: str
    score: float


async def retrieve(
    session: AsyncSession,
    workspace_id: str,
    query: str,
    top_k: int = 8,
    rerank_top_k: int = 4,
) -> list[RetrievedChunk]:
    """Return the top chunks for a query inside a workspace."""
    qvec = await embed_query(query)

    sql = text(
        """
        SELECT c.id, c.document_id, d.name, c.text,
               1 - (c.embedding <=> CAST(:qvec AS vector)) AS score
        FROM chunks c
        JOIN documents d ON d.id = c.document_id
        WHERE d.workspace_id = :workspace_id
        ORDER BY c.embedding <=> CAST(:qvec AS vector)
        LIMIT :top_k
        """
    )
    # pgvector accepts its text representation: "[0.1,0.2,...]".
    qvec_literal = "[" + ",".join(repr(x) for x in qvec) + "]"
    rows = (
        await session.execute(
            sql,
            {"qvec": qvec_literal, "workspace_id": workspace_id, "top_k": top_k},
        )
    ).all()

    chunks = [
        RetrievedChunk(
            chunk_id=str(r[0]),
            document_id=str(r[1]),
            document_name=r[2],
            text=r[3],
            score=float(r[4]),
        )
        for r in rows
    ]

    if settings.use_reranker and chunks:
        chunks = await _rerank(query, chunks, top_k=rerank_top_k)

    return chunks


async def _rerank(
    query: str, chunks: list[RetrievedChunk], top_k: int
) -> list[RetrievedChunk]:
    """Run BAAI/bge-reranker-base over (query, chunk) pairs."""
    from sentence_transformers import CrossEncoder  # heavy — lazy import

    model = CrossEncoder("BAAI/bge-reranker-base")
    pairs = [(query, c.text) for c in chunks]
    scores = model.predict(pairs)
    ranked = sorted(zip(chunks, scores), key=lambda x: x[1], reverse=True)
    out: list[RetrievedChunk] = []
    for chunk, score in ranked[:top_k]:
        chunk.score = float(score)
        out.append(chunk)
    return out
