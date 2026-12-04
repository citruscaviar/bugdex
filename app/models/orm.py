"""SQLAlchemy ORM models — the database tables for BugDex."""

import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base class all ORM models inherit from."""
    pass


class Specimen(Base):
    """A stored insect/bug specimen record."""

    __tablename__ = "specimens"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    common_name: Mapped[str] = mapped_column(String(255), nullable=False)
    scientific_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    category: Mapped[str] = mapped_column(String(50), nullable=False, default="insect")
    description: Mapped[str] = mapped_column(Text, nullable=False)
    habitat: Mapped[str | None] = mapped_column(String(500), nullable=True)
    diet: Mapped[str | None] = mapped_column(String(500), nullable=True)
    region: Mapped[str | None] = mapped_column(String(255), nullable=True)
    danger_level: Mapped[str] = mapped_column(String(50), nullable=False, default="unknown")
    source: Mapped[str | None] = mapped_column(String(500), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
