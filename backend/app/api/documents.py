"""Document upload + ingest: extract → chunk → embed → store."""
from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.db import get_session
from app.models import Chunk, Document, Workspace
from app.rag.chunker import chunk_text
from app.rag.embedder import embed_texts
from app.rag.extract import extract_text

router = APIRouter()


class DocumentOut(BaseModel):
    id: str
    name: str
    chunks: int


@router.post("/{workspace_id}", response_model=DocumentOut)
async def upload_document(
    workspace_id: str,
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
):
    ws = await session.get(Workspace, workspace_id)
    if ws is None:
        raise HTTPException(404, "workspace not found")

    raw = await file.read()
    text = extract_text(raw, file.filename or "document.txt")
    chunks = chunk_text(text)
    if not chunks:
        raise HTTPException(422, "no extractable text in document")

    vectors = await embed_texts([c.text for c in chunks])

    doc = Document(
        workspace_id=ws.id,
        name=file.filename or "document.txt",
        content_type=file.content_type or "text/plain",
    )
    session.add(doc)
    await session.flush()  # assign doc.id

    session.add_all(
        Chunk(document_id=doc.id, index=c.index, text=c.text, embedding=vec)
        for c, vec in zip(chunks, vectors)
    )
    await session.commit()
    return DocumentOut(id=str(doc.id), name=doc.name, chunks=len(chunks))


@router.get("/{workspace_id}", response_model=list[DocumentOut])
async def list_documents(workspace_id: str, session: AsyncSession = Depends(get_session)):
    docs = (
        await session.execute(
            select(Document)
            .where(Document.workspace_id == workspace_id)
            .options(selectinload(Document.chunks))
        )
    ).scalars()
    out: list[DocumentOut] = []
    for d in docs:
        out.append(DocumentOut(id=str(d.id), name=d.name, chunks=len(d.chunks)))
    return out


@router.delete("/{workspace_id}/{document_id}", status_code=204)
async def delete_document(
    workspace_id: str, document_id: str, session: AsyncSession = Depends(get_session)
):
    doc = await session.get(Document, document_id)
    if doc is None or str(doc.workspace_id) != workspace_id:
        raise HTTPException(404, "document not found")
    await session.delete(doc)
    await session.commit()
