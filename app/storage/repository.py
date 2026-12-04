"""Specimen repository — data access layer for BugDex.

Encapsulates all database queries and persistence operations for specimens.
"""

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.orm import Specimen


class SpecimenRepository:
    """Handles all specimen CRUD operations."""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        common_name: str,
        description: str,
        scientific_name: str | None = None,
        category: str = "insect",
        habitat: str | None = None,
        diet: str | None = None,
        region: str | None = None,
        danger_level: str = "unknown",
        source: str | None = None,
    ) -> Specimen:
        """Insert a new specimen."""
        specimen = Specimen(
            common_name=common_name,
            scientific_name=scientific_name,
            category=category,
            description=description,
            habitat=habitat,
            diet=diet,
            region=region,
            danger_level=danger_level,
            source=source,
        )
        self.session.add(specimen)
        await self.session.commit()
        await self.session.refresh(specimen)
        return specimen

    async def get_by_id(self, specimen_id: str) -> Specimen | None:
        """Find a specimen by ID (returns None if not found)."""
        return await self.session.get(Specimen, specimen_id)

    async def get_by_name(self, common_name: str) -> Specimen | None:
        """Find a specimen by common name (case-insensitive)."""
        stmt = select(Specimen).where(Specimen.common_name.ilike(common_name))
        result = await self.session.execute(stmt)
        return result.scalars().first()

    async def get_all(self, skip: int = 0, limit: int = 20, search: str | None = None) -> list[Specimen]:
        """List specimens with pagination and optional keyword search."""
        stmt = select(Specimen)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Specimen.common_name.ilike(pattern),
                    Specimen.scientific_name.ilike(pattern),
                    Specimen.description.ilike(pattern),
                    Specimen.habitat.ilike(pattern),
                    Specimen.region.ilike(pattern),
                    Specimen.category.ilike(pattern),
                    Specimen.danger_level.ilike(pattern),
                )
            )
        stmt = stmt.offset(skip).limit(limit).order_by(Specimen.created_at.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count(self, search: str | None = None) -> int:
        """Count total specimens, optionally filtered by search."""
        stmt = select(func.count()).select_from(Specimen)
        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Specimen.common_name.ilike(pattern),
                    Specimen.scientific_name.ilike(pattern),
                    Specimen.description.ilike(pattern),
                    Specimen.habitat.ilike(pattern),
                    Specimen.region.ilike(pattern),
                    Specimen.category.ilike(pattern),
                    Specimen.danger_level.ilike(pattern),
                )
            )
        result = await self.session.execute(stmt)
        return result.scalar_one()

    async def search(self, keyword: str) -> list[Specimen]:
        """Search specimens by keyword across multiple fields."""
        pattern = f"%{keyword}%"
        stmt = select(Specimen).where(
            or_(
                Specimen.common_name.ilike(pattern),
                Specimen.scientific_name.ilike(pattern),
                Specimen.description.ilike(pattern),
                Specimen.habitat.ilike(pattern),
                Specimen.region.ilike(pattern),
                Specimen.category.ilike(pattern),
                Specimen.danger_level.ilike(pattern),
            )
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
