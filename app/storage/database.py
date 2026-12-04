"""Database engine and session management."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.config import settings
from app.models.orm import Base

# Async database engine and connection pool
engine = create_async_engine(settings.database_url, echo=settings.debug)

# Session factory — each request gets its own session
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def init_db() -> None:
    """Create all database tables on startup."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_session() -> AsyncSession:
    """FastAPI dependency that provides a DB session per request.

    Usage in a router:
        async def my_endpoint(session: AsyncSession = Depends(get_session)):
    """
    async with async_session() as session:
        yield session
