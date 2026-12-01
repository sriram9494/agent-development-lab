"""Expose a basic endpoint for checking whether the backend is responding."""


from fastapi import APIRouter

router = APIRouter()


@router.get("/health", tags=["Health"])
async def health_check():
    """Return a healthy status when the API process is reachable."""
    return {
        "status": "healthy",
        "message": "Agent Development Lab API is running"
    }
