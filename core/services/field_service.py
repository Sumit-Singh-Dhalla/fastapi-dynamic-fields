"""
field service — all business logic for nested field CRUD
"""
import logging
from typing import List, Optional

from fastapi import HTTPException
from fastapi_sqlalchemy import db

from api.messages import ERROR_MESSAGE
from core.models.models import Field
from core.schemas.field import FieldCreate, FieldTree, FieldUpdate
from core.utils.constants import BAD_REQUEST, CONFLICT, DOES_NOT_EXIST

logger = logging.getLogger(__name__)


# ── Helpers ──────────────────────────────────────────────────────────────────

def _get_or_404(field_id: int) -> Field:
    field = db.session.query(Field).filter(Field.id == field_id).first()
    if not field:
        raise HTTPException(status_code=DOES_NOT_EXIST, detail=ERROR_MESSAGE["field-not-found"])
    return field


def _would_create_cycle(field_id: int, new_parent_id: int) -> bool:
    """Walk ancestor chain of new_parent_id; return True if field_id is found (cycle)."""
    current_id: Optional[int] = new_parent_id
    while current_id is not None:
        if current_id == field_id:
            return True
        ancestor = db.session.query(Field).filter(Field.id == current_id).first()
        if not ancestor:
            break
        current_id = ancestor.parent_id
    return False


def build_tree(field: Field) -> FieldTree:
    return FieldTree(
        id=field.id,
        name=field.name,
        label=field.label,
        type=field.type,
        value=field.value,
        parent_id=field.parent_id,
        created_at=field.created_at,
        updated_at=field.updated_at,
        children=[build_tree(child) for child in sorted(field.children, key=lambda c: c.name)],
    )


# ── Read ──────────────────────────────────────────────────────────────────────

def get_fields_tree() -> List[FieldTree]:
    roots = db.session.query(Field).filter(Field.parent_id.is_(None)).order_by(Field.name).all()
    return [build_tree(f) for f in roots]


def get_all_fields_flat() -> List[Field]:
    return db.session.query(Field).order_by(Field.name).all()


def get_field_with_children(field_id: int) -> FieldTree:
    field = _get_or_404(field_id)
    return build_tree(field)


# ── Create ────────────────────────────────────────────────────────────────────

def create_field(data: FieldCreate) -> Field:
    session = db.session

    if data.parent_id is not None:
        _get_or_404(data.parent_id)

    duplicate = session.query(Field).filter(
        Field.name == data.name,
        Field.parent_id == data.parent_id,
    ).first()
    if duplicate:
        raise HTTPException(
            status_code=CONFLICT,
            detail=ERROR_MESSAGE["field-name-exists"],
        )

    field = Field(**data.model_dump())
    session.add(field)
    session.commit()
    session.refresh(field)
    return field


# ── Update ────────────────────────────────────────────────────────────────────

def update_field(field_id: int, data: FieldUpdate) -> Field:
    session = db.session
    field = _get_or_404(field_id)

    if data.parent_id is not None:
        if data.parent_id == field_id:
            raise HTTPException(status_code=BAD_REQUEST, detail=ERROR_MESSAGE["field-self-parent"])
        if data.parent_id != 0:
            _get_or_404(data.parent_id)
            if _would_create_cycle(field_id, data.parent_id):
                raise HTTPException(status_code=BAD_REQUEST, detail=ERROR_MESSAGE["field-circular-ref"])

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(field, key, value)

    session.commit()
    session.refresh(field)
    return field


# ── Delete ────────────────────────────────────────────────────────────────────

def delete_field(field_id: int) -> str:
    session = db.session
    field = _get_or_404(field_id)
    name = field.name
    session.delete(field)
    session.commit()
    return name
