"""
field schemas
"""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, field_validator


class FieldCreate(BaseModel):
    name: str
    label: str
    type: str = "text"
    value: Optional[str] = None
    parent_id: Optional[int] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        sanitized = v.strip().lower().replace(" ", "_").replace("-", "_")
        if not sanitized:
            raise ValueError("Field name cannot be empty")
        if not all(c.isalnum() or c == "_" for c in sanitized):
            raise ValueError("Field name must only contain letters, numbers, and underscores")
        return sanitized

    @field_validator("type")
    @classmethod
    def validate_type(cls, v: str) -> str:
        allowed = {"text", "number", "boolean", "date", "select", "textarea", "email", "url"}
        if v not in allowed:
            raise ValueError(f"type must be one of: {', '.join(sorted(allowed))}")
        return v


class FieldUpdate(BaseModel):
    name: Optional[str] = None
    label: Optional[str] = None
    type: Optional[str] = None
    value: Optional[str] = None
    parent_id: Optional[int] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        sanitized = v.strip().lower().replace(" ", "_").replace("-", "_")
        if not sanitized:
            raise ValueError("Field name cannot be empty")
        if not all(c.isalnum() or c == "_" for c in sanitized):
            raise ValueError("Field name must only contain letters, numbers, and underscores")
        return sanitized

    @field_validator("type")
    @classmethod
    def validate_type(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        allowed = {"text", "number", "boolean", "date", "select", "textarea", "email", "url"}
        if v not in allowed:
            raise ValueError(f"type must be one of: {', '.join(sorted(allowed))}")
        return v


class FieldResponse(BaseModel):
    id: int
    name: str
    label: str
    type: str
    value: Optional[str]
    parent_id: Optional[int]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class FieldTree(FieldResponse):
    children: List["FieldTree"] = []

    model_config = {"from_attributes": True}


FieldTree.model_rebuild()
