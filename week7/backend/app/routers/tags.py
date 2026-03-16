from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import asc, desc, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Note, Tag
from ..schemas import NoteRead, TagAddRequest, TagCreate, TagPatch, TagRead

router = APIRouter(prefix="/tags", tags=["tags"])


@router.get("/", response_model=list[TagRead])
def list_tags(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = Query(50, le=200),
    sort: str = Query("-created_at"),
) -> list[TagRead]:
    stmt = select(Tag)

    sort_field = sort.lstrip("-")
    order_fn = desc if sort.startswith("-") else asc
    if hasattr(Tag, sort_field):
        stmt = stmt.order_by(order_fn(getattr(Tag, sort_field)))
    else:
        stmt = stmt.order_by(desc(Tag.created_at))

    rows = db.execute(stmt.offset(skip).limit(limit)).scalars().all()
    return [TagRead.model_validate(row) for row in rows]


@router.post("/", response_model=TagRead, status_code=201)
def create_tag(payload: TagCreate, db: Session = Depends(get_db)) -> TagRead:
    existing = db.execute(select(Tag).where(Tag.name == payload.name)).scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail=f"Tag '{payload.name}' already exists")

    tag = Tag(name=payload.name, color=payload.color)
    db.add(tag)
    db.flush()
    db.refresh(tag)
    return TagRead.model_validate(tag)


@router.get("/{tag_id}", response_model=TagRead)
def get_tag(tag_id: int, db: Session = Depends(get_db)) -> TagRead:
    tag = db.get(Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    return TagRead.model_validate(tag)


@router.patch("/{tag_id}", response_model=TagRead)
def patch_tag(tag_id: int, payload: TagPatch, db: Session = Depends(get_db)) -> TagRead:
    tag = db.get(Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    if payload.name is not None:
        # Check uniqueness for new name
        existing = db.execute(select(Tag).where(Tag.name == payload.name)).scalar_one_or_none()
        if existing and existing.id != tag_id:
            raise HTTPException(status_code=409, detail=f"Tag '{payload.name}' already exists")
        tag.name = payload.name
    if payload.color is not None:
        tag.color = payload.color
    db.add(tag)
    db.flush()
    db.refresh(tag)
    return TagRead.model_validate(tag)


@router.delete("/{tag_id}", status_code=204)
def delete_tag(tag_id: int, db: Session = Depends(get_db)) -> Response:
    tag = db.get(Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    db.delete(tag)
    db.flush()
    return Response(status_code=204)


@router.get("/{tag_id}/notes", response_model=list[NoteRead])
def get_notes_by_tag(tag_id: int, db: Session = Depends(get_db)) -> list[NoteRead]:
    tag = db.get(Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    return [NoteRead.model_validate(note) for note in tag.notes]


# Note-tag association endpoints (mounted under /notes prefix in main)
note_tag_router = APIRouter(prefix="/notes", tags=["note_tags"])


@note_tag_router.post("/{note_id}/tags", status_code=201)
def add_tag_to_note(note_id: int, payload: TagAddRequest, db: Session = Depends(get_db)) -> dict:
    note = db.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    tag = db.get(Tag, payload.tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")

    if tag in note.tags:
        raise HTTPException(status_code=409, detail="Tag already assigned to this note")

    note.tags.append(tag)
    db.flush()
    return {"message": f"Tag '{tag.name}' added to note {note_id}"}


@note_tag_router.delete("/{note_id}/tags/{tag_id}", status_code=204)
def remove_tag_from_note(note_id: int, tag_id: int, db: Session = Depends(get_db)) -> Response:
    note = db.get(Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    tag = db.get(Tag, tag_id)
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")

    if tag not in note.tags:
        raise HTTPException(status_code=404, detail="Tag not assigned to this note")

    note.tags.remove(tag)
    db.flush()
    return Response(status_code=204)
