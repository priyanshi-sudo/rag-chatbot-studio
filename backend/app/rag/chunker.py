"""Token-aware text chunking with overlap.

Splits long documents into roughly N-token windows while trying to break
on paragraph or sentence boundaries first.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

import tiktoken

_ENCODER = tiktoken.get_encoding("cl100k_base")


@dataclass
class Chunk:
    text: str
    index: int
    token_count: int


def _split_paragraphs(text: str) -> list[str]:
    parts = re.split(r"\n{2,}", text.strip())
    return [p.strip() for p in parts if p.strip()]


def _split_sentences(text: str) -> list[str]:
    # Lightweight sentence splitter — fine for English prose.
    parts = re.split(r"(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p.strip()]


def chunk_text(
    text: str,
    target_tokens: int = 350,
    overlap_tokens: int = 50,
) -> list[Chunk]:
    """Return overlapping chunks roughly `target_tokens` long."""
    if not text.strip():
        return []

    units: list[str] = []
    for paragraph in _split_paragraphs(text):
        if len(_ENCODER.encode(paragraph)) <= target_tokens:
            units.append(paragraph)
        else:
            units.extend(_split_sentences(paragraph))

    chunks: list[Chunk] = []
    buffer: list[str] = []
    buffer_tokens = 0

    def flush():
        nonlocal buffer, buffer_tokens
        if not buffer:
            return
        body = " ".join(buffer).strip()
        chunks.append(
            Chunk(text=body, index=len(chunks), token_count=buffer_tokens)
        )
        # carry overlap
        carry: list[str] = []
        carry_tokens = 0
        for unit in reversed(buffer):
            tcount = len(_ENCODER.encode(unit))
            if carry_tokens + tcount > overlap_tokens:
                break
            carry.insert(0, unit)
            carry_tokens += tcount
        buffer = carry
        buffer_tokens = carry_tokens

    for unit in units:
        tcount = len(_ENCODER.encode(unit))
        if buffer_tokens + tcount > target_tokens and buffer:
            flush()
        buffer.append(unit)
        buffer_tokens += tcount

    flush()
    return chunks
