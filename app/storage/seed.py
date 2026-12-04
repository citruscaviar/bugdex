"""Seed loader — pre-loads specimen data from JSON on startup."""

import json
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.orm import Specimen

SEED_FILE = Path(__file__).parent.parent.parent / "data" / "seed_specimens.json"


async def seed_specimens(session: AsyncSession) -> None:
    """Load seed data if the database is empty."""
    # Check if there are already specimens
    result = await session.execute(select(Specimen).limit(1))
    if result.scalars().first() is not None:
        # Database already has data — skip seeding
        return

    if not SEED_FILE.exists():
        return

    with open(SEED_FILE) as f:
        specimens = json.load(f)

    for data in specimens:
        specimen = Specimen(
            common_name=data["common_name"],
            scientific_name=data.get("scientific_name"),
            category=data.get("category", "insect"),
            description=data["description"],
            habitat=data.get("habitat"),
            diet=data.get("diet"),
            region=data.get("region"),
            danger_level=data.get("danger_level", "unknown"),
            source=data.get("source"),
        )
        session.add(specimen)

    await session.commit()
    print(f"[BugDex] Seeded {len(specimens)} specimens into database.")


