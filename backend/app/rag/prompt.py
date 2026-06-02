"""Citation-aware prompt builder."""
from __future__ import annotations

from app.rag.retriever import RetrievedChunk

SYSTEM = """You are RAG Studio, an assistant that answers strictly from the provided sources.

Rules:
- Cite every factual claim with [n] referring to the SOURCES list.
- If the answer is not in the sources, say so plainly. Do not invent.
- Prefer the user's exact wording when quoting.
"""


def build_prompt(
    user_message: str,
    chunks: list[RetrievedChunk],
    history: list[dict],
) -> list[dict]:
    sources = "\n\n".join(
        f"[{i+1}] ({c.document_name})\n{c.text}" for i, c in enumerate(chunks)
    )
    return [
        {"role": "system", "content": SYSTEM},
        *history[-10:],
        {
            "role": "user",
            "content": f"SOURCES:\n{sources}\n\nQUESTION:\n{user_message}",
        },
    ]
