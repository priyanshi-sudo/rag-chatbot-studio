"""Workspace CRUD — each workspace owns an isolated document set."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_session
from app.models import Workspace

router = APIRouter()


class WorkspaceCreate(BaseModel):
    name: str


class WorkspaceOut(BaseModel):
    id: str
    name: str

    @classmethod
    def of(cls, w: Workspace) -> "WorkspaceOut":
        return cls(id=str(w.id), name=w.name)


@router.post("", response_model=WorkspaceOut)
async def create_workspace(
    body: WorkspaceCreate, session: AsyncSession = Depends(get_session)
):
    ws = Workspace(name=body.name)
    session.add(ws)
    await session.commit()
    await session.refresh(ws)
    return WorkspaceOut.of(ws)


@router.get("", response_model=list[WorkspaceOut])
async def list_workspaces(session: AsyncSession = Depends(get_session)):
    rows = (await session.execute(select(Workspace).order_by(Workspace.created_at))).scalars()
    return [WorkspaceOut.of(w) for w in rows]


@router.get("/{workspace_id}", response_model=WorkspaceOut)
async def get_workspace(workspace_id: str, session: AsyncSession = Depends(get_session)):
    ws = await session.get(Workspace, workspace_id)
    if ws is None:
        raise HTTPException(404, "workspace not found")
    return WorkspaceOut.of(ws)
