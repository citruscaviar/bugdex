"""FastAPI application entry point for BugDex."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.query import router as query_router
from app.api.specimens import router as specimens_router
from app.config import settings
from app.storage.database import async_session, init_db
from app.storage.seed import seed_specimens


@asynccontextmanager
async def lifespan(application: FastAPI):
    """Startup & shutdown logic."""
    # Startup: create DB tables and seed data
    await init_db()
    async with async_session() as session:
        await seed_specimens(session)
    yield
    # Shutdown: cleanup if needed


app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    lifespan=lifespan,
)

# CORS — allow the Angular dev server and production origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Accept", "Content-Type"],
)

# Register routers
app.include_router(health_router)
app.include_router(specimens_router, prefix="/api/v1")
app.include_router(query_router, prefix="/api/v1")
