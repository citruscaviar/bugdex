from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check():
    """Returns service status. Used by K8s liveness/readiness probes."""
    return {"status": "healthy", "service": "bugdex"}
