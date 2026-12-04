"""Query endpoint — ask questions about stored specimens.

This is the GenAI entry point. Currently uses simple keyword search.
Will be enhanced with prompt engineering + LLM integration.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import QueryRequest, QueryResponse, SpecimenResponse
from app.services.specimen_service import SpecimenService
from app.storage.database import get_session

router = APIRouter(tags=["Query"])


def _get_service(session: AsyncSession = Depends(get_session)) -> SpecimenService:
    return SpecimenService(session)


@router.post("/query", response_model=QueryResponse)
async def query_specimens(
    body: QueryRequest,
    service: SpecimenService = Depends(_get_service),
):
    """Search stored specimens with a keyword question."""
    answer, sources = await service.query_specimens(body.question)
    return QueryResponse(
        question=body.question,
        answer=answer,
        sources=[SpecimenResponse.model_validate(s) for s in sources],
    )
