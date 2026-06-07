"""
models file
"""
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Field(Base):
    """Nested field model — supports unlimited depth via self-referential FK."""
    __tablename__ = "fields"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    label = Column(String(200), nullable=False)
    type = Column(String(50), nullable=False, default="text")
    value = Column(String, nullable=True)
    parent_id = Column(Integer, ForeignKey("fields.id", ondelete="CASCADE"), nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    parent = relationship("Field", remote_side=[id], back_populates="children")
    children = relationship(
        "Field",
        back_populates="parent",
        cascade="all, delete-orphan",
        order_by="Field.name",
    )
