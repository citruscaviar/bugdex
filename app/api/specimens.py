"""Specimen endpoints — CRUD for insect/bug records."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import SmartAddRequest, SpecimenCreate, SpecimenList, SpecimenResponse
from app.services.specimen_service import DuplicateSpecimenError, NotABugError, SpecimenService
from app.storage.database import get_session

router = APIRouter(tags=["Specimens"])


def _get_service(session: AsyncSession = Depends(get_session)) -> SpecimenService:
    """Dependency injection — creates a SpecimenService per request."""
    return SpecimenService(session)


@router.post("/specimens", response_model=SpecimenResponse, status_code=201)
async def create_specimen(
    body: SpecimenCreate,
    service: SpecimenService = Depends(_get_service),
):
    """Add a new insect/specimen record (manual — you provide all fields)."""
    try:
        return await service.add_specimen(body)
    except DuplicateSpecimenError as e:
        raise HTTPException(status_code=409, detail=f"'{e.name}' already exists in BugDex.")


@router.post("/specimens/smart", response_model=SpecimenResponse, status_code=201)
async def smart_add_specimen(
    body: SmartAddRequest,
    service: SpecimenService = Depends(_get_service),
):
    """Smart add — just provide a name, the LLM fills in the rest.

    Validates that the input is actually a bug/insect/arachnid.
    Returns 400 if you try to add something like 'octopus' or 'dog'.
    """
    try:
        specimen = await service.smart_add_specimen(body.common_name)
        return specimen
    except DuplicateSpecimenError as e:
        raise HTTPException(status_code=409, detail=f"'{e.name}' is already in BugDex.")
    except NotABugError as e:
        raise HTTPException(
            status_code=400,
            detail=f"'{e.name}' is not a bug! {e.reason}. BugDex only tracks insects, arachnids, and myriapods."
        )
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="AI service unavailable. Please try again in a moment.",
        )


@router.get("/specimens", response_model=SpecimenList)
async def list_specimens(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    search: str | None = Query(default=None, max_length=255, description="Filter specimens by keyword"),
    service: SpecimenService = Depends(_get_service),
):
    """List all specimens with pagination and optional keyword search."""
    items, total = await service.list_specimens(skip=skip, limit=limit, search=search)
    return SpecimenList(items=items, total=total)


@router.get("/specimens/{specimen_id}", response_model=SpecimenResponse)
async def get_specimen(
    specimen_id: str,
    service: SpecimenService = Depends(_get_service),
):
    """Get a single specimen by ID."""
    specimen = await service.get_specimen(specimen_id)
    if specimen is None:
        raise HTTPException(status_code=404, detail=f"Specimen {specimen_id} not found")
    return specimen

